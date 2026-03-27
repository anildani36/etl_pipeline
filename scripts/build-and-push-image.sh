#!/usr/bin/env bash

BASEDIR=$(dirname $0)
source ${BASEDIR}/config.properties
source ${BASEDIR}/region.properties
source ${BASEDIR}/shared.sh # functions

set -euo pipefail

if [ -z "${1}" ] || [ -z "${2}" ]; then
  echo "Usage: $0 <client-or-server> <unique-build-id>"
  exit 1
fi

SCRIPT_DIR=$(cd $(dirname $0) ; pwd -P)
CLIENT_OR_SERVER=$1
BUILD_ID=$2

./${CLIENT_OR_SERVER}/set-build-properties.sh $BUILD_ID

IMAGE="$(docker_image $CLIENT_OR_SERVER $BUILD_ID)"

cd "${SCRIPT_DIR}/../${CLIENT_OR_SERVER}"

docker build --target production . -t "${IMAGE}"

aws_ecr_login

docker push "${IMAGE}"
