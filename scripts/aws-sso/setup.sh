#!/usr/bin/env bash

function die {
    printf "Script failed: %s\n\n" "$1"
    exit 1
}

while [ $# -gt 0 ]; do
    if [[ $1 == "--"* ]]; then
        v="${1/--/}"
        declare "$v"="$2"
        shift
    fi
    shift
done

if [[ -z $aws_region ]]; then
    die "Missing parameter --aws_region"
elif [[ -z $account_id ]]; then
    die "Missing parameter --account_id"
fi

set -euo pipefail

echo "Setting up sso_start_url, sso_region, sso_account_id, region and sso_role_name for:"
for p in readonly poweruser admin; do
  echo "${p} profile"
  aws configure set --profile tw-launch-${p} sso_start_url "https://d-99672c8a5f.awsapps.com/start#/"
  aws configure set --profile tw-launch-${p} sso_region "eu-central-1"
  aws configure set --profile tw-launch-${p} sso_account_id "${account_id}"
  aws configure set --profile tw-launch-${p} region "${aws_region}"
done

aws configure set --profile tw-launch-readonly sso_role_name "ReadOnly-Account-Access"
aws configure set --profile tw-launch-poweruser sso_role_name "PowerUserAccess"
aws configure set --profile tw-launch-admin sso_role_name "Admin-Account-Access"
