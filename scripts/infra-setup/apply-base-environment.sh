#!/usr/bin/env bash

BASEDIR=$(dirname $0)
SCRIPTS_DIR="${BASEDIR}/.."

source ${SCRIPTS_DIR}/config.properties
source ${SCRIPTS_DIR}/region.properties
source ${SCRIPTS_DIR}/shared.sh # functions

ENVIRONMENT="${1}"

if [[ -z "${ENVIRONMENT}" ]]; then
  echo "Usage: $0 <environment>"
  exit 1
fi

set -eu

cd "${BASEDIR}/../../infra/base_environment/"

terraform_init_and_select_workspace "$(terraform_workspace)"
terraform apply -auto-approve
success "Applied base_environment for $(terraform_workspace)"
