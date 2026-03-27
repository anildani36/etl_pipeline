source ./config.properties
source ./region.properties
source ./shared.sh

ENVIRONMENT=$1

echo "🔷 Starting database cleanup for environment: $ENVIRONMENT"

# Initialize Terraform and select workspace
cd ../infra/base_environment
terraform_init_and_select_workspace "$ENVIRONMENT"

# Get infrastructure details from Terraform outputs
ECS_CLUSTER_ID=$(terraform output -raw ecs_cluster_id)
PRIVATE_SUBNETS=$(terraform output -json private_subnets | jq -r '.[]' | head -1)
VPC_ID=$(terraform output -raw vpc_id)

echo "🔷 Infrastructure details:"
echo "ECS Cluster: $ECS_CLUSTER_ID"
echo "Private Subnet: $PRIVATE_SUBNETS"
echo "VPC ID: $VPC_ID"

# Create a security group for the cleanup task
SECURITY_GROUP_ID=$(aws ec2 create-security-group \
  --group-name "db-cleanup-task-sg-$(date +%s)" \
  --description "Security group for database cleanup task" \
  --vpc-id "$VPC_ID" \
  --query 'GroupId' \
  --output text)

echo "🔷 Created security group: $SECURITY_GROUP_ID"

# Add outbound rule for PostgreSQL
aws ec2 authorize-security-group-egress \
  --group-id "$SECURITY_GROUP_ID" \
  --protocol tcp \
  --port 5432 \
  --cidr 0.0.0.0/0

# Add outbound rule for HTTPS (for SSM parameter access)
aws ec2 authorize-security-group-egress \
  --group-id "$SECURITY_GROUP_ID" \
  --protocol tcp \
  --port 443 \
  --cidr 0.0.0.0/0

# Get database connection details from Terraform outputs
DB_HOST=$(terraform output -raw db_address)
DB_PORT=$(terraform output -raw db_port)
DB_NAME=$(terraform output -raw db_name)

# Create task definition for database cleanup
EXECUTION_ROLE_ARN=$(terraform output -raw ecs_task_execution_role_arn)

# Use the existing database cleanup script
echo "🔷 Using existing database cleanup script..."

# Verify script exists and encode it for embedding in the container
SCRIPT_PATH="../../scripts/infra-setup/database-cleanup.sh"
if [ ! -f "$SCRIPT_PATH" ]; then
  echo "❌ database-cleanup.sh not found at $SCRIPT_PATH"
  echo "Current directory: $(pwd)"
  ls -la "$SCRIPT_PATH" || echo "Script file does not exist"
  exit 1
fi

SCRIPT_CONTENT=$(base64 -w 0 "$SCRIPT_PATH")

# Create a simple task definition with environment variables
cat > /tmp/task-definition.json << 'EOF'
{
  "family": "database-cleanup-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "EXECUTION_ROLE_ARN_PLACEHOLDER",
  "taskRoleArn": "EXECUTION_ROLE_ARN_PLACEHOLDER",
  "containerDefinitions": [
    {
      "name": "db-cleanup-container",
      "image": "postgres:15",
      "essential": true,
      "environment": [
        {
          "name": "AWS_DEFAULT_REGION",
          "value": "AWS_DEFAULT_REGION_PLACEHOLDER"
        },
        {
          "name": "DB_HOST",
          "value": "DB_HOST_PLACEHOLDER"
        },
        {
          "name": "DB_PORT",
          "value": "DB_PORT_PLACEHOLDER"
        },
        {
          "name": "DB_NAME",
          "value": "DB_NAME_PLACEHOLDER"
        },
        {
          "name": "CLEANUP_SCRIPT",
          "value": "SCRIPT_CONTENT_PLACEHOLDER"
        }
      ],
      "command": [
        "sh",
        "-c",
        "echo $CLEANUP_SCRIPT | base64 -d > /tmp/cleanup.sh && chmod +x /tmp/cleanup.sh && /tmp/cleanup.sh"
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/database-cleanup",
          "awslogs-region": "AWS_DEFAULT_REGION_PLACEHOLDER",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
EOF

# Replace placeholders with actual values
sed -i "s|EXECUTION_ROLE_ARN_PLACEHOLDER|$EXECUTION_ROLE_ARN|g" /tmp/task-definition.json
sed -i "s|AWS_DEFAULT_REGION_PLACEHOLDER|$AWS_DEFAULT_REGION|g" /tmp/task-definition.json
sed -i "s|DB_HOST_PLACEHOLDER|$DB_HOST|g" /tmp/task-definition.json
sed -i "s|DB_PORT_PLACEHOLDER|$DB_PORT|g" /tmp/task-definition.json
sed -i "s|DB_NAME_PLACEHOLDER|$DB_NAME|g" /tmp/task-definition.json
sed -i "s|SCRIPT_CONTENT_PLACEHOLDER|$SCRIPT_CONTENT|g" /tmp/task-definition.json

echo "🔷 Task definition created successfully"

# Validate JSON
if ! jq empty /tmp/task-definition.json; then
  echo "❌ Invalid JSON in task definition"
  cat /tmp/task-definition.json
  exit 1
fi

# Create CloudWatch log group
aws logs create-log-group --log-group-name "/ecs/database-cleanup" --region "$AWS_DEFAULT_REGION" || true

# Register task definition
TASK_DEFINITION_ARN=$(aws ecs register-task-definition \
  --cli-input-json file:///tmp/task-definition.json \
  --query 'taskDefinition.taskDefinitionArn' \
  --output text)

echo "🔷 Registered task definition: $TASK_DEFINITION_ARN"

# Run the task
TASK_ARN=$(aws ecs run-task \
  --cluster "$ECS_CLUSTER_ID" \
  --task-definition "$TASK_DEFINITION_ARN" \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNETS],securityGroups=[$SECURITY_GROUP_ID],assignPublicIp=DISABLED}" \
  --query 'tasks[0].taskArn' \
  --output text)

echo "🔷 Started ECS task: $TASK_ARN"

# Wait for task to complete
echo "🔷 Waiting for task to complete..."
aws ecs wait tasks-stopped --cluster "$ECS_CLUSTER_ID" --tasks "$TASK_ARN"

# Get task status
TASK_STATUS=$(aws ecs describe-tasks \
  --cluster "$ECS_CLUSTER_ID" \
  --tasks "$TASK_ARN" \
  --query 'tasks[0].lastStatus' \
  --output text)

EXIT_CODE=$(aws ecs describe-tasks \
  --cluster "$ECS_CLUSTER_ID" \
  --tasks "$TASK_ARN" \
  --query 'tasks[0].containers[0].exitCode' \
  --output text)

echo "🔷 Task completed with status: $TASK_STATUS"
echo "🔷 Exit code: $EXIT_CODE"

# Get task logs
echo "🔷 Task logs:"
aws logs get-log-events \
  --log-group-name "/ecs/database-cleanup" \
  --log-stream-name "ecs/db-cleanup-container/$(echo $TASK_ARN | cut -d'/' -f3)" \
  --query 'events[].message' \
  --output text || echo "No logs available yet"

# Clean up
echo "🔷 Cleaning up resources..."
aws ec2 delete-security-group --group-id "$SECURITY_GROUP_ID" || true
aws ecs deregister-task-definition --task-definition "$TASK_DEFINITION_ARN" || true

if [ "$EXIT_CODE" != "0" ]; then
  echo "❌ Database cleanup task failed with exit code: $EXIT_CODE"
  exit 1
fi

echo "🍺 Database cleanup completed successfully for environment: $ENVIRONMENT"