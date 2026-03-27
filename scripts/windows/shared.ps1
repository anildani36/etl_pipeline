$ErrorActionPreference = "Stop"

function step($msg) {
    Write-Host "[] $msg"
}

function question($msg) {
    Write-Host "? $msg"
}

function warn($msg) {
    Write-Host "(-) $msg"
}

function success($msg) {
    Write-Host "`n $msg `n"
}

function environment_exists($envName) {
    if ($envName.StartsWith($env:TEST_ENVIRONMENTS_PREFIX)) {
        return $true
    }

    foreach ($allowed in $env:ALLOWED_ENVIRONMENTS -split " ") {
        if ($allowed -eq $envName) {
            return $true
        }
    }

    return $false
}

function terraform_workspace {
    return $env:ENVIRONMENT
}

function aws_account_number {
    $account = aws sts get-caller-identity --query "Account" --output text
    return $account.Trim()
}

function aws_ecr_login {
    step "Docker AWS/ECR Login"
    $password = aws ecr get-login-password
    $account = aws_account_number
    $region = $env:AWS_DEFAULT_REGION
    $registry = "$account.dkr.ecr.$region.amazonaws.com"
    $password | docker login --username AWS --password-stdin $registry
}

function terraform_init_and_select_workspace($workspace) {
    if ([string]::IsNullOrWhiteSpace($workspace)) {
        Write-Host "Usage: terraform_init_and_select_workspace WORKSPACE"
        return 1
    }

    $account = aws_account_number
    $bucket = "tw-launch-$($env:TF_VAR_country_code)-$account"
    $dynamo = "tw-launch-$($env:TF_VAR_country_code)-terraform-lock"

    terraform init -backend-config="bucket=$bucket" -backend-config="dynamodb_table=$dynamo" -upgrade

    $current = terraform workspace show
    if ($current.Trim() -ne $workspace) {
        step "select or create workspace '$workspace'"
        terraform workspace select $workspace 2>$null
        if ($LASTEXITCODE -ne 0) {
            terraform workspace new $workspace | Out-Null
        }
    } else {
        step "workspace '$workspace' already selected"
    }
}

function docker_image($serverOrClient, $tag) {
    $account = aws_account_number
    $region = $env:AWS_DEFAULT_REGION
    $name = "$($env:PROJECT_NAME)-$($env:TF_VAR_country_code)-$serverOrClient"
    return "$account.dkr.ecr.$region.amazonaws.com/${name}:$tag"
}

function ecr_docker_image_exists_remotely($serverOrClient, $tag) {
    aws ecr describe-images `
        --region $env:AWS_DEFAULT_REGION `
        --repository-name "$($env:PROJECT_NAME)-$serverOrClient" `
        --image-ids imageTag=$tag
    return $LASTEXITCODE -eq 0
}

function docker_build_if_necessary($serverOrClient, $tag) {
    if ([string]::IsNullOrWhiteSpace($serverOrClient) -or [string]::IsNullOrWhiteSpace($tag)) {
        Write-Host "Usage: docker_build_if_necessary SERVER|CLIENT TAG"
        return 1
    }

    ecr_docker_image_exists_remotely $serverOrClient $tag
    if ($LASTEXITCODE -ne 0) {
        step "Build `& push $serverOrClient image"
        & ".\scripts\build-and-push-image.ps1" $serverOrClient $tag
    }
    else {
        step "Not necessary. skip."
    }
}

