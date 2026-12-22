"""Перше завантаження з офіційних джерел. Повторний запуск працює локально."""
from pathlib import Path
import hashlib
import shutil
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
FILES = {
    "resnet": ("https://download.pytorch.org/models/resnet50-11ad3fa6.pth",
               "11ad3fa62ca79e40addfd354a8ec4b7c75143b3038b8d2a807fbc68deab379ca"),
    "yolo": ("https://github.com/OlafenwaMoses/ImageAI/releases/download/3.0.0-pretrained/yolov3.pt",
             "70d6976203cd0ad868fa9ad88896f2c59a855c3bb649d74e3310ac499acf0150"),
}

def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def weights(key):
    url, expected = FILES[key]
    path = ROOT / "models" / url.rsplit("/", 1)[-1]
    path.parent.mkdir(exist_ok=True)
    if path.exists() and checksum(path) == expected:
        return str(path)
    print("Downloading", path.name, flush=True)
    tmp = path.with_suffix(".part")
    try:
        with urlopen(url, timeout=120) as response, tmp.open("wb") as f:
            shutil.copyfileobj(response, f)
        if checksum(tmp) != expected:
            raise OSError("Incomplete download. Check the network and retry.")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return str(path)

if __name__ == "__main__":
    for key in FILES:
        print("OK", weights(key))
