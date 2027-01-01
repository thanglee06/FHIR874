"""AWS Learner Lab. No changes to thresholds, targets, or alarm actions."""
import boto3,datetime as dt,time,json,ssl,urllib.request,urllib.error
from pathlib import Path
session=boto3.Session(region_name='us-east-1')
account=session.client('sts').get_caller_identity()['Account']
stack='ehr874-w3'
cw=session.client('cloudwatch')
def now():return dt.datetime.now(dt.timezone.utc)
def check(ok,msg):
    if not ok:raise RuntimeError(msg)
check(account=='641224299746','Wrong account')
st=session.client('cloudformation').describe_stacks(StackName=stack)['Stacks'][0]
tags={x['Key']:x['Value'] for x in st['Tags']}
check(tags.get('Owner')=='24110134' and tags.get('Project')=='FHIR874','Wrong stack')
host=next(x['OutputValue'] for x in st['Outputs'] if x['OutputKey']=='Host')
names=[stack+'-'+i for i in ['EcsCpu','DbCpu','Alb5xx','Unhealthy','Denied']]
def states():
    rows=cw.describe_alarms(AlarmNames=names)['MetricAlarms']
    check(len(rows)==5 and all(not a['ActionsEnabled'] and not any(a.get(k) for k in ['AlarmActions','OKActions','InsufficientDataActions']) for a in rows),'Unsafe actions or missing alarms')
    return {a['AlarmName']:a['StateValue'] for a in rows}
def show(label):
    s=states()
    print(now().isoformat(),account,'us-east-1',label,flush=True)
    for n in names:print(n,s[n],flush=True)
    return s
def wait_for(value,seconds,keys):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        s=states()
        if all(s[n]==value for n in keys):return
        time.sleep(10)
    show('TIMEOUT')
    raise RuntimeError(value+' timeout')
wait_for('OK',360,names)
show('baseline')
start=now()
ctx=ssl.create_default_context(cafile='tls/cert.pem')
for i in range(3):
    for j in range(4):
        try:
            with urllib.request.urlopen('https://'+host+'/fhir/Patient',context=ctx,timeout=8) as res:
                raise RuntimeError('Expected 401')
        except urllib.error.HTTPError as e:
            check(e.code==401,str(e.code))
            e.close()
    print(now().isoformat(),'4 x HTTP 401',flush=True)
    if i<2:time.sleep(60)
wait_for('ALARM',150,names[-1:])
show('real DeniedRequests')
for n in names[:-1]:
    cw.set_alarm_state(AlarmName=n,StateValue='ALARM',StateReason='FHIR874 week4 controlled SetAlarmState test; no incident')
    check(states()[n]=='ALARM',n+' not seen')
    print(now().isoformat(),n,'ALARM via SetAlarmState',flush=True)
show('snapshot after simulation')
wait_for('OK',480,names)
show('automatic recovery')
def history(n):
    return cw.describe_alarm_history(AlarmName=n,HistoryItemType='StateUpdate',StartDate=start,ScanBy='TimestampAscending')['AlarmHistoryItems']
for n in names:
    for retry in range(8):
        rows=history(n)
        events=[json.loads(x['HistoryData']) for x in rows]
        changes=[(e['oldState']['stateValue'],e['newState']['stateValue']) for e in events]
        if ('OK','ALARM') in changes and ('ALARM','OK') in changes:break
        time.sleep(5)
    else:raise RuntimeError('History incomplete '+n)
    for row,event in zip(rows,events):
        print(row['Timestamp'].isoformat(),n,event['oldState']['stateValue'],'->',event['newState']['stateValue'],flush=True)
print('PASS 5 histories: 1 metric test and 4 state simulations')
