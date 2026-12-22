"""Програма 2. Рамки YOLOv3, пороги впевненості та розміри входу."""
from pathlib import Path
import argparse
import json
import cv2
import numpy as np
import torch
from imageai.Detection import ObjectDetection
from models import DATA, OUT, weights
from draw import annotate, save_image
from speed import compare

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path, nargs="?", default=DATA/"dog.jpg")
    parser.add_argument("--threshold", type=int, choices=range(101), metavar="0..100")
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    image = cv2.imdecode(np.frombuffer(args.image.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Cannot read {args.image}")
    detector = ObjectDetection()
    detector.useCPU()
    detector.setModelTypeAsYOLOv3()
    detector.setModelPath(weights("yolo"))
    detector.loadModel()
    levels = [30, 70, 95] if args.threshold is None else [args.threshold]
    for p in levels:
        items = detector.detectObjectsFromImage(input_image=image, minimum_percentage_probability=p)
        print(f"Threshold {p}% | objects: {len(items)}")
        for obj in items:
            print(f'  {obj["name"]:10} {obj["percentage_probability"]:6.2f}%   {obj["box_points"]}')
        save_image(OUT/f"photo_{p}.jpg", annotate(image, items))
        (OUT/f"photo_{p}.json").write_text(json.dumps(items, indent=2), encoding="utf-8")
    only_dogs = detector.CustomObjects(dog=True)
    dogs = detector.detectObjectsFromImage(input_image=image, custom_objects=only_dogs,
                                           minimum_percentage_probability=70)
    save_image(OUT/"dog_only.jpg", annotate(image, dogs))
    print("CustomObjects(dog=True):", len(dogs))
    if args.benchmark:
        rows = compare(detector, image)
        print("detection_speed | input | median | labels at 70%")
        for row in rows:
            save_image(OUT/f'speed_{row["mode"]}.jpg', annotate(image, row["objects"]))
            print(f'{row["mode"]:8} {row["side"]} px  {row["median_ms"]:.2f} ms  {row["names"]}')
        (OUT/"speed.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
