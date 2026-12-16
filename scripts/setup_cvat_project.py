#!/usr/bin/env python3
"""
Create the CVAT project + crate labels automatically (so the host team
doesn't click through the UI).

Prereq:  pip install cvat-sdk
Run after CVAT is up and an admin user exists (see deploy/DEPLOY.md).

Usage:
  python scripts/setup_cvat_project.py --host http://<CVAT_HOST>:8080 \
                                       --user admin --password '***'
"""
import argparse
import sys

# crate colour classes  ->  a display colour for the CVAT box
CLASSES = [
    ("crate_orange", "#FF8C00"),
    ("crate_yellow", "#FFD400"),
    ("crate_green",  "#2ECC40"),
    ("crate_blue",   "#0074D9"),
]
PROJECT_NAME = "ninjacart-crate-counting"


def main():
    ap = argparse.ArgumentParser(description="Create the CVAT crate-counting project + labels.")
    ap.add_argument("--host", required=True, help="CVAT URL, e.g. http://1.2.3.4:8080")
    ap.add_argument("--user", required=True, help="CVAT admin username")
    ap.add_argument("--password", required=True, help="CVAT admin password")
    args = ap.parse_args()

    try:
        from cvat_sdk import make_client, models
    except ImportError:
        sys.exit("cvat-sdk not installed. Run:  pip install cvat-sdk")

    labels = [models.PatchedLabelRequest(name=name, color=color) for name, color in CLASSES]
    spec = models.ProjectWriteRequest(name=PROJECT_NAME, labels=labels)

    with make_client(host=args.host, credentials=(args.user, args.password)) as client:
        project = client.projects.create(spec=spec)
        print(f"Created project '{PROJECT_NAME}' (id={project.id}) with labels:")
        for name, _ in CLASSES:
            print(f"  - {name}")
        print("\nNext in the CVAT UI:")
        print("  1. Open the project -> Create task -> upload the frames ZIP.")
        print("  2. Members -> invite the labeller (role: Worker).")
        print("  3. Send them docs/labelling-guide.md.")


if __name__ == "__main__":
    main()
