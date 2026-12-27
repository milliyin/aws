import json


def express_app(cfg):
    fields=json.dumps({f["key"]:f for f in cfg["fields"]},separators=(",",":"),sort_keys=True)
    required=json.dumps([f["key"] for f in cfg["fields"] if f.get("required")])
    key=next(f["key"] for f in cfg["fields"] if f.get("identifier"))
    resource=cfg["resource"]
    return f'''"use strict";
const express=require("express");
const cors=require("cors");
const crypto=require("crypto");
const {{DynamoDBClient}}=require("@aws-sdk/client-dynamodb");
const {{DynamoDBDocumentClient,ScanCommand,GetCommand,PutCommand,DeleteCommand}}=require("@aws-sdk/lib-dynamodb");
const app=express();
app.disable("x-powered-by"); app.use(cors()); app.use(express.json({{limit:"32kb"}}));
const table=process.env.TABLE_NAME; if(!table) throw new Error("TABLE_NAME is required");
const db=DynamoDBDocumentClient.from(new DynamoDBClient({{}}),{{marshallOptions:{{removeUndefinedValues:true}}}});
const fields={fields}; const required={required}; const key={json.dumps(key)};
function clean(input){{
  if(!input||Array.isArray(input)||typeof input!=="object") throw new Error("JSON object required");
  const out={{}};
  for(const name of Object.keys(input)){{
    const spec=fields[name]; if(!spec) throw new Error("unknown field: "+name);
    let value=input[name],kind=spec.type||"text";
    if(kind==="number"){{value=Number(value);if(!Number.isFinite(value))throw new Error(name+" must be a number");}}
    else if(kind==="checkbox"){{if(typeof value!=="boolean")throw new Error(name+" must be boolean");}}
    else {{if(typeof value!=="string")throw new Error(name+" must be text");if(value.length>(spec.maximum||500))throw new Error(name+" is too long");}}
    if(kind==="select"&&!spec.options.includes(value))throw new Error(name+" is not allowed"); out[name]=value;
  }}
  for(const name of required)if(out[name]===undefined||out[name]===null||out[name]==="")throw new Error("missing field: "+name);
  return out;
}}
const bad=(res,e)=>res.status(400).json({{error:e.message}}), missing=res=>res.status(404).json({{error:"not found"}});
app.get("/health",(req,res)=>res.json({{ok:true}}));
app.get("/{resource}",async(req,res,next)=>{{try{{const x=await db.send(new ScanCommand({{TableName:table,Limit:100}}));res.json({{items:x.Items||[]}})}}catch(e){{next(e)}}}});
app.post("/{resource}",async(req,res,next)=>{{try{{const x=clean(req.body);x[key]=x[key]||crypto.randomUUID();await db.send(new PutCommand({{TableName:table,Item:x,ConditionExpression:"attribute_not_exists(#k)",ExpressionAttributeNames:{{"#k":key}}}}));res.status(201).json(x)}}catch(e){{if(e.name==="ConditionalCheckFailedException")return res.status(409).json({{error:"conflict"}});if(e.message&&e.message.match(/field|required|must|allowed|object|long/))return bad(res,e);next(e)}}}});
app.route("/{resource}/:id")
.get(async(req,res,next)=>{{try{{const x=await db.send(new GetCommand({{TableName:table,Key:{{[key]:req.params.id}}}}));x.Item?res.json(x.Item):missing(res)}}catch(e){{next(e)}}}})
.put(async(req,res,next)=>{{try{{const x=clean(req.body);x[key]=req.params.id;await db.send(new PutCommand({{TableName:table,Item:x,ConditionExpression:"attribute_exists(#k)",ExpressionAttributeNames:{{"#k":key}}}}));res.json(x)}}catch(e){{if(e.name==="ConditionalCheckFailedException")return missing(res);if(e.message&&e.message.match(/field|required|must|allowed|object|long/))return bad(res,e);next(e)}}}})
.delete(async(req,res,next)=>{{try{{const x=await db.send(new DeleteCommand({{TableName:table,Key:{{[key]:req.params.id}},ConditionExpression:"attribute_exists(#k)",ExpressionAttributeNames:{{"#k":key}},ReturnValues:"ALL_OLD"}}));res.json(x.Attributes)}}catch(e){{e.name==="ConditionalCheckFailedException"?missing(res):next(e)}}}});
app.use((err,req,res,next)=>{{console.error(err);res.status(500).json({{error:"internal error"}})}});
app.listen(8080,"0.0.0.0",()=>console.log("listening on 8080"));
'''


