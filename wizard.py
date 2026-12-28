import json,re
from pathlib import Path
from builder.validate import validate

ROOT=Path(__file__).resolve().parent
TYPES={"text","number","date","time","datetime","email","select","checkbox"}

def ask(label,default=""):
    hint=f" [{default}]" if default else ""
    value=input(f"{label}{hint}: ").strip()
    return value or default

def yes(label,default=True):
    while True:
        choice=ask(label,"y" if default else "n").lower()
        if choice in {"y","yes"}: return True
        if choice in {"n","no"}: return False
        print("Enter only y or n.")

def field(number):
    while True:
        key=ask(f"Field {number} key (lowercase, no spaces)")
        if re.fullmatch(r"[a-z][a-z0-9]{0,29}",key): break
        print("Use lowercase letters and numbers, starting with a letter.")
    label=ask("Label shown on form",key.title())
    while True:
        kind=ask("Type: text, number, date, time, datetime, email, select, checkbox","text")
        if kind in TYPES: break
        print("Unsupported type.")
    item={"key":key,"label":label,"type":kind,"required":yes("Required?",True),"visible":True}
    if kind=="select":
        item["options"]=[x.strip() for x in ask("Choices separated by commas").split(",") if x.strip()]
    return item

def main():
    print("AWS Lab Kit configuration wizard")
    while True:
        mode=ask("Architecture: lambda or ec2","lambda").lower()
        if mode in {"lambda","ec2"}: break
    if mode=="ec2":
        config=json.loads((ROOT/"presets"/"todo-express.json").read_text(encoding="utf-8"))
        target=ROOT/"config"/"ec2-exam.json"
    else:
        config=json.loads((ROOT/"presets"/"serverless-crud.json").read_text(encoding="utf-8"))
        config["name"]="exam-app";config["prefix"]="examapp"
        target=ROOT/"config"/"lambda-exam.json"
    config["title"]=ask("Application title",config["title"])
    config["resource"]=ask("Resource route (plural, lowercase)",config["resource"])
    idkey=ask("Identifier key","id")
    idlabel=ask("Identifier label","ID")
    fields=[{"key":idkey,"label":idlabel,"type":"text","required":True,"identifier":True,"visible":True}]
    number=2
    while yes("Add another field?",number<=3):
        fields.append(field(number));number+=1
    config["fields"]=fields
    try: config=validate(config)
    except ValueError as error:
        raise SystemExit(f"Configuration error: {error}")
    target.write_text(json.dumps(config,indent=2)+"\n",encoding="utf-8")
    print(f"\nSaved: {target.relative_to(ROOT)}")
    if mode=="ec2": print("Deploy: ./ec2.sh config/ec2-exam.json")
    else: print("Deploy: ./exam.sh config/lambda-exam.json --deploy")

if __name__=="__main__": main()
