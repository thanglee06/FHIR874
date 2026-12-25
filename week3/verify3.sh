#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
STACK=ehr874-w3
[[ $(aws sts get-caller-identity --query Account --output text) == 641224299746 ]]
echo "Account=641224299746 Region=$AWS_REGION UTC=$(date -u +%FT%TZ)"
out(){ aws cloudformation describe-stacks --stack-name "$STACK" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text; }
HOST=$(out Host)
export FHIR_CA_FILE="$PWD/tls/cert.pem"
export VIEWER_PASSWORD=$(aws secretsmanager get-secret-value --secret-id "$(out ViewerSecret)" --query SecretString --output text)
echo "HTTP redirect: $(curl -sI "http://$HOST/" | head -1)"
python3 test3.py "https://$HOST"
unset VIEWER_PASSWORD
aws ecs describe-services --cluster "$(out Cluster)" --services "$(out Service)" --query 'services[].{Status:status,Desired:desiredCount,Running:runningCount}' --output table
aws elbv2 describe-target-health --target-group-arn "$(out Target)" --query 'TargetHealthDescriptions[].TargetHealth.State' --output text
aws rds describe-db-instances --db-instance-identifier "$(out DB)" --query 'DBInstances[].{Status:DBInstanceStatus,Encrypted:StorageEncrypted,KMS:KmsKeyId,Public:PubliclyAccessible,Engine:EngineVersion}' --output table
aws cloudtrail get-trail-status --name "$(out Trail)" --query '{IsLogging:IsLogging,LatestDeliveryTime:LatestDeliveryTime}' --output table
aws cloudwatch describe-alarms --alarm-name-prefix "$STACK-" --query 'MetricAlarms[].{Alarm:AlarmName,Metric:MetricName,State:StateValue}' --output table
aws cloudwatch list-dashboards --dashboard-name-prefix "$STACK-" --query 'DashboardEntries[].DashboardName' --output text
aws logs filter-log-events --log-group-name "$(out Log)" --filter-pattern '{ $.type = "audit" }' --limit 12 --query 'events[].message' --output text
