import json, pathlib, base64, gzip
from base import *
# Base stage retains only network, DB and ALB; final template adds protected HTTPS.
# Use generated secrets, no secrets or private certificate keys in Git.
R['Front']['Properties']['SecurityGroupIngress'].append(dict(IpProtocol='tcp',FromPort=443,ToPort=443,CidrIp={'Ref':'Client'}))
R['Db']['Properties']['EngineVersion']='18.3'
R['Logs']['Properties']['RetentionInDays']=1
R['Archive']['Properties']['BucketEncryption']={'ServerSideEncryptionConfiguration':[{'ServerSideEncryptionByDefault':{'SSEAlgorithm':'aws:kms'}}]}
# Use a separate audit bucket policy and trail with immutable log validation.
# CloudTrail requires GetBucketAcl, PutObject and bucket-owner-full-control.
trailname='ehr874-week3'
trailarn=sub('arn:aws:cloudtrail:${AWS::Region}:${AWS::AccountId}:trail/'+trailname)
policy=add('AuditBucketPolicy','S3::BucketPolicy',Bucket=bucket,PolicyDocument={'Version':'2012-10-17','Statement':[
 {'Sid':'AWSCloudTrailAclCheck','Effect':'Allow','Principal':{'Service':'cloudtrail.amazonaws.com'},'Action':'s3:GetBucketAcl','Resource':attr('Archive','Arn'),'Condition':{'StringEquals':{'aws:SourceArn':trailarn}}},
 {'Sid':'AWSCloudTrailWrite','Effect':'Allow','Principal':{'Service':'cloudtrail.amazonaws.com'},'Action':'s3:PutObject','Resource':sub('${Archive.Arn}/AWSLogs/${AWS::AccountId}/*'),'Condition':{'StringEquals':{'s3:x-amz-acl':'bucket-owner-full-control','aws:SourceArn':trailarn}}}]})
# CloudTrail with default SSE-S3 bucket encryption: RDS already uses KMS.
# Avoid default SSE-KMS on trail bucket without key policy granting CloudTrail access.
R['Archive']['Properties']['BucketEncryption']={'ServerSideEncryptionConfiguration':[{'ServerSideEncryptionByDefault':{'SSEAlgorithm':'AES256'}}]}
trail=add('Trail','CloudTrail::Trail',TrailName=trailname,S3BucketName=bucket,IsLogging=True,IsMultiRegionTrail=False,EnableLogFileValidation=True,IncludeGlobalServiceEvents=False,EventSelectors=[{'ReadWriteType':'All','IncludeManagementEvents':True}])
R['Trail']['DependsOn']='AuditBucketPolicy'
viewer_secret=add('ViewerPassword','SecretsManager::Secret',GenerateSecretString={'PasswordLength':32,'ExcludePunctuation':True})
# Stage 1: do not expose any application over plaintext.
R['Http']['Properties']['DefaultActions']=[{'Type':'fixed-response','FixedResponseConfig':{'StatusCode':'403','ContentType':'text/plain','MessageBody':'HTTPS required'}}]
baseout=dict(Bucket=bucket,Host=attr('Balancer','DNSName'),DB=instance,Cluster=cluster,Log=logs,Target=target,Vpc=v)
params={'Client':dict(Type='String',AllowedPattern=r'[0-9.]+/32')}
def write(name,parameters,outputs):
    pathlib.Path(name).write_text(json.dumps(dict(Parameters=parameters,Resources=R,Outputs={k:{'Value':x} for k,x in outputs.items()}),indent=2),encoding='utf8')
write('base3.json',params,baseout)
import contextlib,io
# Import successful week-2 container recipe; it uses the upgraded viewer and data.
with contextlib.redirect_stdout(io.StringIO()):
    import build
