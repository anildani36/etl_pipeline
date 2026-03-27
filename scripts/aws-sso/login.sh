#!/usr/bin/env bash

set -euo pipefail

PROFILE="${1:-tw-launch-readonly}"
aws sso login --profile "${PROFILE}"
