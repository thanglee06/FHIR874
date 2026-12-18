from base import *
import gzip,base64,pathlib
def pack(data):
    return base64.b64encode(gzip.compress(data,mtime=0)).decode()
def env(**kw):return [dict(Name=k,Value=v) for k,v in kw.items()]
def log(prefix):
    return dict(LogDriver='awslogs',Options={'awslogs-region':{'Ref':'AWS::Region'},'awslogs-group':logs,'awslogs-stream-prefix':prefix})
hapi=dict(Name='hapi',Image='hapiproject/hapi:latest',Essential=True,LogConfiguration=log('server'),
    Environment=env(SPRING_DATASOURCE_URL=sub('jdbc:postgresql://${Db.Endpoint.Address}:5432/ehr?sslmode=require'),SPRING_DATASOURCE_USERNAME='ehradmin',SPRING_DATASOURCE_DRIVER_CLASS_NAME='org.postgresql.Driver',HIBERNATE_DIALECT='ca.uhn.fhir.jpa.model.dialect.HapiFhirPostgresDialect',SPRING_JPA_PROPERTIES_HIBERNATE_DIALECT='ca.uhn.fhir.jpa.model.dialect.HapiFhirPostgresDialect',JAVA_TOOL_OPTIONS='-Xms512m -Xmx2600m',HAPI_FHIR_FHIR_VERSION='R4'),
    Secrets=[dict(Name='SPRING_DATASOURCE_PASSWORD',ValueFrom=secret)])
files={f:pathlib.Path(f).read_text(encoding='utf8') for f in ['viewer.py','index.html','data.json']}
boot="import gzip,base64,json,pathlib,runpy;d=json.loads(gzip.decompress(base64.b64decode('"+pack(json.dumps(files).encode())+"')));[pathlib.Path(k).write_text(v,encoding='utf8') for k,v in d.items()];runpy.run_path('viewer.py',run_name='__main__')"
web=dict(Name='web',Image='public.ecr.aws/docker/library/python:3.12-slim',Essential=True,WorkingDirectory='/tmp',EntryPoint=['python','-c'],Command=[boot],PortMappings=[dict(ContainerPort=8000)],Environment=env(FHIR_URL='http://127.0.0.1:8080/fhir'),LogConfiguration=log('viewer'))
role=sub('arn:aws:iam::${AWS::AccountId}:role/LabRole')
task=add('Task','ECS::TaskDefinition',RequiresCompatibilities=['FARGATE'],Cpu='1024',Memory='4096',NetworkMode='awsvpc',ExecutionRoleArn=role,ContainerDefinitions=[hapi,web])
add('Service','ECS::Service',Cluster=cluster,DesiredCount=1,LaunchType='FARGATE',TaskDefinition=task,HealthCheckGracePeriodSeconds=900,DeploymentConfiguration={'DeploymentCircuitBreaker':{'Enable':True,'Rollback':True}},NetworkConfiguration={'AwsvpcConfiguration':dict(AssignPublicIp='ENABLED',SecurityGroups=[app],Subnets=pub)},LoadBalancers=[dict(ContainerName='web',ContainerPort=8000,TargetGroupArn=target)],PropagateTags='SERVICE')
R['Service']['DependsOn']=['Http','Internet']
save()
