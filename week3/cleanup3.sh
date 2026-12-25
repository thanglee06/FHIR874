#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
STACK=ehr874-w3
[[ $(aws sts get-caller-identity --query Account --output text) == 641224299746 ]]
[[ $(aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Tags[?Key=='Project'].Value | [0]" --output text) == FHIR874 ]]
aws cloudtrail stop-logging --name ehr874-week3 || true
b=$(aws cloudformation describe-stack-resource --stack-name "$STACK" --logical-resource-id Archive --query StackResourceDetail.PhysicalResourceId --output text)
[[ "$b" == ehr874-w3-archive-* ]] && aws s3 rm "s3://$b/" --recursive
aws cloudformation delete-stack --stack-name "$STACK"
aws cloudformation wait stack-delete-complete --stack-name "$STACK"
if [[ -f tls/arn.txt ]]; then aws acm delete-certificate --certificate-arn "$(cat tls/arn.txt)"; fi
echo "Account=641224299746 Region=$AWS_REGION UTC=$(date -u +%FT%TZ) stack deleted"
