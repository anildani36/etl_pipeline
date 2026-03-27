#!/usr/bin/env bash

BASEDIR=$(dirname $0)
SCRIPTS_DIR="${BASEDIR}/.."

source ${BASEDIR}/config.properties
source ${BASEDIR}/region.properties
source ${BASEDIR}/shared.sh # functions

set -euo pipefail


if [ -z "${1}" ] || [ -z "${2}" ] || [ -z "${3}" ]; then
  echo "Usage: $0 <environment> <client-build-id> <server-build-id>"
  exit 1
fi

environment_exists $1 || (warn "Uh oh. Environment '$1' does not exist ($ENVIRONMENTS)" && exit 1)

SCRIPT_DIR=$(cd $(dirname $0) ; pwd -P)
ENVIRONMENT=$1
CLIENT_BUILD_ID=$2
SERVER_BUILD_ID=$3

AWS_ACCOUNT_NUMBER="$(aws_account_number)"

CLIENT_IMAGE="$(docker_image client $CLIENT_BUILD_ID)"
SERVER_IMAGE="$(docker_image server $SERVER_BUILD_ID)"

cd "${SCRIPT_DIR}/../infra/app_deployment"
terraform_init_and_select_workspace "$(terraform_workspace)"
terraform apply  -auto-approve\
  -var client_image="${CLIENT_IMAGE}" \
  -var server_image="${SERVER_IMAGE}"

success "Deployed to $(terraform_workspace)"
