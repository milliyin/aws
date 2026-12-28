import argparse,hashlib,html,json,os,py_compile,re,shutil,tempfile,zipfile
from pathlib import Path
from .validate import load,validate
from .ec2 import cfn as ec2_cfn, express_app

ROOT=Path(__file__).resolve().parents[1]

def jdump(x): return json.dumps(x,separators=(",",":"),sort_keys=True)
def identifier(cfg): return next(f["key"] for f in cfg["fields"] if f.get("identifier"))

def runtime_core(cfg):
    fields={f["key"]:f for f in cfg["fields"]}; required=[f["key"] for f in cfg["fields"] if f.get("required")]; key=identifier(cfg)
    return f'''import json,uuid,decimal,datetime\nFIELDS={fields!r}\nREQUIRED={required!r}\nKEY={key!r}\n\ndef clean(data,partial=False):\n    if not isinstance(data,dict): raise ValueError("JSON object required")\n    unknown=set(data)-set(FIELDS)\n    if unknown: raise ValueError("unknown fields: "+",".join(sorted(unknown)))\n    if not partial:\n        missing=[x for x in REQUIRED if data.get(x) in (None,"")]\n        if missing: raise ValueError("missing fields: "+",".join(missing))\n    out={{}}\n    for name,value in data.items():\n        spec=FIELDS[name]; kind=spec.get("type","text")\n        if kind=="number":\n            try: value=decimal.Decimal(str(value))\n            except decimal.InvalidOperation: raise ValueError(name+" must be a number")\n        elif kind=="checkbox": value=bool(value)\n        elif not isinstance(value,str): raise ValueError(name+" must be text")\n        if isinstance(value,str) and len(value)>int(spec.get("maximum",500)): raise ValueError(name+" is too long")\n        if kind=="select" and value not in spec.get("options",[]): raise ValueError(name+" is not allowed")\n        out[name]=value\n    return out\n\ndef encode(value):\n    if isinstance(value,decimal.Decimal): return int(value) if value%1==0 else float(value)\n    raise TypeError()\n'''

