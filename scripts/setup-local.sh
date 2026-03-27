#!/bin/bash

BASEDIR=$(dirname $0)
source $BASEDIR/shared.sh

set -eu

step "Setup the base"
npm install

step "Setup the client"
pushd ${BASEDIR}/../client
npm install
popd

step "Setup the server"
pushd ${BASEDIR}/../server
./gradlew clean build
popd

step "Setup E2E"
pushd ${BASEDIR}/../e2e-test
npm install
popd

success "Done"
