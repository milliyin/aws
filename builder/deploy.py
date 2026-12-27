import argparse,json,shutil,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def project(name):
    p=(ROOT/"output"/name).resolve()
    if (ROOT/"output").resolve() not in p.parents or not (p/"project.json").exists(): raise ValueError("generated project not found")
    return p
def run(cmd): return subprocess.run(cmd,text=True,capture_output=True,timeout=60)
def identity():
    if not shutil.which("aws"): return None,"AWS CLI is not installed"
    r=run(["aws","sts","get-caller-identity","--output","json"])
    return (json.loads(r.stdout),None) if r.returncode==0 else (None,"AWS identity unavailable: "+r.stderr.strip())
def plan(name):
    p=project(name); cfg=json.loads((p/"project.json").read_text())
    resources=["generated source","local demo"]
    if cfg["backend"]=="lambda": resources += ["DynamoDB on-demand table with deletion protection","Lambda and scoped IAM role"]
    else: resources += ["EC2/VPC design requires manual completion","internet dependency installation"]
    if "booking" in cfg["modules"]: resources.append("room-night DynamoDB table with deletion protection")
    print("PLAN ONLY - NO AWS MUTATIONS\n- " + "\n- ".join(resources));print("Costs: Lambda/API/DynamoDB/S3 usage; EC2 runs hourly. Public API/hosting not created by core template.")
def deploy(name,apply=False):
    p=project(name); who,err=identity()
    if not apply: raise ValueError("deployment requires --apply after reviewing plan and confirming account, region and charges")
    if err: raise RuntimeError(err)
    raise RuntimeError(f"AWS mutation deliberately disabled in core. Authorized identity is {who.get('Arn')}; package/upload artifact and run reviewed CloudFormation manually.")
def status(name):
    p=project(name); state=p/"deployment.json"
    if not state.exists(): print("NOT DEPLOYED: no verified deployment record; generated files exist locally")
    else: print(state.read_text())
def logs(name):
    status(name);print("No verified stack/function name. After authorized deployment use: aws logs tail /aws/lambda/<function> --follow --region <region>")
def cleanup(name,apply=False):
    project(name)
    print("CLEANUP PREVIEW: no tracked cloud resources. Generated local source and ZIP are preserved.")
    if apply: raise RuntimeError("refusing cleanup without a verified deployment record and exact stack identity")
def main():
    p=argparse.ArgumentParser();p.add_argument("command",choices=["plan","deploy","status","logs","cleanup"]);p.add_argument("name");p.add_argument("--apply",action="store_true");a=p.parse_args()
    try: {"plan":plan,"deploy":lambda n:deploy(n,a.apply),"status":status,"logs":logs,"cleanup":lambda n:cleanup(n,a.apply)}[a.command](a.name)
    except Exception as e: print("ERROR:",e,file=sys.stderr);sys.exit(2)
if __name__=="__main__": main()