def lambda_app(cfg):
    mods=cfg["modules"]; resource=cfg["resource"]; key=identifier(cfg)
    extras=""
    if "booking" in mods: extras+='''\n    if method=="GET" and path=="/availability": return reply(200,{"available":True,"note":"Availability is advisory; transaction enforces booking"})\n    if method=="POST" and path=="/bookings":\n        return book(body)\n    if method=="POST" and path.startswith("/bookings/") and path.endswith("/cancel"): return cancel(path.split("/")[2])\n'''
    inv=""
    if "inventory" in mods: inv+='''\n    if method=="POST" and path.endswith("/order"):\n        return order(path.split("/")[-2],body)\n'''
    helpers=""
    if "booking" in mods:
        helpers='''\ndef book(data):\n    data=clean(data); start=datetime.date.fromisoformat(data["start"]); end=datetime.date.fromisoformat(data["end"])\n    if end<=start: return reply(400,{"error":"checkout must be after check-in"})\n    nights=(end-start).days\n    if nights>20: return reply(400,{"error":"stay exceeds 20-night transaction limit"})\n    item={k:(str(v) if isinstance(v,decimal.Decimal) else v) for k,v in data.items()}\n    room=item["room"]; bid=item[KEY]; tx=[]\n    tx.append({"Put":{"TableName":TABLE,"Item":marshal(item),"ConditionExpression":"attribute_not_exists(#k)","ExpressionAttributeNames":{"#k":KEY}}})\n    for n in range(nights):\n        day=str(start+datetime.timedelta(days=n)); tx.append({"Put":{"TableName":NIGHTS,"Item":marshal({"room":room,"day":day,"booking":bid}),"ConditionExpression":"attribute_not_exists(room) AND attribute_not_exists(day)"}})\n    try: client.transact_write_items(TransactItems=tx); return reply(201,item)\n    except client.exceptions.TransactionCanceledException: return reply(409,{"error":"booking conflicts with an existing stay"})\n\ndef cancel(bid):\n    got=table.get_item(Key={KEY:bid},ConsistentRead=True).get("Item")\n    if not got: return reply(404,{"error":"not found"})\n    if got.get("status")=="cancelled": return reply(409,{"error":"already cancelled"})\n    start=datetime.date.fromisoformat(got["start"]); end=datetime.date.fromisoformat(got["end"]); tx=[{"Update":{"TableName":TABLE,"Key":marshal({KEY:bid}),"UpdateExpression":"SET #s=:s","ConditionExpression":"attribute_not_exists(#s) OR #s<>:s","ExpressionAttributeNames":{"#s":"status"},"ExpressionAttributeValues":marshal({":s":"cancelled"})}}]\n    for n in range((end-start).days): tx.append({"Delete":{"TableName":NIGHTS,"Key":marshal({"room":got["room"],"day":str(start+datetime.timedelta(days=n))}),"ConditionExpression":"booking=:b","ExpressionAttributeValues":marshal({":b":bid})}})\n    try: client.transact_write_items(TransactItems=tx); return reply(200,{"id":bid,"status":"cancelled"})\n    except client.exceptions.TransactionCanceledException: return reply(409,{"error":"cancellation conflict"})\n\ndef marshal(data): return {k:serializer.serialize(v) for k,v in data.items()}\n'''
    if "inventory" in mods:
        helpers+='''\ndef order(id,data):\n    try: qty=int(data.get("quantity",0))\n    except (TypeError,ValueError): qty=0\n    if qty<=0: return reply(400,{"error":"quantity must be positive"})\n    try:\n        item=table.update_item(Key={KEY:id},UpdateExpression="SET stock=stock-:q",ConditionExpression="stock>=:q",ExpressionAttributeValues={":q":qty},ReturnValues="ALL_NEW")["Attributes"]\n        return reply(201,item)\n    except client.exceptions.ConditionalCheckFailedException: return reply(409,{"error":"insufficient stock"})\n'''
    nightinit='; NIGHTS=os.environ["NIGHTS_TABLE"]' if "booking" in mods else ''
    return runtime_core(cfg)+f'''\nimport os,boto3,base64\nTABLE=os.environ["TABLE_NAME"]{nightinit}\ndb=boto3.resource("dynamodb"); table=db.Table(TABLE); client=boto3.client("dynamodb"); serializer=boto3.dynamodb.types.TypeSerializer()\n\ndef reply(code,data): return {{"statusCode":code,"headers":{{"content-type":"application/json","access-control-allow-origin":"*"}},"body":json.dumps(data,default=encode)}}\ndef lambda_handler(event,context):\n    req=event.get("requestContext",{{}}).get("http",{{}}); method=req.get("method") or event.get("httpMethod",""); path=event.get("rawPath") or event.get("path","")\n    if method=="OPTIONS": return reply(204,{{}})\n    raw=event.get("body") or "{{}}"\n    if event.get("isBase64Encoded"): raw=base64.b64decode(raw).decode()\n    try: body=json.loads(raw)\n    except (ValueError,UnicodeError): return reply(400,{{"error":"invalid JSON"}})\n+{extras}{inv}\n    base="/{resource}"\n    rid=path[len(base)+1:] if path.startswith(base+"/") else None\n    try:\n        if method=="GET" and path==base:\n            data=table.scan(Limit=min(int((event.get("queryStringParameters") or {{}}).get("limit",50)),100)); return reply(200,{{"items":data.get("Items",[]),"next":data.get("LastEvaluatedKey")}})\n        if method=="GET" and rid:\n            item=table.get_item(Key={{KEY:rid}}).get("Item"); return reply(200,item) if item else reply(404,{{"error":"not found"}})\n        if method=="POST" and path==base:\n            item=clean(body); item.setdefault(KEY,str(uuid.uuid4())); table.put_item(Item=item,ConditionExpression="attribute_not_exists(#k)",ExpressionAttributeNames={{"#k":KEY}}); return reply(201,item)\n        if method=="PUT" and rid:\n            if not table.get_item(Key={{KEY:rid}},ConsistentRead=True).get("Item"): return reply(404,{{"error":"not found"}})\n            item=clean(body); item[KEY]=rid; table.put_item(Item=item); return reply(200,item)\n        if method=="DELETE" and rid:\n            old=table.delete_item(Key={{KEY:rid}},ConditionExpression="attribute_exists(#k)",ExpressionAttributeNames={{"#k":KEY}},ReturnValues="ALL_OLD").get("Attributes"); return reply(200,old)\n        return reply(404,{{"error":"route not found"}})\n    except ValueError as e: return reply(400,{{"error":str(e)}})\n    except client.exceptions.ConditionalCheckFailedException: return reply(409,{{"error":"conflict"}})\n{helpers}'''.replace("\n+","\n")