task=build.task
R['Task']['Properties']['ContainerDefinitions'][1]['Secrets']=[dict(Name='VIEWER_PASSWORD',ValueFrom=viewer_secret)]
# Reuse observed image digests; no public tag drift.
R['Task']['Properties']['ContainerDefinitions'][0]['Image']='hapiproject/hapi@sha256:08afec00897a5813b165ff2e8b03ca075986493518bd7a279b9f7c0b89de152f'
R['Task']['Properties']['ContainerDefinitions'][1]['Image']='public.ecr.aws/docker/library/python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
params=dict(params,CertificateArn={'Type':'String','Description':'ACM certificate for ALB DNS; imported in stage 2'})
R['Http']['Properties']['DefaultActions']=[{'Type':'redirect','RedirectConfig':{'Protocol':'HTTPS','Port':'443','StatusCode':'HTTP_301'}}]
https=add('Https','ElasticLoadBalancingV2::Listener',LoadBalancerArn=lb,Port=443,Protocol='HTTPS',Certificates=[{'CertificateArn':{'Ref':'CertificateArn'}}],SslPolicy='ELBSecurityPolicy-TLS13-1-2-2021-06',DefaultActions=[dict(Type='forward',TargetGroupArn=target)])
R['Http']['DependsOn']='Https'
R['Service']['DependsOn']=['Https','Internet']
# CloudWatch standard metrics and an audit filter. No SNS subscription.
def dims(**kw):return [{'Name':k,'Value':v} for k,v in kw.items()]
ecs_dims=dims(ClusterName=cluster,ServiceName=attr('Service','Name'))
rds_dims=dims(DBInstanceIdentifier=instance)
alb_dims=dims(LoadBalancer=attr('Balancer','LoadBalancerFullName'))
target_dims=dims(LoadBalancer=attr('Balancer','LoadBalancerFullName'),TargetGroup=attr('Target','TargetGroupFullName'))
def alarm(n,ns,metric,dimensions,threshold,stat='Average',cmp='GreaterThanOrEqualToThreshold'):
    return add(n,'CloudWatch::Alarm',AlarmName=sub('${AWS::StackName}-'+n),Namespace=ns,MetricName=metric,Dimensions=dimensions,Threshold=threshold,Statistic=stat,Period=60,EvaluationPeriods=2,DatapointsToAlarm=2,ComparisonOperator=cmp,TreatMissingData='notBreaching',ActionsEnabled=False)
alarm('EcsCpu','AWS/ECS','CPUUtilization',ecs_dims,80)
alarm('DbCpu','AWS/RDS','CPUUtilization',rds_dims,80)
alarm('Alb5xx','AWS/ApplicationELB','HTTPCode_Target_5XX_Count',alb_dims,1,'Sum')
alarm('Unhealthy','AWS/ApplicationELB','UnHealthyHostCount',target_dims,1,'Maximum')
add('DeniedFilter','Logs::MetricFilter',LogGroupName=logs,FilterPattern='{ $.type = "audit" && $.status = 401 }',MetricTransformations=[{'MetricNamespace':'FHIR874','MetricName':'DeniedRequests','MetricValue':'1','DefaultValue':0}])
alarm('Denied','FHIR874','DeniedRequests',[],3,'Sum')
def metric(ns,name,dimensions):
    return [ns,name,*[z for d in dimensions for z in (d['Name'],d['Value'])]]
widgets=[]
for i,(title,ns,name,ds,stat) in enumerate([
 ('ECS CPU','AWS/ECS','CPUUtilization',ecs_dims,'Average'),('ECS Memory','AWS/ECS','MemoryUtilization',ecs_dims,'Average'),('RDS CPU','AWS/RDS','CPUUtilization',rds_dims,'Average'),('RDS Connections','AWS/RDS','DatabaseConnections',rds_dims,'Average'),('ALB errors 5xx','AWS/ApplicationELB','HTTPCode_Target_5XX_Count',alb_dims,'Sum'),('Denied requests','FHIR874','DeniedRequests',[],'Sum')]):
    widgets.append({'type':'metric','x':(i%2)*12,'y':(i//2)*6,'width':12,'height':6,'properties':{'title':title,'metrics':[metric(ns,name,ds)],'region':{'Ref':'AWS::Region'},'stat':stat,'period':60,'view':'timeSeries'}})
# Fn::Sub uses placeholders constructed from values rather than Intrinsics inside DashboardBody string.
def refs(x):
    if isinstance(x,dict):
        if 'Ref' in x:return '${'+x['Ref']+'}'
        if 'Fn::GetAtt' in x:return '${'+'.'.join(x['Fn::GetAtt'])+'}'
        return {k:refs(v) for k,v in x.items()}
    if isinstance(x,list):return [refs(v) for v in x]
    return x
dashboard=add('Dashboard','CloudWatch::Dashboard',DashboardName=sub('${AWS::StackName}-monitoring'),DashboardBody=sub(json.dumps(refs({'widgets':widgets}))))
write('full3.json',params,dict(baseout,ViewerSecret=viewer_secret,Dashboard=dashboard,Trail=trail,Service=attr('Service','Name')))
