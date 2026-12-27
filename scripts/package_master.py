import argparse,zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
archive_root=Path("AWS-Lab-Kit")
skip={"__pycache__",".venv",".git"}

def package(target):
    target=Path(target).resolve()
    if target == root or root in target.parents: raise ValueError("master archive must be outside the kit so it cannot include itself")
    with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(root.rglob("*")):
            relative=path.relative_to(root)
            if not path.is_file() or any(part in skip for part in relative.parts) or path.suffix in {".pyc",".zip"}: continue
            archive.write(path,(archive_root/relative).as_posix())
    return target

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Package the completed master kit after documentation is present")
    parser.add_argument("target",help="archive path outside AWS-Lab-Kit")
    args=parser.parse_args()
    print(package(args.target))
