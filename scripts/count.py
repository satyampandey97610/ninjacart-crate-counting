#!/usr/bin/env python3
"""
Count crates crossing a count line in a video, with direction (IN/OUT) and colour.

How it works:
  detector (trained YOLO)  ->  tracker (ByteTrack, built into ultralytics)
  ->  each crate gets a track id; when its centre crosses the count line we +1,
      with direction from which way it crossed, and colour from its class.

Usage:
  python scripts/count.py --weights runs/detect/crate_detector/weights/best.pt \
                          --video clip.mp4 --line 0.0,0.5,1.0,0.5
  # --line is x1,y1,x2,y2 as FRACTIONS of width/height (0..1). Default = horizontal mid-line.
  # Add --show to watch it, --save out.mp4 to write an annotated video.

Tune the line to sit at the lit dock mouth (see docs/project-notes.md).
"""
import argparse
from collections import defaultdict


def side_of_line(px, py, x1, y1, x2, y2):
    """Sign of which side of the line (x1,y1)-(x2,y2) the point (px,py) is on."""
    return (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)


def main():
    ap = argparse.ArgumentParser(description="Count crates crossing a line, with direction + colour.")
    ap.add_argument("--weights", required=True, help="Trained YOLO weights (best.pt).")
    ap.add_argument("--video", required=True, help="Video file to count on.")
    ap.add_argument("--line", default="0.0,0.5,1.0,0.5",
                    help="Count line x1,y1,x2,y2 as fractions of frame size (0..1).")
    ap.add_argument("--conf", type=float, default=0.3, help="Detection confidence threshold.")
    ap.add_argument("--tracker", default="bytetrack.yaml")
    ap.add_argument("--show", action="store_true", help="Display the annotated video.")
    ap.add_argument("--save", default=None, help="Path to save an annotated video (optional).")
    args = ap.parse_args()

    import cv2
    from ultralytics import YOLO

    fx1, fy1, fx2, fy2 = (float(v) for v in args.line.split(","))
    model = YOLO(args.weights)
    names = model.names  # {0:'crate_orange', ...}

    last_side = {}                              # track_id -> previous side sign
    counted = set()                             # track_ids already counted
    tally = {"IN": defaultdict(int), "OUT": defaultdict(int)}

    writer = None
    line_px = None

    # stream=True yields frames one at a time (memory-safe for long videos)
    for res in model.track(source=args.video, conf=args.conf, tracker=args.tracker,
                           persist=True, stream=True, verbose=False):
        frame = res.orig_img
        h, w = frame.shape[:2]
        if line_px is None:
            line_px = (int(fx1 * w), int(fy1 * h), int(fx2 * w), int(fy2 * h))
        X1, Y1, X2, Y2 = line_px

        if res.boxes is not None and res.boxes.id is not None:
            ids = res.boxes.id.int().tolist()
            clss = res.boxes.cls.int().tolist()
            xyxy = res.boxes.xyxy.tolist()
            for tid, cls, (bx1, by1, bx2, by2) in zip(ids, clss, xyxy):
                cx, cy = (bx1 + bx2) / 2, (by1 + by2) / 2
                side = side_of_line(cx, cy, X1, Y1, X2, Y2)
                prev = last_side.get(tid)
                if prev is not None and tid not in counted and prev * side < 0:
                    # crossed the line
                    direction = "OUT" if side > 0 else "IN"   # tune sign to your camera
                    tally[direction][names[cls]] += 1
                    counted.add(tid)
                last_side[tid] = side

        if args.show or args.save:
            annotated = res.plot()
            cv2.line(annotated, (X1, Y1), (X2, Y2), (0, 0, 255), 2)
            total = sum(sum(d.values()) for d in tally.values())
            cv2.putText(annotated, f"IN {sum(tally['IN'].values())}  OUT {sum(tally['OUT'].values())}  total {total}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            if args.save:
                if writer is None:
                    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                    writer = cv2.VideoWriter(args.save, fourcc, 25, (w, h))
                writer.write(annotated)
            if args.show:
                cv2.imshow("crate counting", annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    if writer:
        writer.release()
    cv2.destroyAllWindows()

    # ---- report ----
    print("\n=== Crate count ===")
    for direction in ("IN", "OUT"):
        d = tally[direction]
        print(f"{direction}: total {sum(d.values())}  " + ", ".join(f"{k}={v}" for k, v in d.items()) or f"{direction}: 0")
    grand = sum(sum(d.values()) for d in tally.values())
    print(f"TOTAL crates crossed: {grand}")


if __name__ == "__main__":
    main()
