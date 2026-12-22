"""Оформлення рамок за координатами, які повертає ImageAI."""
import cv2
import numpy as np

def annotate(frame, items, number=None):
    canvas = frame.copy()
    colors = {"dog": (174, 232, 91), "bicycle": (56, 185, 255),
              "truck": (254, 189, 122), "person": (115, 235, 103)}
    h, w = canvas.shape[:2]
    for obj in items:
        x1, y1, x2, y2 = obj["box_points"]
        name = obj["name"]
        col = colors.get(name, (61, 193, 255))
        cv2.rectangle(canvas, (x1, y1), (x2, y2), col, 2, cv2.LINE_AA)
        score = obj["percentage_probability"]
        text = f"{name} {score:.2f}%" if number is None else f"{name} {score:.0f}%"
        scale = .55 if number is None else .4
        (tw, th), baseline = cv2.getTextSize(text, 0, scale, 1)
        x = max(0, min(x1-1, w-tw-12))
        y = y1 if y1 > th+12 else y1+th+12
        cv2.rectangle(canvas, (x,y-th-11), (x+tw+10,y), col, -1)
        cv2.putText(canvas, text, (x+5,y-6), 0, scale, (29,29,22), 1, cv2.LINE_AA)
    if number is not None:
        cv2.rectangle(canvas, (12,h-45), (259,h-12), (34,29,21), -1)
        cv2.putText(canvas, f"Frame {number:03}   |   Objects {len(items)}",
                    (23,h-23), 0,.54,(240,247,245),1,cv2.LINE_AA)
    return canvas

def save_image(path, image):
    ok, data = cv2.imencode(path.suffix, image)
    if not ok:
        raise ValueError("Image encoding failed")
    path.write_bytes(data.tobytes())
