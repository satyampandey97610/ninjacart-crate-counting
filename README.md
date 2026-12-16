# Ninjacart Vision — Crate Counting (CCTV)

Computer-vision system to **count crates** moving in/out at **Ninjacart** fulfillment-center (FC) loading docks, using the site's existing CP Plus CCTV.

> **Owner:** Aelyx · **Client:** Ninjacart · **Status:** data-labelling phase

---

## What it does (goal)

At each loading dock, count every crate as it crosses a **count line** at the lit dock mouth:

- **Detect** each crate (bounding box)
- **Classify** by colour → crate type
- **Record direction** — toward truck = **loading (OUT)**, toward warehouse = **unloading (IN)**
- Give reliable **per-dock counts**

Crate colour → type (max per stack is only a sanity check):

| Colour | Type | Max/stack |
|--------|------|-----------|
| Orange | Big | 16 |
| Yellow | Medium | 32 |
| Green | Small | 48 |
| Blue | Big | variable (count per-crate) |

"Empty vs full" is **not** needed.

---

## End-to-end pipeline

```
 1. CCTV recording (NVR export, .mp4)
          │  scripts/extract_frames.py
          ▼
 2. Sampled frames  (day / night / busy / empty)
          │  upload to CVAT  (hosted — see docs/hosting.md)
          ▼
 3. Labelling: human draws a box + colour on each crate   (docs/labelling-guide.md)
          │  export YOLO 1.1
          ▼
 4. Train YOLO crate detector   (scripts/train.py)
          │
          ▼
 5. Count on video: detector + tracker + count-line + direction   (scripts/count.py)
          ▼
 6. Per-dock crate counts (IN / OUT, by colour)  →  accuracy test vs manual count
```

## Repo layout

```
.
├── README.md
├── CLAUDE.md                     ← context + rules for AI/devs
├── deploy/                       ← hand this to the hosting team
│   ├── DEPLOY.md                 ← step-by-step: stand CVAT up on a server
│   └── .env.example              ← host config template
├── docs/
│   ├── hosting.md                ← how to HOST CVAT for a remote labeller
│   ├── labelling-guide.md        ← how the labeller annotates crates
│   ├── project-notes.md          ← decisions, specs, edge cases (sanitised)
│   └── camera-dock-map.md        ← channel → dock map (sanitised)
└── scripts/
    ├── extract_frames.py         ← 1. sample frames from recordings (ffmpeg)
    ├── setup_cvat_project.py     ← auto-create CVAT project + labels
    ├── data.yaml                 ← dataset config (4 colour classes)
    ├── train.py                  ← 4. train YOLO detector
    ├── count.py                  ← 5. count crossings (detect+track+line+direction)
    └── requirements.txt
```

---

## How to run (each step)

```bash
pip install -r scripts/requirements.txt

# 1. frames from recordings  (1 frame / 3s)
python scripts/extract_frames.py --input "Footage/downloads/" --out frames/ --every 3

# 2-3. host CVAT + label        → see docs/hosting.md and docs/labelling-guide.md
#       export as "YOLO 1.1" into datasets/crates/ (see scripts/data.yaml)

# 4. train the detector
python scripts/train.py --model yolov8s.pt --epochs 100 --imgsz 960

# 5. count crates on a clip (set --line to the dock mouth)
python scripts/count.py --weights runs/detect/crate_detector/weights/best.pt \
                        --video clip.mp4 --line 0.0,0.55,1.0,0.55 --save out.mp4
```

## Data needed (how much footage to request)

- Training works on **diverse frames, not hours** — **48 h from one camera is plenty** for that camera.
- For each **new dock camera**, request only a **short clip (~6–12 h, day+night)** — enough for ~300–500 frames — then fine-tune. Don't ask for 48 h per camera.

---

## ⚠️ Confidentiality

This repo is **public** and contains **code + docs only**.

**Never commit:** raw CCTV footage / frames, datasets, model weights, device serial numbers, camera IPs, NVR passwords, P2P keys, or any `*_ACCESS.txt`. All of it stays **local** and is covered by `.gitignore`.