def memory_app(cfg,kind):
    resource=cfg["resource"]
    core=runtime_core(cfg)
    if kind=="flask":
        return core+f'''\nfrom flask import Flask,request,jsonify\napp=Flask(__name__); data={{}}\n@app.get("/health")\ndef health(): return {{"ok":True}}\n@app.route("/{resource}",methods=["GET","POST"])\ndef items():\n    if request.method=="GET": return jsonify({{"items":list(data.values())}})\n    try: item=clean(request.get_json()); item.setdefault(KEY,str(uuid.uuid4()))\n    except ValueError as e: return jsonify({{"error":str(e)}}),400\n    if item[KEY] in data: return jsonify({{"error":"conflict"}}),409\n    data[item[KEY]]=item; return jsonify(item),201\n@app.route("/{resource}/<id>",methods=["GET","PUT","DELETE"])\ndef one(id):\n    if id not in data: return jsonify({{"error":"not found"}}),404\n    if request.method=="GET": return jsonify(data[id])\n    if request.method=="DELETE": return jsonify(data.pop(id))\n    try: item=clean(request.get_json()); item[KEY]=id\n    except ValueError as e: return jsonify({{"error":str(e)}}),400\n    data[id]=item; return jsonify(item)\nif __name__=="__main__": app.run(host="0.0.0.0",port=8080)\n'''
    fields=jdump({f["key"]:f for f in cfg["fields"]}); required=jdump([f["key"] for f in cfg["fields"] if f.get("required")]); key=identifier(cfg)
    return f'''const express=require("express"); const app=express(); app.use(express.json()); const data=new Map();\nconst fields={fields}; const required={required}; const key={json.dumps(key)};\n+function clean(input){{if(!input||Array.isArray(input)||typeof input!=="object")throw Error("JSON object required");for(const k of Object.keys(input))if(!fields[k])throw Error("unknown field: "+k);for(const k of required)if(input[k]===undefined||input[k]==="")throw Error("missing field: "+k);return {{...input}}}}\n+app.get("/health",(req,res)=>res.json({{ok:true}})); app.get("/{resource}",(req,res)=>res.json({{items:[...data.values()]}}));\n+app.post("/{resource}",(req,res)=>{{try{{const x=clean(req.body);x[key]=x[key]||require("crypto").randomUUID();if(data.has(x[key]))return res.status(409).json({{error:"conflict"}});data.set(x[key],x);res.status(201).json(x)}}catch(e){{res.status(400).json({{error:e.message}})}}}});\n+app.route("/{resource}/:id").get((req,res)=>data.has(req.params.id)?res.json(data.get(req.params.id)):res.status(404).json({{error:"not found"}})).put((req,res)=>{{if(!data.has(req.params.id))return res.status(404).json({{error:"not found"}});try{{const x=clean(req.body);x[key]=req.params.id;data.set(req.params.id,x);res.json(x)}}catch(e){{res.status(400).json({{error:e.message}})}}}}).delete((req,res)=>{{if(!data.has(req.params.id))return res.status(404).json({{error:"not found"}});const x=data.get(req.params.id);data.delete(req.params.id);res.json(x)}}); app.listen(8080,"0.0.0.0");\n'''.replace("\n+","\n")

