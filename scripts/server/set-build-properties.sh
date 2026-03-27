#!/usr/bin/env bash

BASEDIR=$(dirname $0)
BUILD_ID=$1

file="${BASEDIR}/../../server/src/main/resources/build.properties"

echo "build.id=$BUILD_ID" > $file
echo "build.timestamp=$(date)" >> $file
