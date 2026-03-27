#!/bin/bash

set -e

BASEDIR=$(dirname $0)
SCRIPTS_DIR="${BASEDIR}/.."
INFRA_DIR="${BASEDIR}/../../infra"

ENVIRONMENT="${1}"
TF_STACK="${2}"

if [[ -z "${ENVIRONMENT}" || -z "${TF_STACK}" ]]; then
  echo "Usage: $0 <environment> <terraform stack>"
  exit 1
fi

source ${SCRIPTS_DIR}/config.properties
source ${SCRIPTS_DIR}/region.properties
source ${SCRIPTS_DIR}/shared.sh # functions

delete_deployment_workspace () {
  PATH_TO_DEPLOYMENT="${1}"
  pushd $PATH_TO_DEPLOYMENT

  WORKSPACE_EXIST=$(terraform workspace list | grep $(terraform_workspace) || echo "")

  if [[ -n "${WORKSPACE_EXIST}" ]]; then
    terraform workspace select default
    step "deleting workspace '$(terraform_workspace)' in $PATH_TO_DEPLOYMENT"
    terraform workspace delete $(terraform_workspace)
  fi

  popd
}

delete_deployment_workspace "${INFRA_DIR}/${TF_STACK}"
