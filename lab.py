import argparse,shutil,subprocess,sys
from pathlib import Path
from builder.generate import ROOT,export_project,generate
from builder.validate import load
from builder import deploy

def main():
    p=argparse.ArgumentParser(description="AWS Lab Kit safe local CLI");sub=p.add_subparsers(dest="command",required=True)
    for name in ("setup","generate","update","test","plan","deploy","status","logs","export","cleanup","ui"):
        cmd=sub.add_parser(name);cmd.add_argument("target",nargs="?");cmd.add_argument("--overwrite",action="store_true");cmd.add_argument("--apply",action="store_true")
    a=p.parse_args()
    if a.command=="ui": from builder.app import main as ui;return ui()
    if a.command=="setup":
        print("Python:",sys.version.split()[0]);print("AWS CLI:",shutil.which("aws") or "not installed (only needed for authorized cloud checks)");print("Builder UI: python lab.py ui");return
    if a.command=="generate": print(generate(load(a.target or ROOT/"config"/"app.json"),overwrite=a.overwrite));return
    if a.command=="update":
        if not a.overwrite: raise SystemExit("update requires --overwrite after reviewing local manual edits")
        print(generate(load(a.target or ROOT/"config"/"app.json"),overwrite=True));return
    if a.command=="test": raise SystemExit(subprocess.call([sys.executable,"-m","unittest","discover","-s","tests","-v"],cwd=ROOT))
    if a.command=="export": print(export_project(ROOT/"output"/(a.target or "serverless-crud")));return
    getattr(deploy,a.command)(a.target or "serverless-crud",a.apply) if a.command in ("deploy","cleanup") else getattr(deploy,a.command)(a.target or "serverless-crud")
if __name__=="__main__": main()
