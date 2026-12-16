# Hosting CVAT (so a remote labeller can work)

The labeller is not on this laptop, so CVAT must be reachable over the internet. Two options — pick one.

---

## Option A — CVAT Cloud (recommended, fastest, zero hosting)

Use **https://app.cvat.ai** — the official hosted CVAT. Nothing to install or maintain.

1. Go to **https://app.cvat.ai** → **Create account** (free tier is enough to start).
2. (Optional) Create an **Organization** (e.g. `aelyx`) so the project is shared cleanly.
3. **Create a project** → name `ninjacart-crate-counting` → add the labels (see schema below).
4. **Create a task** inside the project → upload the extracted frames (ZIP of JPEGs).
5. **Invite the labeller:** Organization/Project → **Members** → invite by email → role **Worker**.
6. Send them `docs/labelling-guide.md`. Done — they label in their browser.

**Why recommended:** no server, no uptime worry, remote labeller just logs in. Best for handoff.

---

## Option B — Self-host CVAT on a cloud VM (full control)

Host CVAT yourself on a small Linux VM (AWS/GCP/Azure/DigitalOcean, ~2 vCPU / 4–8 GB RAM).

```bash
# on the VM (Ubuntu)
sudo apt-get update && sudo apt-get install -y docker.io docker-compose-plugin git
git clone https://github.com/cvat-ai/cvat
cd cvat

# tell CVAT its public address (domain or VM public IP)
export CVAT_HOST=your-domain-or-ip
docker compose up -d                 # starts CVAT

# create the admin user
docker exec -it cvat_server bash -ic 'python3 ~/manage.py createsuperuser'
```

Open `http://your-domain-or-ip:8080`. Then create project/task and invite the labeller, same as Option A steps 3–6.

**Production notes (do before sharing widely):**
- Put it behind **HTTPS** (CVAT ships a Traefik profile: `docker compose -f docker-compose.yml -f docker-compose.https.yml up -d` with a real domain + `ACME_EMAIL`).
- Open only ports **80/443** in the VM firewall/security group.
- Keep the DB volume backed up.

> Running CVAT on **this laptop** (`localhost:8080`) does **not** work for a remote labeller — localhost is not reachable from outside. Use a VM (Option B) or Cloud (Option A).

---

## Label schema (both options)

Object-detection, **rectangle** labels:

| Label | Colour |
|-------|--------|
| `crate_orange` | Orange |
| `crate_yellow` | Yellow |
| `crate_green`  | Green |
| `crate_blue`   | Blue |

In CVAT "Constructor", add each as a **Rectangle** label. The labeller draws one box per crate and picks the colour. Full instructions: [`labelling-guide.md`](labelling-guide.md).

---

## After labelling → export

Project/Task → **Export** → format **YOLO 1.1** (or COCO) → download.
Drop images + labels into the layout in [`scripts/data.yaml`](../scripts/data.yaml), then train (see repo README).
