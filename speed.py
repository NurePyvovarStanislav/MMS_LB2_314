"""Окремий дослід із розміром входу YOLOv3. Для ImageAI 3.0.3."""
from statistics import median
from time import perf_counter
import torch
from imageai.yolov3.utils import prepare_image, get_predictions
from imageai.yolov3.yolov3 import DetectionLayer

SIZES = {"normal": 416, "fast": 320, "flash": 224}

@torch.no_grad()
def infer(net, img, detection_speed):
    side = SIZES[detection_speed]
    tensor = prepare_image(img, (side, side))
    return get_predictions(net(tensor), num_classes=80, device="cpu")

def compare(detector, image, threshold=70):
    # loadModel() у версії 3.0.3 не приймає detection_speed.
    # Для зміни розміру використовуємо вже завантажену мережу.
    net = detector._ObjectDetection__model
    classes = detector._ObjectDetection__classes
    heads = [m for m in net.modules() if isinstance(m, DetectionLayer)]
    assert len(heads) == 3
    rows = []
    h, w = image.shape[:2]
    try:
        for mode, side in SIZES.items():
            for head in heads:
                head.height = head.width = side
            infer(net, image, mode)  # прогрів
            times = []
            for _ in range(7):
                start = perf_counter()
                pred = infer(net, image, mode)
                times.append(round((perf_counter() - start)*1000, 3))
            # Зворотне перетворення з квадратного входу на вихідне фото.
            scale = min(side/w, side/h)
            left, top = (side - scale*w)/2, (side - scale*h)/2
            items = []
            for box in ([] if pred is None else pred.tolist()):
                if box[-2]*100 < threshold:
                    continue
                xy = [int(max(0, min(bound, (val-pad)/scale)))
                      for val, pad, bound in zip(box[1:5], [left,top]*2, [w,h]*2)]
                items.append(dict(name=classes[int(box[-1])],
                                  percentage_probability=round(box[-2]*100, 2), box_points=xy))
            found = [obj["name"] for obj in items]
            rows.append(dict(mode=mode, side=side, median_ms=median(times),
                             samples_ms=times, names=found, threshold=threshold, objects=items))
    finally:
        for head in heads:
            head.height = head.width = 416
    return rows
