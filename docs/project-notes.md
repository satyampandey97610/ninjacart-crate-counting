# Project Notes — Ninjacart Vision (crate counting)

**Owner:** Aelyx · **Client:** Ninjacart
**Purpose:** decisions, specs and edge cases for the crate-counting system.

> Credentials, device serial numbers, IPs and P2P keys are **kept local only** and are deliberately omitted from this public doc.

---

## 1. What this project is
Build a **computer-vision crate-counting** system for Ninjacart FCs, using existing CP Plus CCTV. Count crates moving in/out at the loading docks, classify by colour, identify trucks, and give reliable per-dock numbers.

## 2. Sites and devices (sanitised)
- 2 × NVR (CP-UNR-4K4322-V4, 32-ch each) → up to **64 cameras**.
- Monitored via **KVMS Pro** (laptop) / **GCMOB** (phone); devices added by **SN / P2P**.
- Device SNs / passwords are private (not in this repo).

## 3. Dock layout
- **13 gates**, each gate = **2 docks**. Docks numbered **27–52** (26 docks), fixed for CC loading/unloading.

## 4. Camera plan (decided)
- **One camera per dock** (not per gate) — fixes occlusion; each dock fully visible.
- Height ~4 m, tilt 15–25° down (not top-down), offset to one side, looking along the loading path.
- Target config: **2–4 MP, 25–30 fps, WDR/BLC ON** (some streams seen at 720p — confirm/raise).
- **Count line** at the **lit dock mouth/threshold** — crates counted as they cross, before entering the dark container.

## 5. Crate types and counting rules (decided)
| Crate | Colour | Max per stack |
|-------|--------|---------------|
| Big | Orange | 16 |
| Medium | Yellow | 32 |
| Small | Green | 48 |
| Big | Blue | variable |

- Count **each crate as it crosses the count line**.
- Classify by **colour** (= type). Blue counted per-crate (no fixed max).
- Record **direction**: toward truck = **loading (OUT)**, toward warehouse = **unloading (IN)**. Detect direction at the line.
- Max-per-stack = sanity check. **Empty vs full: not needed.**

## 6. Truck identification (decided)
- Plate OCR unreliable (dark/corner). Use a **marker board** on the truck: number (humans) + **ArUco** (camera) on one board.
- ~40 cm, matte, black on white, mounted truck side ~1.5 m, facing the camera, lit. Reads reliably at docking distance (3–6 m).

## 7. Platform / floor markings (to set)
- Yellow **count line** at each dock mouth (10 cm, full width).
- **Truck stop line** (aligns truck bed to ledge; ledge height 1.06 m).
- **Numbered staging squares** for stacks (~0.5 × 0.35 m, gaps so camera separates them).
- Dock boundary + number (27–52) painted.

## 8. Measurements
Stack height 1.81 m · Clearance 2.67 m · Dock ledge 1.06 m · Working distance 1.79 m · Angle 90°.

## 9. Edge cases to handle
- Dark container interior → count at lit mouth, add light, WDR/BLC.
- Tall stack close to lens → set line at 3–6 m, count on crossing.
- Stacks hide each other → count line, not pile.
- People blocking → mount higher, line above head height.
- Dolly of 12 counts as 12, not 1.
- Direction in/out; reversal/hesitation needs a full crossing.
- Speed/bunching needs 25–30 fps.
- Daytime backlight → WDR on. Camera shake → rigid mount.
- Fix any offline channels ("Failed to open video").
- Compute/bandwidth for 64 cameras.

## 10. Status / gaps
**Blockers (our end):**
1. **Crate detection model** — not built yet (only person detection runs). Need crate + colour + count-line + direction.
2. **Data labelling** — collect footage, annotate crates (box + colour) across day/night/angles, train.
3. **One real count test** vs manual count.
4. **Count line** not marked yet.
5. Confirm camera resolution/fps/WDR (some at 720p).

**With Ninjacart:** marker boards, dock lighting, floor markings, rigid mounts, commitment to hold CC to docks 27–52, agreed accuracy target (SLA).

## 11. Next steps
1. Confirm camera config (res/fps/WDR).
2. Collect footage → **label crates** → train detection model.
3. Define + mark **count line** on one dock → **count test** vs manual.
4. Finish camera-to-dock map.
5. Marker boards, floor markings, dock lights.
6. Agree accuracy target; plan rollout to all docks.
