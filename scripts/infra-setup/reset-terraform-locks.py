#!/usr/bin/env python3

import os
import subprocess
import json
import sys
import time
import re

# Get the AWS region and country code from environment variables
aws_region = os.environ.get('AWS_DEFAULT_REGION')
if not aws_region:
    # Try to get region from aws configure
    try:
        aws_region = subprocess.check_output(["aws", "configure", "get", "region"], text=True).strip()
    except:
        print("Error: AWS_DEFAULT_REGION is not set")
        sys.exit(1)

# Try to load region properties
country_code = None
try:
    with open('scripts/region.properties', 'r') as file:
        for line in file:
            if 'TF_VAR_country_code' in line:
                # Use regex to extract the value between quotes
                match = re.search(r'TF_VAR_country_code="([^"]+)"', line)
                if match:
                    country_code = match.group(1)
                else:
                    # Try without quotes
                    match = re.search(r'TF_VAR_country_code=(\S+)', line)
                    if match:
                        country_code = match.group(1)
                break
except:
    print("Error: Could not read country_code from region.properties")
    sys.exit(1)

if not country_code:
    print("Error: Could not determine country_code")
    print("Setting default value of 'eur'")
    country_code = "eur"

# Construct DynamoDB table name
dynamo_table = f"tw-launch-{country_code}-terraform-lock"

print(f"AWS Region: {aws_region}")
print(f"Country Code: {country_code}")
print(f"DynamoDB Table: {dynamo_table}")

# Set AWS profile
aws_profile = "tw-launch-admin"
print(f"Using AWS Profile: {aws_profile}")

# List all locks
print("\nListing current locks...")
try:
    locks_json = subprocess.check_output([
        "aws", "dynamodb", "scan",
        "--table-name", dynamo_table,
        "--attributes-to-get", "LockID", "Info",
        "--region", aws_region,
        "--profile", aws_profile
    ], text=True)
    
    locks = json.loads(locks_json)
    
    if not locks.get('Items'):
        print("No locks found.")
        sys.exit(0)
    
    print(f"Found {len(locks['Items'])} locks:")
    for item in locks['Items']:
        lock_id = item.get('LockID', {}).get('S', 'Unknown')
        info = item.get('Info', {}).get('S', 'No info')
        print(f"  - Lock ID: {lock_id}")
        print(f"    Info: {info}")
        print("")
    
    # Delete each lock without requiring confirmation
    print("Deleting all locks...")
    for item in locks['Items']:
        lock_id = item.get('LockID', {}).get('S')
        if lock_id:
            print(f"Deleting lock: {lock_id}")
            delete_cmd = [
                "aws", "dynamodb", "delete-item",
                "--table-name", dynamo_table,
                "--key", json.dumps({"LockID": {"S": lock_id}}),
                "--region", aws_region,
                "--profile", aws_profile
            ]
            subprocess.run(delete_cmd, check=True)
            # Add a small delay to avoid rate limiting
            time.sleep(0.5)
    
    print("All locks deleted successfully.")
    
except subprocess.CalledProcessError as e:
    print(f"Error executing AWS command: {e}")
    sys.exit(1)
except json.JSONDecodeError:
    print("Error parsing JSON from AWS command output")
    sys.exit(1)
except Exception as e:
    print(f"Unexpected error: {e}")
    sys.exit(1) 