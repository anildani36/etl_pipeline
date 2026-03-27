#!/usr/bin/env bash

set -euo pipefail

if [[ -z "${1}" ]]; then
  echo "Usage: $0 <environment>"
  exit 1
fi

SCRIPT_DIR=$(cd $(dirname $0) ; pwd -P)
ENVIRONMENT=$1
LOCK_ID=$2

source $SCRIPT_DIR/config.properties
source $SCRIPT_DIR/region.properties
source $SCRIPT_DIR/shared.sh

cd "${SCRIPT_DIR}/../infra/app_deployment"

terraform_init_and_select_workspace "$(terraform_workspace)"
terraform force-unlock -force "$LOCK_ID"
