#!/bin/bash

set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" ; pwd -P)

printf "\360\237\215\272\t Running Client lint ...  \n"
pushd "$SCRIPT_DIR/../client"
npm i
npm run lint
popd
