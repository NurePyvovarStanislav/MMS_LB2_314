"""Меню для Windows та Linux. Програми також можна запускати окремо."""
from pathlib import Path
import os
import sys
import subprocess

root = Path(__file__).resolve().parent
os.chdir(root)
py = root/".venv"/("Scripts/python.exe" if os.name == "nt" else "bin/python")
tasks = {"1": ["classify.py"], "2": ["detect.py", "--benchmark"], "3": ["video.py"]}
if not py.exists() or not (root/".venv"/".ready").exists():
    subprocess.run([sys.executable, "setup_lab.py"], check=True)
while True:
    print("\n1  ResNet-50    2  Photo + speed    3  Video    4  All    0  Exit")
    choice = input("> ").strip()
    if choice == "0":
        break
    if choice not in (*tasks, "4"):
        continue
    for key in (tasks if choice == "4" else [choice]):
        print("Running", *tasks[key], flush=True)
        if subprocess.call([str(py), *tasks[key]]) != 0:
            print("Error. Check the messages above.")
            break
    print("Output directory:", root / "results")