def frontend(cfg):
    version=hashlib.sha256(jdump(cfg).encode()).hexdigest()[:12]
    inputs=[]; heads=[]; cells=[]
    for f in cfg["fields"]:
        key=html.escape(f["key"]); label=html.escape(f.get("label",key)); typ="number" if f.get("type")=="number" else "date" if f.get("type")=="date" else "text"
        if f.get("type")=="select": inputs.append(f'<label>{label}<select name="{key}">'+''.join(f'<option>{html.escape(str(x))}</option>' for x in f["options"])+"</select></label>")
        else: inputs.append(f'<label>{label}<input name="{key}" type="{typ}"'+(" required" if f.get("required") else "")+"></label>")
        if f.get("visible",True): heads.append(f"<th>{label}</th>"); cells.append(f["key"])
    page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{html.escape(cfg['title'])}</title><link rel="stylesheet" href="style.css?v={version}"></head><body><main><h1>{html.escape(cfg['title'])}</h1><p id="state">Ready</p><form id="form">{''.join(inputs)}<button>Save</button></form><div class="scroll"><table><thead><tr>{''.join(heads)}<th>Actions</th></tr></thead><tbody id="rows"></tbody></table></div></main><script src="config.js?v={version}"></script><script src="script.js?v={version}"></script></body></html>'''
    js=f'''const base=window.APP.api||"http://localhost:8080";const route="/{cfg['resource']}";const cells={jdump(cells)};const form=document.querySelector("#form"),rows=document.querySelector("#rows"),state=document.querySelector("#state");\n+function show(x){{state.textContent=x}} function td(text){{const x=document.createElement("td");x.textContent=text??"";return x}}\n+async function call(path,opt={{}}){{const r=await fetch(base+path,{{headers:{{"content-type":"application/json"}},...opt}});const x=await r.json();if(!r.ok)throw Error(x.error||("HTTP "+r.status));return x}}\n+async function load(){{try{{const x=await call(route);rows.replaceChildren();for(const item of x.items){{const tr=document.createElement("tr");for(const k of cells)tr.append(td(item[k]));const a=td("");const b=document.createElement("button");b.type="button";b.textContent="Delete";b.onclick=async()=>{{if(confirm("Delete this record?")){{await call(route+"/"+encodeURIComponent(item[{identifier(cfg)!r}]),{{method:"DELETE"}});load()}}}};a.append(b);tr.append(a);rows.append(tr)}}show(x.items.length?"Loaded":"No records")}}catch(e){{show(e.message)}}}}\n+form.onsubmit=async e=>{{e.preventDefault();const x=Object.fromEntries(new FormData(form));for(const k in x)if(form.elements[k]?.type==="number")x[k]=Number(x[k]);try{{await call(route,{{method:"POST",body:JSON.stringify(x)}});form.reset();load()}}catch(e){{show(e.message)}}}};load();\n'''.replace("\n+","\n")
    css="body{font-family:Arial,sans-serif;background:#f2f4f8;margin:0;color:#182230}main{max-width:1000px;margin:auto;padding:24px}form{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;background:white;padding:18px;border-radius:8px}label{display:grid;gap:5px}input,select,button{font:inherit;padding:9px}button{cursor:pointer}button:focus,input:focus,select:focus{outline:3px solid #75a7ff}.scroll{overflow:auto;margin-top:20px}table{width:100%;border-collapse:collapse;background:white}th,td{padding:10px;border:1px solid #ccd3dc;text-align:left}@media(max-width:600px){main{padding:10px}}"
    return page,css,js

def api_routes(cfg):
    base="/"+cfg["resource"]
    routes=[("GET",base),("POST",base),("GET",base+"/{id}"),("PUT",base+"/{id}"),("DELETE",base+"/{id}")]
    if "booking" in cfg["modules"]: routes.append(("GET","/availability"))
    if "cancellation" in cfg["modules"]: routes.append(("POST",base+"/{id}/cancel"))
    if "inventory" in cfg["modules"]: routes.append(("POST",base+"/{id}/order"))
    return routes

def api_cfn(cfg):
    routes=api_routes(cfg)
    if cfg["api"]=="http":
        routeyaml=""
        for number,(method,path) in enumerate(routes,1):
            routeyaml+=f'''  ApiRoute{number}:\n    Type: AWS::ApiGatewayV2::Route\n    Properties:\n      ApiId: !Ref Api\n      RouteKey: '{method} {path}'\n      Target: !Sub 'integrations/${{ApiIntegration}}'\n'''
        return f'''  Api:\n    Type: AWS::ApiGatewayV2::Api\n    Properties:\n      Name: {cfg['prefix']}-api\n      ProtocolType: HTTP\n      CorsConfiguration:\n        AllowOrigins: ['*']\n        AllowHeaders: ['content-type']\n        AllowMethods: [GET, POST, PUT, DELETE, OPTIONS]\n  ApiIntegration:\n    Type: AWS::ApiGatewayV2::Integration\n    Properties:\n      ApiId: !Ref Api\n      IntegrationType: AWS_PROXY\n      IntegrationUri: !GetAtt Function.Arn\n      PayloadFormatVersion: '2.0'\n{routeyaml}  ApiStage:\n    Type: AWS::ApiGatewayV2::Stage\n    Properties:\n      ApiId: !Ref Api\n      StageName: '$default'\n      AutoDeploy: true\n  ApiPermission:\n    Type: AWS::Lambda::Permission\n    Properties:\n      Action: lambda:InvokeFunction\n      FunctionName: !Ref Function\n      Principal: apigateway.amazonaws.com\n      SourceArn: !Sub 'arn:${{AWS::Partition}}:execute-api:${{AWS::Region}}:${{AWS::AccountId}}:${{Api}}/*'\n'''
    paths={}
    for method,path in routes:
        integration={"httpMethod":"POST","type":"aws_proxy","uri":{"Fn::Sub":"arn:${AWS::Partition}:apigateway:${AWS::Region}:lambda:path/2015-03-31/functions/${Function.Arn}/invocations"}}
        paths.setdefault(path,{})[method.lower()]={"responses":{},"x-amazon-apigateway-integration":integration}
        paths[path]["options"]={"responses":{},"x-amazon-apigateway-integration":integration}
    body={"swagger":"2.0","info":{"title":cfg["prefix"]+"-api","version":"1.0"},"schemes":["https"],"paths":paths}
    return f'''  Api:\n    Type: AWS::ApiGateway::RestApi\n    Properties:\n      Name: {cfg['prefix']}-api\n      EndpointConfiguration: {{Types: [REGIONAL]}}\n      Body: {json.dumps(body,separators=(',',':'))}\n  ApiDeployment:\n    Type: AWS::ApiGateway::Deployment\n    Properties:\n      RestApiId: !Ref Api\n  ApiStage:\n    Type: AWS::ApiGateway::Stage\n    Properties:\n      RestApiId: !Ref Api\n      DeploymentId: !Ref ApiDeployment\n      StageName: prod\n  ApiPermission:\n    Type: AWS::Lambda::Permission\n    Properties:\n      Action: lambda:InvokeFunction\n      FunctionName: !Ref Function\n      Principal: apigateway.amazonaws.com\n      SourceArn: !Sub 'arn:${{AWS::Partition}}:execute-api:${{AWS::Region}}:${{AWS::AccountId}}:${{Api}}/*'\n'''

def cfn(cfg):
    key=identifier(cfg); booking="booking" in cfg["modules"]
    nights='''\n  Nights:\n    Type: AWS::DynamoDB::Table\n    Properties:\n      BillingMode: PAY_PER_REQUEST\n      AttributeDefinitions: [{AttributeName: room, AttributeType: S}, {AttributeName: day, AttributeType: S}]\n      KeySchema: [{AttributeName: room, KeyType: HASH}, {AttributeName: day, KeyType: RANGE}]\n      DeletionProtectionEnabled: true\n''' if booking else ""
    nightenv="\n          NIGHTS_TABLE: !Ref Nights" if booking else ""
    nightiam="\n              - !GetAtt Nights.Arn" if booking else ""
    api=api_cfn(cfg)
    apiurl="!Sub 'https://${Api}.execute-api.${AWS::Region}.${AWS::URLSuffix}'" if cfg["api"]=="http" else "!Sub 'https://${Api}.execute-api.${AWS::Region}.${AWS::URLSuffix}/prod'"
    return f'''AWSTemplateFormatVersion: '2010-09-09'\nDescription: Selective generated infrastructure for {cfg['name']}\nResources:\n  Table:\n    Type: AWS::DynamoDB::Table\n    Properties:\n      BillingMode: PAY_PER_REQUEST\n      AttributeDefinitions: [{{AttributeName: {key}, AttributeType: S}}]\n      KeySchema: [{{AttributeName: {key}, KeyType: HASH}}]\n      DeletionProtectionEnabled: true\n{nights}  Role:\n    Type: AWS::IAM::Role\n    Properties:\n      AssumeRolePolicyDocument: {{Version: '2012-10-17', Statement: [{{Effect: Allow, Principal: {{Service: lambda.amazonaws.com}}, Action: 'sts:AssumeRole'}}]}}\n      Policies:\n      - PolicyName: app\n        PolicyDocument:\n          Version: '2012-10-17'\n          Statement:\n          - {{Effect: Allow, Action: ['logs:CreateLogGroup','logs:CreateLogStream','logs:PutLogEvents'], Resource: '*'}}\n          - Effect: Allow\n            Action: ['dynamodb:GetItem','dynamodb:PutItem','dynamodb:UpdateItem','dynamodb:DeleteItem','dynamodb:Scan','dynamodb:TransactWriteItems']\n            Resource:\n              - !GetAtt Table.Arn{nightiam}\n  Function:\n    Type: AWS::Lambda::Function\n    Properties:\n      Runtime: python3.13\n      Handler: app.lambda_handler\n      Role: !GetAtt Role.Arn\n      Timeout: 15\n      Code: {{S3Bucket: !Ref ArtifactBucket, S3Key: !Ref ArtifactKey}}\n      Environment:\n        Variables:\n          TABLE_NAME: !Ref Table{nightenv}\n{api}Parameters:\n  ArtifactBucket: {{Type: String}}\n  ArtifactKey: {{Type: String}}\nOutputs:\n  FunctionName: {{Value: !Ref Function}}\n  ApiUrl: {{Value: {apiurl}}}\n'''

def write(path,text): path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text,encoding="utf-8",newline="\n")
def generate(config,out=None,overwrite=False):
    cfg=validate(config); dest=Path(out or ROOT/"output"/cfg["name"]).resolve(); safe=(ROOT/"output").resolve()
    if safe not in dest.parents: raise ValueError("output must be inside output directory")
    if dest.exists() and not overwrite: raise FileExistsError(f"{dest} exists; pass --overwrite after reviewing changes")
    stage=Path(tempfile.mkdtemp(prefix="labkit-",dir=str(safe)))
    try:
        write(stage/"project.json",json.dumps(cfg,indent=2)); write(stage/"frontend"/"config.js",'window.APP={api:"http://localhost:8080",version:"'+hashlib.sha256(jdump(cfg).encode()).hexdigest()[:12]+'"};\n')
        page,css,js=frontend(cfg); write(stage/"frontend"/"index.html",page); write(stage/"frontend"/"style.css",css); write(stage/"frontend"/"script.js",js)
        if cfg["backend"]=="lambda":
            write(stage/"backend"/"app.py",lambda_app(cfg)); write(stage/"infrastructure"/"template.yml",cfn(cfg)); write(stage/"backend"/"requirements.txt","boto3\n")
        elif cfg["backend"]=="flask": write(stage/"backend"/"app.py",memory_app(cfg,"flask")); write(stage/"backend"/"requirements.txt","Flask==3.1.*\n"); write(stage/"infrastructure"/"ec2-user-data.sh",ec2_script("python"))
        else:
            write(stage/"backend"/"app.js",express_app(cfg))
            write(stage/"backend"/"package.json",json.dumps({"scripts":{"start":"node app.js"},"dependencies":{"@aws-sdk/client-dynamodb":"3.x","@aws-sdk/lib-dynamodb":"3.x","cors":"2.x","express":"4.21.x"}},indent=2))
            write(stage/"infrastructure"/"template.yml",ec2_cfn(cfg))
        write(stage/"local_demo.py",local_demo(cfg)); write(stage/"README.md",project_readme(cfg)); write(stage/"tests"/"requests.http",f"GET http://localhost:8080/{cfg['resource']}\n\nPOST http://localhost:8080/{cfg['resource']}\nContent-Type: application/json\n\n{{}}\n")
        manifest=[]
        for p in sorted(x for x in stage.rglob("*") if x.is_file()): manifest.append({"path":p.relative_to(stage).as_posix(),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
        write(stage/"MANIFEST.json",json.dumps(manifest,indent=2))
        if dest.exists(): shutil.rmtree(dest)
        os.replace(stage,dest)
    except Exception: shutil.rmtree(stage,ignore_errors=True); raise
    return dest

def ec2_script(kind):
    return f'''#!/bin/bash\nset -eu\n# This honest bootstrap requires internet package repositories. Pre-bake dependencies for offline labs.\ninstall -d /opt/labapp\necho "Upload generated backend to /opt/labapp, install {kind} dependencies, then create an approved systemd service."\nexit 1\n'''
