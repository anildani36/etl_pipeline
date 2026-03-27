#!/usr/bin/env bash

set -eu

SCRIPT_DIR=$(cd $(dirname $0) ; pwd -P)
SHA=$(git rev-parse HEAD)
$SCRIPT_DIR/server/set-build-properties.sh "$SHA-SNAPSHOT"
$SCRIPT_DIR/client/set-build-properties.sh "$SHA-SNAPSHOT"

docker-compose stop server client
docker-compose rm -f server client

if ! docker-compose ps db | grep -q 'Up'; then
  docker-compose up --build -d db
fi

docker-compose up --build server client