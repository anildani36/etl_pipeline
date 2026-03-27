#!/usr/bin/env bash

set -euo pipefail

if [[ -z "${1}" ]]; then
  echo "Usage: $0 <environment>"
  exit 1
fi

SCRIPT_DIR=$(cd $(dirname $0) ; pwd -P)
ENVIRONMENT=$1

source $SCRIPT_DIR/config.properties
source $SCRIPT_DIR/region.properties
source $SCRIPT_DIR/shared.sh

#question "Going to un-deploy the application in environment '$ENVIRONMENT'. Press [ENTER] to continue"
#read ignore_me

cd "${SCRIPT_DIR}/../infra/app_deployment"

terraform_init_and_select_workspace "$(terraform_workspace)"
terraform destroy -auto-approve \
	-var client_image="required-for-destroy" \
	-var server_image="required-for-destroy"
