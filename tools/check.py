"""Run development tests only. Never emits product acceptance."""
import os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,"-IB","tools/task_map.py"],cwd=root,check=True)
feature="specs/001-local-print/"
for args in ([feature+"verify.py","lint"],[feature+"test_verify.py","-v"],
             ["-m","unittest","discover","-s","tests","-v"]):
    subprocess.run([sys.executable,"-B",*args],cwd=root,check=True,
                   env=dict(os.environ,PYTHONPATH=str(root/"src")))
print("ForgeMind development checks passed. Product acceptance pending.")
