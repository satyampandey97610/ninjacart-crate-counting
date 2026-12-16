#!/usr/bin/env python3
"""
Train a YOLO crate detector on the labelled frames.

Prereq:
  pip install ultralytics
  Dataset arranged per scripts/data.yaml (images/ + labels/, train/ + val/).

Usage:
  python scripts/train.py                      # defaults: yolov8s, 100 epochs
  python scripts/train.py --model yolov8n.pt --epochs 50 --imgsz 1280
"""
import argparse
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description="Train YOLO crate detector.")
    ap.add_argument("--data", default=str(Path(__file__).with_name("data.yaml")))
    ap.add_argument("--model", default="yolov8s.pt", help="Base weights (yolov8n/s/m.pt or yolo11n/s.pt).")
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--imgsz", type=int, default=960, help="Image size. CCTV crates are small -> 960/1280 helps.")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--name", default="crate_detector")
    args = ap.parse_args()

    from ultralytics import YOLO  # imported here so --help works without the dep

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        name=args.name,
        patience=20,          # early stop if no improvement
    )
    print("\nDone. Best weights: runs/detect/%s/weights/best.pt" % args.name)
    print("Next: python scripts/count.py --weights runs/detect/%s/weights/best.pt --video <clip.mp4>" % args.name)


if __name__ == "__main__":
    main()
