"""Встановлює все в локальне .venv. Запуск на Windows: py -3.14 setup_lab.py"""
from pathlib import Path
import os
import subprocess
import sys
import venv

root = Path(__file__).resolve().parent
os.chdir(root)
if sys.version_info[:2] not in [(3,11), (3,12), (3,13), (3,14)]:
    raise SystemExit("Use Python 3.14 (64-bit): py -3.14 setup_lab.py")
py = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not py.exists():
    venv.create(root / ".venv", with_pip=True)

def run(*args):
    subprocess.run([str(py), *args], check=True)

run("-m","pip","install","--upgrade","pip")
run("-m","pip","install","torch==2.10.0","torchvision==0.25.0",
    "--index-url","https://download.pytorch.org/whl/cpu")
run("-m","pip","install","-r","requirements.txt")
run("-c","import torch, cv2, tkinter, imageio_ffmpeg, imageai.Detection; print('PyTorch',torch.__version__, 'OpenCV', cv2.__version__)")
run("models.py")
(root / ".venv" / ".ready").touch()
print("Ready. Run classify.py, detect.py --benchmark or video.py with the .venv interpreter.")
