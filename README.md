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

Crate colour → type (and max per stack, used only as a sanity check):

| Colour | Type | Max/stack |
|--------|------|-----------|
| Orange | Big | 16 |
| Yellow | Medium | 32 |
| Green | Small | 48 |
| Blue | Big | variable (count per-crate) |

"Empty vs full" is **not** needed.

---

## Pipeline

```
CCTV recording (NVR export, .mp4)
        │
        ▼
 scripts/extract_frames.py   →  sampled frames (day / night / busy / empty)
        │
        ▼
 CVAT project                →  human labeller draws a box + colour on each crate
        │
        ▼
 export (YOLO format)        →  train YOLO crate detector
        │
        ▼
 detector + count-line + direction logic  →  per-dock crate counts
```

## Repo layout

```
.
├── README.md                 ← this file
├── CLAUDE.md                 ← context for Claude Code working in this repo
├── docs/
│   ├── labelling-guide.md    ← how the labeller annotates crates (READ FIRST if labelling)
│   ├── project-notes.md      ← decisions, specs, edge cases (sanitised)
│   └── camera-dock-map.md    ← channel → dock map (sanitised)
└── scripts/
    ├── extract_frames.py     ← sample frames from recordings with ffmpeg
    └── requirements.txt
```

## Quick start (frame extraction)

```bash
# one recording, 1 frame every 3 seconds
python scripts/extract_frames.py --input "path/to/recording.mp4" --out frames/ --every 3

# a whole folder of recordings
python scripts/extract_frames.py --input "path/to/downloads/" --out frames/ --every 3
```

Frames land in `frames/` (git-ignored). Upload them to CVAT for labelling.

---

## ⚠️ Confidentiality

This repo is **public** and contains **code + docs only**.

**Never commit:**
- Raw CCTV footage / frames (confidential client data)
- Device serial numbers, camera IPs, NVR passwords, P2P keys
- Any `*_ACCESS.txt` / credential files

All of the above stay **local** and are covered by `.gitignore`.
