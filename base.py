import json
R={}
def add(name,kind,**p):
    R[name]={'Type':'AWS::'+kind,'Properties':p}
    return {'Ref':name}
def attr(n,k):return {'Fn::GetAtt':[n,k]}
def sub(s):return {'Fn::Sub':s}
v=add('Vpc','EC2::VPC',CidrBlock='10.87.0.0/16',EnableDnsHostnames=True,EnableDnsSupport=True)
gw=add('Gateway','EC2::InternetGateway')
add('Attach','EC2::VPCGatewayAttachment',VpcId=v,InternetGatewayId=gw)
rt=add('Routes','EC2::RouteTable',VpcId=v)
add('Internet','EC2::Route',RouteTableId=rt,GatewayId=gw,DestinationCidrBlock='0.0.0.0/0')
R['Internet']['DependsOn']='Attach'
pub=[];priv=[]
for i in range(4):
    sn=add('Net'+str(i),'EC2::Subnet',VpcId=v,CidrBlock=f'10.87.{i}.0/24',AvailabilityZone={'Fn::Select':[i%2,{'Fn::GetAZs':''}]})
    if i<2:
        pub.append(sn)
        add('Link'+str(i),'EC2::SubnetRouteTableAssociation',RouteTableId=rt,SubnetId=sn)
    else:priv.append(sn)
def sg(n,port,**source):
    return add(n,'EC2::SecurityGroup',VpcId=v,GroupDescription=n,SecurityGroupIngress=[dict(IpProtocol='tcp',FromPort=port,ToPort=port,**source)])
front=sg('Front',80,CidrIp={'Ref':'Client'})
app=sg('App',8000,SourceSecurityGroupId=front)
db=sg('Database',5432,SourceSecurityGroupId=app)
bucket=add('Archive','S3::Bucket',PublicAccessBlockConfiguration=dict(BlockPublicAcls=True,BlockPublicPolicy=True,IgnorePublicAcls=True,RestrictPublicBuckets=True),BucketEncryption={'ServerSideEncryptionConfiguration':[{'ServerSideEncryptionByDefault':{'SSEAlgorithm':'AES256'}}]})
group=add('DbGroup','RDS::DBSubnetGroup',DBSubnetGroupDescription='Private only',SubnetIds=priv)
secret=add('Password','SecretsManager::Secret',GenerateSecretString={'PasswordLength':28,'ExcludePunctuation':True})
instance=add('Db','RDS::DBInstance',DBInstanceClass='db.t3.micro',Engine='postgres',DBName='ehr',MasterUsername='ehradmin',MasterUserPassword=sub('{{resolve:secretsmanager:${Password}:SecretString}}'),StorageEncrypted=True,StorageType='gp2',AllocatedStorage='20',PubliclyAccessible=False,MultiAZ=False,DBSubnetGroupName=group,VPCSecurityGroups=[db],BackupRetentionPeriod=0,MonitoringInterval=0)
R['Db'].update(DeletionPolicy='Delete',UpdateReplacePolicy='Delete')
cluster=add('Cluster','ECS::Cluster')
lb=add('Balancer','ElasticLoadBalancingV2::LoadBalancer',Subnets=pub,SecurityGroups=[front],Scheme='internet-facing',Type='application')
R['Balancer']['DependsOn']='Attach'
target=add('Target','ElasticLoadBalancingV2::TargetGroup',TargetType='ip',Port=8000,Protocol='HTTP',VpcId=v,HealthCheckPath='/health',HealthCheckIntervalSeconds=15,HealthyThresholdCount=2,TargetGroupAttributes=[{'Key':'deregistration_delay.timeout_seconds','Value':'10'}])
add('Http','ElasticLoadBalancingV2::Listener',LoadBalancerArn=lb,Port=80,Protocol='HTTP',DefaultActions=[dict(Type='forward',TargetGroupArn=target)])
logs=add('Logs','Logs::LogGroup',RetentionInDays=1)
def save():
    out=dict(Bucket=bucket,Host=attr('Balancer','DNSName'),DB=instance,Cluster=cluster,Log=logs,Target=target,Vpc=v)
    print(json.dumps(dict(Parameters={'Client':dict(Type='String',AllowedPattern=r'[0-9.]+/32')},Resources=R,Outputs={k:{'Value':x} for k,x in out.items()})))
if __name__=='__main__':save()
