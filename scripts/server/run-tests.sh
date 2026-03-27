#!/usr/bin/env bash

set -eu

BASEDIR=$(dirname $0)

printf "🔷 Running Server tests...  \n"
pushd "${BASEDIR}/../../server"
./gradlew test --rerun-tasks
popd
