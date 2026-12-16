# CLAUDE.md

Context for Claude Code (and any AI agent) working in this repo.

## Project

Computer-vision **crate counting** for **Ninjacart** FC loading docks, from existing CP Plus CCTV.
Owner: **Aelyx** (consultancy). Current phase: **data labelling** → train a crate-detection model.

## The counting task (what the model must do)

Per dock, count each crate as it **crosses a count line** at the lit dock mouth:
- bounding box per crate
- colour class → type: **orange** (big), **yellow** (medium), **green** (small), **blue** (big, variable)
- direction at the line: **OUT** = loading (toward truck), **IN** = unloading (toward warehouse)
- unit rule: a dolly of 12 crates counts as 12, not 1
- "empty vs full" is NOT tracked

## Pipeline

`recording.mp4` → `scripts/extract_frames.py` → frames → **CVAT** (human labels boxes+colour) → export **YOLO** → train **YOLOv8/YOLO11** → detector + count-line/direction logic.

## Hard rules for anyone (human or AI) working here

1. **This repo is PUBLIC.** Never commit footage, frames, datasets, model weights, or any credential (NVR SNs, passwords, IPs, P2P keys, `*_ACCESS.txt`). `.gitignore` enforces this — do not override it.
2. Raw footage is **confidential Ninjacart CCTV**. Keep it local only.
3. Frame-sampling: do **not** label every frame. Sample ~1 frame / 2–5 s, then pick a diverse subset (day/night, busy/empty, truck present/absent).
4. Labelling tool is **CVAT**. Labeller handoff is documented in `docs/labelling-guide.md`.

## Conventions

- Python scripts live in `scripts/`, run with the repo root as CWD.
- Keep docs in `docs/` and sanitised (no credentials/device IDs).
- ffmpeg is required for frame extraction (system `ffmpeg`, or the `imageio-ffmpeg` bundled binary).

## Status / next steps

1. Get one recording local → extract frames (first batch).
2. Stand up CVAT project, define label schema (crate_orange/yellow/green/blue).
3. Hand labelling to a labeller (invite in CVAT).
4. Export YOLO → train → one count test vs a manual count.
