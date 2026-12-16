# Labelling Guide — Crate Annotation (CVAT)

This is for the **labeller**. It explains exactly how to draw boxes on crates so we can train the counting model. Read it once before you start.

---

## 1. What you are labelling

In each image, **draw one box around each crate you can see** and give it a **colour label**. That's it.

We are NOT labelling: people, trucks, floor, background, "empty vs full".

## 2. Labels (4 classes)

| Label | Crate colour | Example |
|-------|--------------|---------|
| `crate_orange` | Orange | big crate |
| `crate_yellow` | Yellow | medium crate |
| `crate_green`  | Green  | small crate |
| `crate_blue`   | Blue   | big crate |

Pick the label by the crate's **colour**. If unsure between two colours, pick the closest and move on — consistency matters more than being perfect on one box.

## 3. How to draw a box (rule of thumb)

- Box should **tightly** wrap the crate — edges touching the crate, not loose.
- Label the crate even if it is **partly hidden** (occluded) — box only the visible part, as long as you can tell it's a crate.
- **Stacked crates:** label **each individual crate** in the stack as a separate box (not the whole stack as one).
- Skip a crate only if it is **so blurry/dark/tiny** you cannot tell its colour or that it's a crate.

## 4. What to include / skip

| Situation | Do |
|-----------|-----|
| Crate clearly visible | Box it + colour |
| Crate half behind another | Box the visible part |
| Crate on a dolly/trolley | Box each crate |
| Crate deep inside dark container | Skip if you can't see it |
| Motion-blurred crate | Skip if colour unclear |
| Person / truck / pallet | Ignore (don't box) |

## 5. Consistency rules (important for the model)

- Same crate type → **always the same label**, every image.
- Don't leave a clearly-visible crate unlabelled.
- Don't box empty floor or shadows.
- Take your time on the first ~20 images; they set the standard.

## 6. Workflow in CVAT

1. Open the task link you were invited to.
2. Use the **rectangle** tool (shortcut `N` to start a new box).
3. Draw the box, choose the colour label.
4. Repeat for every crate in the image.
5. Press the **next frame** arrow (or `F`) to move on.
6. **Save** often (`Ctrl+S`).

Keyboard shortcuts that help: `N` new box · `Esc` cancel · `F`/`D` next/prev image · `Ctrl+S` save.

## 7. Done / progress

- You don't have to finish in one sitting — progress is saved on the server.
- When a batch is done, tell the project owner; we export and train.

---

### Quick summary
> **Box every crate. Label it by colour (orange / yellow / green / blue). Each crate in a stack = its own box. Skip only what you genuinely can't make out.**
