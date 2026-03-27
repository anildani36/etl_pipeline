#!/bin/bash

set -eu

BASEDIR=$(dirname $0)

${BASEDIR}/client/run-tests.sh

${BASEDIR}/server/run-tests.sh

echo "Done"