def updater_script():
    return r'''#!/bin/bash
set -euo pipefail
umask 027
ROOT=/opt/labapp
WORK=$(mktemp -d "$ROOT/.update.XXXXXX")
trap 'rm -rf "$WORK"' EXIT
fallback(){
  code=$?
  if test -L "$ROOT/current" && test -f "$ROOT/current/app.js"; then
    echo "Update failed; keeping the previous validated release" >&2
    exit 0
  fi
  exit "$code"
}
trap fallback ERR
aws s3 cp "s3://$ARTIFACT_BUCKET/$ARTIFACT_PREFIX/current.zip" "$WORK/backend.zip" --region "$AWS_REGION"
if unzip -Z1 "$WORK/backend.zip" | grep -Eq '(^|/)\.\.?(/|$)|^/'; then echo "unsafe archive paths" >&2; exit 1; fi
mkdir "$WORK/release"
unzip -q "$WORK/backend.zip" -d "$WORK/release"
test -f "$WORK/release/app.js" && test -f "$WORK/release/package.json"
cd "$WORK/release"
npm install --omit=dev --ignore-scripts --no-audit --no-fund
node --check app.js
RELEASE="$ROOT/releases/$(date +%Y%m%d%H%M%S)-$$"
mkdir -p "$ROOT/releases"
mv "$WORK/release" "$RELEASE"
chown -R labapp:labapp "$RELEASE"
ln -sfn "$RELEASE" "$ROOT/current.new"
mv -Tf "$ROOT/current.new" "$ROOT/current"
find "$ROOT/releases" -mindepth 1 -maxdepth 1 -type d ! -samefile "$RELEASE" -exec rm -rf -- {} +
'''


def user_data():
    updater=updater_script()
    return f'''#!/bin/bash
set -euxo pipefail
dnf install -y nodejs npm unzip awscli
useradd --system --home-dir /opt/labapp --shell /sbin/nologin labapp
install -d -m 0750 -o root -g labapp /opt/labapp
install -d -m 0750 -o root -g labapp /opt/labapp/releases
cat >/usr/local/sbin/labapp-update <<'UPDATER'
{updater}UPDATER
chmod 0750 /usr/local/sbin/labapp-update
cat >/etc/systemd/system/labapp-update.service <<'UNIT'
[Unit]
Description=Stage current lab backend safely
After=network-online.target
Wants=network-online.target
[Service]
Type=oneshot
RemainAfterExit=yes
Environment=ARTIFACT_BUCKET=${{ArtifactBucket}}
Environment=ARTIFACT_PREFIX=${{ArtifactPrefix}}
Environment=AWS_REGION=${{AWS::Region}}
ExecStart=/usr/local/sbin/labapp-update
UNIT
cat >/etc/systemd/system/labapp.service <<'UNIT'
[Unit]
Description=Lab Express application
Requires=labapp-update.service
After=labapp-update.service
[Service]
Type=simple
User=labapp
Group=labapp
Environment=TABLE_NAME=${{Table}}
WorkingDirectory=/opt/labapp/current
ExecStart=/usr/bin/node /opt/labapp/current/app.js
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable labapp.service
systemctl start labapp.service
'''


