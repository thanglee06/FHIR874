#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
[[ $(aws sts get-caller-identity --query Account --output text) == 641224299746 ]]
[[ $(aws cloudformation describe-stacks --stack-name ehr874 --query "Stacks[0].Tags[?Key=='Project'].Value | [0]" --output text) == FHIR874 ]]
b=$(aws cloudformation describe-stack-resource --stack-name ehr874 --logical-resource-id Archive --query StackResourceDetail.PhysicalResourceId --output text)
if [[ $b == ehr874-archive-* ]]; then aws s3 rm "s3://$b/week2/full.json"; fi
aws cloudformation delete-stack --stack-name ehr874
aws cloudformation wait stack-delete-complete --stack-name ehr874
echo 'ehr874 removed'
