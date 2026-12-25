#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
[[ "$ACCOUNT" == 641224299746 ]] || { echo "Wrong Lab account: $ACCOUNT"; exit 1; }
STACK=ehr874-w3
CLIENT=$(curl -fsS https://checkip.amazonaws.com | tr -d '[:space:]')
python3 -c 'import sys,ipaddress; assert ipaddress.IPv4Address(sys.argv[1]).is_global' "$CLIENT"
echo "Account=$ACCOUNT Region=$AWS_REGION UTC=$(date -u +%FT%TZ)"
aws cloudformation validate-template --template-body file://base3.json --query Description --output text
aws cloudformation deploy --stack-name "$STACK" --template-file base3.json --parameter-overrides "Client=$CLIENT/32" --tags Project=FHIR874 Owner=24110134 --no-fail-on-empty-changeset
host=$(aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Outputs[?OutputKey=='Host'].OutputValue|[0]" --output text)
umask 077
mkdir -p tls
openssl req -x509 -newkey rsa:2048 -nodes -days 7 -keyout tls/key.pem -out tls/cert.pem -subj "/CN=$host" -addext "subjectAltName=DNS:$host" -addext "basicConstraints=critical,CA:FALSE" -addext "keyUsage=critical,digitalSignature,keyEncipherment" -addext "extendedKeyUsage=serverAuth" 2>/dev/null
cert=$(aws acm import-certificate --certificate fileb://tls/cert.pem --private-key fileb://tls/key.pem --tags Key=Project,Value=FHIR874 Key=Owner,Value=24110134 --query CertificateArn --output text)
printf '%s' "$cert" > tls/arn.txt
rm -f tls/key.pem
aws cloudformation validate-template --template-body file://full3.json --query Description --output text
aws cloudformation deploy --stack-name "$STACK" --template-file full3.json --parameter-overrides "Client=$CLIENT/32" "CertificateArn=$cert" --tags Project=FHIR874 Owner=24110134 --no-fail-on-empty-changeset
aws cloudformation describe-stacks --stack-name "$STACK" --query 'Stacks[0].{Status:StackStatus,Outputs:Outputs}' --output table
bucket=$(aws cloudformation describe-stack-resource --stack-name "$STACK" --logical-resource-id Archive --query StackResourceDetail.PhysicalResourceId --output text)
aws s3 cp full3.json "s3://$bucket/week3/full3.json"
echo "DEPLOY COMPLETE"
