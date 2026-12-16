# Deploy / Host CVAT (for the hosting team)

This is a step-by-step for the team that will **host CVAT** so a remote labeller can annotate crates. You need one Linux server/VM with Docker.

CVAT is a large app maintained upstream; we host the **official CVAT** and layer our project setup on top. Nothing proprietary is required.

---

## 0. Server requirements
- Ubuntu 22.04+ VM, **2–4 vCPU, 4–8 GB RAM, 40+ GB disk**
- A **public IP** (and ideally a **domain name** for HTTPS)
- Inbound ports open: **80** and **443** (and 8080 if using the default HTTP setup)

## 1. Install Docker
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-plugin git
sudo usermod -aG docker $USER && newgrp docker
```

## 2. Get CVAT
```bash
git clone https://github.com/cvat-ai/cvat
cd cvat
```

## 3. Set the public address
```bash
# use your domain, or the server's public IP
export CVAT_HOST=cvat.yourdomain.com      # or e.g. 203.0.113.10
```
(Optional) copy our env template for reference:
```bash
# from THIS repo: deploy/.env.example  → keep your real values out of git
```

## 4. Start CVAT

**HTTP (quick, IP or domain):**
```bash
docker compose up -d
```
Open: `http://<CVAT_HOST>:8080`

**HTTPS (recommended for production, needs a real domain):**
```bash
export ACME_EMAIL=you@yourdomain.com
docker compose -f docker-compose.yml -f docker-compose.https.yml up -d
```
Open: `https://<CVAT_HOST>`

## 5. Create the admin user
```bash
docker exec -it cvat_server bash -ic 'python3 ~/manage.py createsuperuser'
```

## 6. Create the project + labels (automated)
From THIS repo, with the admin credentials you just made:
```bash
pip install cvat-sdk
python scripts/setup_cvat_project.py \
    --host http://<CVAT_HOST>:8080 \
    --user <admin> --password <admin_password>
```
This creates the **ninjacart-crate-counting** project with the 4 crate labels. (You can also do it by hand in the UI — see `docs/hosting.md`.)

## 7. Upload frames + invite the labeller
- In the UI: open the project → **Create task** → upload the frames ZIP (provided separately — footage is confidential, not in this repo).
- Project/Org → **Members** → invite the labeller by email, role **Worker**.
- Send them `docs/labelling-guide.md`.

## 8. When labelling is done → export
Task/Project → **Export** → format **YOLO 1.1** → hand the export back for training.

---

### Keep safe
- Footage and the frames ZIP are **confidential** — share only with the labeller, never commit to git.
- Back up the Docker volume `cvat_db` (the annotations live there).
- Admin password: store in your secrets manager, not in this repo.
