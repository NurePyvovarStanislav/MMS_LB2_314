"""Програма 1. П’ять гіпотез ResNet-50 для однієї фотографії."""
import argparse
import json
from pathlib import Path
import warnings
import torch
from models import DATA, OUT, weights

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path, nargs="?", default=DATA/"dog.jpg")
    args = parser.parse_args()
    torch.set_num_threads(4)
    # ImageAI створює також інші мережі під час імпорту.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", module="torchvision.models")
        from imageai.Classification import ImageClassification
    model = ImageClassification()
    model.useCPU()
    model.setModelTypeAsResNet50()
    model.setModelPath(weights("resnet"))
    model.loadModel()
    names, scores = model.classifyImage(str(args.image), result_count=5)
    rows = []
    print("ResNet-50 | ImageNet |", args.image.name)
    for rank, (name, score) in enumerate(zip(names, scores), 1):
        print(f"{rank}. {name:<24} {score:7.4f}%")
        rows.append(dict(name=name, score=score))
    (OUT/"top5.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
