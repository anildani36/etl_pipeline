#!/bin/bash

set -eu

if [[ -z "${1}" ]]; then
  echo "Usage: $0 <env>"
  exit 1
fi

BASEDIR=$(dirname $0)
SCRIPTS_DIR="${BASEDIR}/.."
source ${SCRIPTS_DIR}/config.properties
source ${SCRIPTS_DIR}/region.properties
source ${SCRIPTS_DIR}/shared.sh

ENVIRONMENT=$1

step "Deleting base_environment for '$(terraform_workspace)'"
cd ${BASEDIR}/../../infra/base_environment

terraform_init_and_select_workspace "$(terraform_workspace)"
terraform destroy -auto-approve
