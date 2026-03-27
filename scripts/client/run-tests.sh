#!/usr/bin/env bash

set -eu

BASEDIR=$(dirname $0)

printf "🔷 Running Client tests...  \n"
pushd "${BASEDIR}/../../client"
npm i
npm run test:ci
popd
