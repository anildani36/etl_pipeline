#!/usr/bin/env bash

BASEDIR=$(dirname $0)
SCRIPTS_DIR="${BASEDIR}/.."

source ${SCRIPTS_DIR}/config.properties
source ${SCRIPTS_DIR}/region.properties
source ${SCRIPTS_DIR}/shared.sh # functions

set -euo pipefail

# This script clears locks for Terraform state
echo "Clearing Terraform state locks..."

# Set AWS profile to use
if [ -z "$AWS_PROFILE" ]; then
  AWS_PROFILE="tw-launch-admin"
  echo "Using default AWS profile: $AWS_PROFILE"
  export AWS_PROFILE
else
  echo "Using AWS profile: $AWS_PROFILE"
fi

# Ensure we're logged in
aws sts get-caller-identity > /dev/null || {
  echo "You need to log in to AWS. Running the login script..."
  ${SCRIPTS_DIR}/aws-sso/login.sh ${AWS_PROFILE}
}

# Run our Python script to clear locks
python3 ${SCRIPTS_DIR}/reset-terraform-locks.py

echo "Terraform state locks cleared. You can now proceed with terraform operations." 