#!/usr/bin/env bash

set -u

step () {
  printf "🔷 $1 \n"
}

question () {
  printf "❓ $1 \n"
}

warn () {
  printf "⛔ $1 \n"
}

success () {
  printf "\n🍺 $1 \n\n"
}

environment_exists () {
  if [[ "$1" == "${TEST_ENVIRONMENTS_PREFIX}"* ]]; then
     return 0
  fi

  for E_TEST in $ALLOWED_ENVIRONMENTS; do
    if [[ "$E_TEST" == "$1" ]]; then
      return 0
    fi
  done

  return 1
}

terraform_workspace () {
  echo "${ENVIRONMENT}"
}

aws_account_number () {
  echo "$(aws sts get-caller-identity --query 'Account' --output text)"
}

aws_ecr_login () {
  step "Docker AWS/ECR Login"
  aws ecr get-login-password | docker login --username AWS --password-stdin "$(aws_account_number).dkr.ecr.${AWS_DEFAULT_REGION}.amazonaws.com"
}

terraform_init_and_select_workspace () {
  WORKSPACE="${1}"

  if [[ -z "${WORKSPACE}" ]]; then
    echo "Usage: $0 <workspace>"
    return 1
  fi

  terraform init -backend-config="bucket=tw-launch-${TF_VAR_country_code}-$(aws_account_number)" -backend-config="dynamodb_table=tw-launch-${TF_VAR_country_code}-terraform-lock" -upgrade
  if [[ $(terraform workspace show) != "${WORKSPACE}" ]]; then
    # select doesnt actually need quotes.
    # vim syntax highlighting was screwing up
    step "select|create workspace '${WORKSPACE}'"
    terraform workspace "select" "${WORKSPACE}" > /dev/null 2>&1 || terraform workspace new "${WORKSPACE}" > /dev/null
  else
    step "workspace '${WORKSPACE}' already selected"
  fi
}

docker_image () {
  SERVER_OR_CLIENT="${1}"
  TAG="${2}"
  echo "$(aws_account_number).dkr.ecr.${AWS_DEFAULT_REGION}.amazonaws.com/${PROJECT_NAME}-${TF_VAR_country_code}-${SERVER_OR_CLIENT}:${TAG}"
}

ecr_docker_image_exists_remotely () {
  SERVER_OR_CLIENT="${1}"
  TAG="${2}"

  aws ecr describe-images --region $AWS_DEFAULT_REGION --repository-name $PROJECT_NAME-$SERVER_OR_CLIENT --image-ids imageTag=$TAG
}

docker_build_if_necessary () {
  SERVER_OR_CLIENT="${1}"
  TAG="${2}"

  if [[ -z "${SERVER_OR_CLIENT}" ]] && [[ -z "${TAG}" ]]; then
    echo "Usage: $0 <server|client> <tag>"
    return 1
  fi

  set +e
  ecr_docker_image_exists_remotely $SERVER_OR_CLIENT $TAG
  if [[ "$?" != "0" ]]; then
		set -e
    step "Build & push $SERVER_OR_CLIENT image"
    ./scripts/build-and-push-image.sh $SERVER_OR_CLIENT $TAG
	else
		step "Not necessary. skip."
  fi
	set -e
}
