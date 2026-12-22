"""Програма 3. Покадрова детекція, журнал та експорт відео H.264."""
import argparse
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import cv2
import imageio_ffmpeg as ff
import torch
from imageai.Detection import VideoObjectDetection
from models import DATA, OUT, weights
from draw import annotate, save_image

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path, nargs="?", default=DATA/"street.mp4")
    parser.add_argument("--threshold", type=int, default=70, choices=range(101), metavar="0..100")
    args = parser.parse_args()
    src = str(args.video.resolve())
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise ValueError("Cannot read input video")
    fps = cap.get(cv2.CAP_PROP_FPS)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w, h = (int(cap.get(k)) for k in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    if not fps or w % 2 or h % 2:
        raise ValueError("Use a video with known FPS and even dimensions.")
    torch.set_num_threads(4)
    detector = VideoObjectDetection()
    detector.useCPU()
    detector.setModelTypeAsYOLOv3()
    detector.setModelPath(weights("yolo"))
    detector.loadModel()
    frames, seconds, log = [], [], []

    def per_frame_function(number, objects, counts):
        frames.append(dict(frame=number, time_s=round((number-1)/fps, 4),
                           total=len(objects), counts=counts, objects=objects))
        details = " ".join(f"{key}={value}" for key, value in sorted(counts.items()))
        line = f"Frame {number:03d} | total={len(objects)} | {details}"
        print(line, flush=True)
        log.append(line)

    def per_second_function(second, objects, counts, averages):
        # Рахуємо середнє без округлення до цілого всередині ImageAI.
        seconds.append(dict(second=second, mean_total=sum(map(len, objects))/len(objects)))

    with TemporaryDirectory() as tmp:
        # ImageAI дає координати у callback. Для H.264 малюємо читабельні підписи самі.
        detector.detectObjectsFromVideo(
            input_file_path=src, output_file_path=str(Path(tmp)/"native"),
            frames_per_second=round(fps), frame_detection_interval=1,
            minimum_percentage_probability=args.threshold,
            per_frame_function=per_frame_function,
            per_second_function=per_second_function if fps.is_integer() else None,
            save_detected_video=False)
    if not frames or (n>0 and len(frames)!=n):
        raise RuntimeError(f"Read {len(frames)} of {n} frames")
    if not any(f["total"] for f in frames):
        print("No detections. Check the input and threshold.")
    cap = cv2.VideoCapture(src)
    output = OUT/"detected.mp4"
    writer = ff.write_frames(str(output), (w,h), fps=fps, codec="libx264", quality=8,
                             macro_block_size=1, pix_fmt_in="bgr24", pix_fmt_out="yuv420p",
                             output_params=["-movflags", "+faststart"])
    writer.send(None)
    try:
        for row in frames:
            ok, image = cap.read()
            if not ok:
                raise RuntimeError("Input ended unexpectedly")
            result = annotate(image, row["objects"], row["frame"])
            writer.send(result.tobytes())
            if row["frame"] in (1, len(frames)//2, len(frames)):
                save_image(OUT/f'frame_{row["frame"]:03d}.jpg', result)
    finally:
        writer.close()
        cap.release()
    check = cv2.VideoCapture(str(output))
    count = int(check.get(cv2.CAP_PROP_FRAME_COUNT))
    check.release()
    if count!=len(frames):
        raise RuntimeError("Output frame count mismatch")
    (OUT/"frames.json").write_text(json.dumps(frames, indent=2), encoding="utf-8")
    (OUT/"console.txt").write_text("\n".join(log)+"\n", encoding="utf-8")
    with (OUT/"seconds.csv").open("w", newline="", encoding="utf-8") as f:
        csvout = csv.DictWriter(f, fieldnames=["second", "mean_total"])
        csvout.writeheader()
        csvout.writerows(seconds)
    print(f"Done: {output.name} | {count} frames | {fps:g} fps | {count/fps:.2f} s")

if __name__ == "__main__":
    main()