def cfn(cfg):
    key=next(f["key"] for f in cfg["fields"] if f.get("identifier"))
    ud="\n".join("          "+line for line in user_data().splitlines())
    return f'''AWSTemplateFormatVersion: '2010-09-09'
Description: Persistent EC2 Express lab for {cfg['name']}
Parameters:
  ArtifactBucket: {{Type: String, AllowedPattern: '^[a-z0-9.-]{{3,63}}$'}}
  ArtifactPrefix: {{Type: String, Default: 'aws-lab/{cfg['name']}/backend', AllowedPattern: '^[A-Za-z0-9!_.*()/-]+$'}}
  LatestAmiId:
    Type: AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>
    Default: /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64
  DeploymentAz: {{Type: AWS::EC2::AvailabilityZone::Name}}
  SetDeploymentAz: {{Type: String, AllowedValues: ['true','false'], Default: 'true'}}
Conditions:
  UseDeploymentAz: !Equals [!Ref SetDeploymentAz, 'true']
Resources:
  Vpc:
    Type: AWS::EC2::VPC
    Properties: {{CidrBlock: 10.42.0.0/16, EnableDnsSupport: true, EnableDnsHostnames: true}}
  InternetGateway: {{Type: AWS::EC2::InternetGateway}}
  GatewayAttachment:
    Type: AWS::EC2::VPCGatewayAttachment
    Properties: {{VpcId: !Ref Vpc, InternetGatewayId: !Ref InternetGateway}}
  PublicSubnet:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref Vpc
      CidrBlock: 10.42.1.0/24
      AvailabilityZone: !If [UseDeploymentAz, !Ref DeploymentAz, !Ref 'AWS::NoValue']
      MapPublicIpOnLaunch: true
  PublicRouteTable:
    Type: AWS::EC2::RouteTable
    Properties: {{VpcId: !Ref Vpc}}
  DefaultRoute:
    Type: AWS::EC2::Route
    DependsOn: GatewayAttachment
    Properties: {{RouteTableId: !Ref PublicRouteTable, DestinationCidrBlock: 0.0.0.0/0, GatewayId: !Ref InternetGateway}}
  SubnetRouteAssociation:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties: {{SubnetId: !Ref PublicSubnet, RouteTableId: !Ref PublicRouteTable}}
  AppSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: Public HTTP to lab app only
      VpcId: !Ref Vpc
      SecurityGroupIngress: [{{IpProtocol: tcp, FromPort: 8080, ToPort: 8080, CidrIp: 0.0.0.0/0}}]
  Table:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions: [{{AttributeName: {key}, AttributeType: S}}]
      KeySchema: [{{AttributeName: {key}, KeyType: HASH}}]
      DeletionProtectionEnabled: true
  InstanceRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument: {{Version: '2012-10-17', Statement: [{{Effect: Allow, Principal: {{Service: ec2.amazonaws.com}}, Action: 'sts:AssumeRole'}}]}}
      ManagedPolicyArns: [!Sub 'arn:${{AWS::Partition}}:iam::aws:policy/AmazonSSMManagedInstanceCore']
      Policies:
      - PolicyName: ReadArtifactAndUseTable
        PolicyDocument:
          Version: '2012-10-17'
          Statement:
          - Effect: Allow
            Action: ['s3:GetObject']
            Resource: !Sub 'arn:${{AWS::Partition}}:s3:::${{ArtifactBucket}}/${{ArtifactPrefix}}/*'
          - Effect: Allow
            Action: ['dynamodb:GetItem','dynamodb:PutItem','dynamodb:DeleteItem','dynamodb:Scan']
            Resource: !GetAtt Table.Arn
  InstanceProfile:
    Type: AWS::IAM::InstanceProfile
    Properties: {{Roles: [!Ref InstanceRole]}}
  Instance:
    Type: AWS::EC2::Instance
    DependsOn: DefaultRoute
    Properties:
      ImageId: !Ref LatestAmiId
      InstanceType: t3.micro
      SubnetId: !Ref PublicSubnet
      SecurityGroupIds: [!Ref AppSecurityGroup]
      IamInstanceProfile: !Ref InstanceProfile
      UserData:
        Fn::Base64: !Sub |
{ud}
  ElasticIp: {{Type: AWS::EC2::EIP, Properties: {{Domain: vpc}}}}
  ElasticIpAssociation:
    Type: AWS::EC2::EIPAssociation
    Properties: {{AllocationId: !GetAtt ElasticIp.AllocationId, InstanceId: !Ref Instance}}
  WebsiteBucket:
    Type: AWS::S3::Bucket
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
    Properties:
      WebsiteConfiguration: {{IndexDocument: index.html}}
      PublicAccessBlockConfiguration: {{BlockPublicAcls: true, IgnorePublicAcls: true, BlockPublicPolicy: false, RestrictPublicBuckets: false}}
      OwnershipControls: {{Rules: [{{ObjectOwnership: BucketOwnerEnforced}}]}}
  WebsitePolicy:
    Type: AWS::S3::BucketPolicy
    Properties:
      Bucket: !Ref WebsiteBucket
      PolicyDocument:
        Version: '2012-10-17'
        Statement: [{{Sid: WebsiteReadOnly, Effect: Allow, Principal: '*', Action: 's3:GetObject', Resource: !Sub '${{WebsiteBucket.Arn}}/*'}}]
Outputs:
  InstanceId: {{Value: !Ref Instance}}
  ApiUrl: {{Value: !Sub 'http://${{ElasticIp}}:8080'}}
  WebsiteBucket: {{Value: !Ref WebsiteBucket}}
  WebsiteUrl: {{Value: !GetAtt WebsiteBucket.WebsiteURL}}
  TableName: {{Value: !Ref Table}}
'''