def local_demo(cfg):
    return f'''import json\nfrom http.server import ThreadingHTTPServer,BaseHTTPRequestHandler\nitems={{}}; route="/{cfg['resource']}"; key={identifier(cfg)!r}\nclass App(BaseHTTPRequestHandler):\n def send(self,code,data):\n  raw=json.dumps(data).encode();self.send_response(code);self.send_header("content-type","application/json");self.send_header("access-control-allow-origin","*");self.end_headers();self.wfile.write(raw)\n def do_GET(self): self.send(200,{{"items":list(items.values())}}) if self.path==route else self.send(404,{{"error":"not found"}})\n def do_POST(self):\n  try: data=json.loads(self.rfile.read(int(self.headers.get("content-length",0)))); id=str(data[key]); assert id not in items; items[id]=data;self.send(201,data)\n  except Exception:self.send(400,{{"error":"invalid or duplicate record"}})\n def do_DELETE(self):\n  id=self.path.rsplit("/",1)[-1]; self.send(200,items.pop(id)) if id in items else self.send(404,{{"error":"not found"}})\nThreadingHTTPServer(("127.0.0.1",8080),App).serve_forever()\n'''
def project_readme(cfg):
    routes=", ".join(method+" "+path for method,path in api_routes(cfg)) if cfg["backend"]=="lambda" else "direct EC2 application routes"
    api=f"API Gateway {cfg['api']} API with CORS and these routes: {routes}. CloudFormation output `ApiUrl` is the deployed base URL." if cfg["backend"]=="lambda" else routes
    return f'''# {cfg['title']}\nGenerated standalone project. Enabled modules: {', '.join(cfg['modules'])}. Backend: {cfg['backend']}; database: {cfg['database']}.\n\nLocal demo: `python local_demo.py`, then serve `frontend/` with `python -m http.server 8000 -d frontend`. The demo is memory-only and not AWS.\n\nGenerated API: {api}\n\nCloud deployment is never automatic. Review `infrastructure/`, package `backend/app.py` at the ZIP root, upload to an authorized private artifact bucket, then deploy CloudFormation with explicit ArtifactBucket/ArtifactKey and `CAPABILITY_IAM`. Data table deletion protection is enabled. Update `frontend/config.js` with the real `ApiUrl` only after successful deployment.\n'''

def export_project(project):
    project=Path(project).resolve(); safe=(ROOT/"output").resolve()
    if safe not in project.parents or not (project/"MANIFEST.json").exists(): raise ValueError("not a generated project")
    target=project.parent/(project.name+".zip")
    with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
        for p in sorted(x for x in project.rglob("*") if x.is_file()): z.write(p,p.relative_to(project).as_posix())
    return target
def main():
    p=argparse.ArgumentParser(); p.add_argument("config");p.add_argument("--overwrite",action="store_true");p.add_argument("--dry-run",action="store_true");p.add_argument("--export",action="store_true");a=p.parse_args();cfg=load(a.config)
    if a.dry_run: print("Files: project.json, frontend/*, backend/*, infrastructure/*, local_demo.py, tests/*, MANIFEST.json");return
    dest=generate(cfg,overwrite=a.overwrite);print(dest)
    if a.export: print(export_project(dest))
if __name__=="__main__": main()

