#!/usr/bin/env bash

BASEDIR=$(dirname $0)
BUILD_ID=$1

file="${BASEDIR}/../../client/.env"

echo "VITE_BUILD_ID=$BUILD_ID" > $file
echo "VITE_BUILD_TIMESTAMP=$(date)" >> $file
