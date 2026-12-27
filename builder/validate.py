import json,re
from pathlib import Path

REGIONS={"us-east-1","us-east-2","us-west-1","us-west-2","ap-south-1","ap-southeast-1","ap-southeast-2","ap-northeast-1","eu-west-1","eu-west-2","eu-central-1","ca-central-1"}
BACKENDS={"lambda","flask","express"}
DATABASES={"dynamodb","memory"}
APIS={"rest","http"}
HOSTS={"s3","none"}
FIELD_TYPES={"text","number","date","time","datetime","email","select","checkbox"}
MODULES={
 "crud":{"deps":set(),"backends":BACKENDS,"databases":DATABASES},
 "booking":{"deps":{"crud"},"backends":{"lambda"},"databases":{"dynamodb"}},
 "cancellation":{"deps":{"booking"},"backends":{"lambda"},"databases":{"dynamodb"}},
 "inventory":{"deps":{"crud"},"backends":{"lambda"},"databases":{"dynamodb"}},
}
UNSUPPORTED={"search":"search behavior is not implemented","billing":"server-calculated billing and refunds are not implemented","analytics":"analytics behavior is not implemented","export":"CSV export behavior is not implemented","files":"requires completed authenticated private-object implementation","auth":"Cognito provisioning/token validation is not implemented","notifications":"SNS event integration is not implemented","queue":"SQS idempotent consumer is not implemented","prediction":"trusted model packaging is not implemented","rds":"RDS networking and migrations are not implemented"}

class ConfigError(ValueError): pass

def load(path):
    with open(path,encoding="utf-8") as f: return validate(json.load(f))

def closure(selected):
    result=set(selected)
    changed=True
    while changed:
        changed=False
        for name in list(result):
            for dep in MODULES[name]["deps"]:
                if dep not in result: result.add(dep); changed=True
    return sorted(result)

def validate(data):
    if not isinstance(data,dict): raise ConfigError("config must be an object")
    cfg=dict(data)
    name=cfg.get("name","")
    if not isinstance(name,str) or not re.fullmatch(r"[a-z][a-z0-9-]{2,30}",name): raise ConfigError("name must be 3-31 lowercase letters, numbers or hyphens")
    cfg["prefix"]=cfg.get("prefix",name.replace("-","")[:12])
    if not re.fullmatch(r"[a-z][a-z0-9]{2,11}",cfg["prefix"]): raise ConfigError("prefix must be 3-12 lowercase letters or numbers")
    cfg["title"]=cfg.get("title",name.title())
    if not isinstance(cfg["title"],str) or not 1<=len(cfg["title"])<=80: raise ConfigError("title must be 1-80 characters")
    for key,allowed,default in (("region",REGIONS,"us-east-1"),("backend",BACKENDS,"lambda"),("database",DATABASES,"dynamodb"),("api",APIS,"http"),("host",HOSTS,"s3")):
        cfg[key]=cfg.get(key,default)
        if cfg[key] not in allowed: raise ConfigError(f"unsupported {key}: {cfg[key]}")
    if cfg["backend"]!="lambda" and cfg["api"]!="rest": raise ConfigError("EC2 backends use direct REST-style HTTP; set api to rest")
    if cfg["backend"]=="lambda" and cfg["database"]=="memory": raise ConfigError("Lambda memory is not persistent; choose DynamoDB")
    if cfg["backend"]=="express" and cfg["database"]!="dynamodb": raise ConfigError("Express uses persistent DynamoDB; choose database dynamodb")
    if cfg["backend"]=="express" and cfg["host"]!="s3": raise ConfigError("Express EC2 workflow requires the generated S3 website; set host to s3")
    selected=cfg.get("modules",["crud"])
    if not isinstance(selected,list) or not selected: raise ConfigError("modules must be a non-empty list")
    unknown=set(selected)-set(MODULES)
    if unknown:
        reason=UNSUPPORTED.get(next(iter(unknown)),"unknown module")
        raise ConfigError(f"unsupported module {sorted(unknown)[0]}: {reason}")
    cfg["modules"]=closure(selected)
    for name in cfg["modules"]:
        spec=MODULES[name]
        if cfg["backend"] not in spec["backends"] or cfg["database"] not in spec["databases"]: raise ConfigError(f"{name} does not support {cfg['backend']} + {cfg['database']}")
    fields=cfg.get("fields",[])
    if not isinstance(fields,list) or not fields: raise ConfigError("at least one field is required")
    keys=set(); ids=0
    for f in fields:
        if not isinstance(f,dict) or not re.fullmatch(r"[a-z][a-z0-9]{0,29}",str(f.get("key",""))): raise ConfigError("field keys must be lowercase alphanumeric identifiers")
        if f["key"] in keys: raise ConfigError(f"duplicate field: {f['key']}")
        keys.add(f["key"]); ids+=bool(f.get("identifier"))
        if f.get("type","text") not in FIELD_TYPES: raise ConfigError(f"unsupported field type: {f.get('type')}")
        if f.get("type")=="select" and (not isinstance(f.get("options"),list) or not f["options"]): raise ConfigError(f"select field {f['key']} needs options")
    if ids!=1: raise ConfigError("exactly one field must have identifier=true")
    cfg["fields"]=fields; cfg["resource"]=cfg.get("resource","items")
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}",cfg["resource"]): raise ConfigError("invalid resource route")
    cfg["rules"]=cfg.get("rules",{})
    if not isinstance(cfg["rules"],dict) or any(not isinstance(v,(int,float,str,bool,list)) for v in cfg["rules"].values()): raise ConfigError("rules must contain simple values")
    return cfg

def schema():
    return {"type":"object","required":["name","fields","modules"],"additionalProperties":False,"note":"Server enforcement is implemented in builder.validate; this portable schema is descriptive."}
