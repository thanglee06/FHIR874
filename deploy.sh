#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
[[ $(aws sts get-caller-identity --query Account --output text) == 641224299746 ]] || { echo 'Wrong Learner Lab account'; exit 1; }
aws iam get-role --role-name LabRole --query Role.Arn
python3 -c 'import sys,ipaddress; assert ipaddress.IPv4Address(sys.argv[1]).is_global' "${1:?Pass your PC public IPv4}"
for file in base.json full.json; do
    aws cloudformation deploy --stack-name ehr874 --template-file "$file" --parameter-overrides "Client=$1/32" --tags Project=FHIR874 Owner=24110134 --no-fail-on-empty-changeset
    aws cloudformation describe-stacks --stack-name ehr874 --query 'Stacks[0].Outputs' --output table
    if [ "$file" = base.json ]; then
        b=$(aws cloudformation describe-stack-resource --stack-name ehr874 --logical-resource-id Archive --query StackResourceDetail.PhysicalResourceId --output text)
        aws s3 cp full.json "s3://$b/week2/full.json"
    fi
done
