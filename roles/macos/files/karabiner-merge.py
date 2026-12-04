#!/usr/bin/env python3
"""Merge a Karabiner rules file into the selected profile of karabiner.json.

Rules are matched by description, so edits in the repo replace the live copy
and rules added by hand in Karabiner's UI are kept. Prints "changed" on write.
"""
import json
import os
import sys

rules_path, config_path = sys.argv[1], sys.argv[2]
managed = json.load(open(rules_path))["rules"]

if os.path.exists(config_path):
    config = json.load(open(config_path))
else:
    config = {"profiles": [{"name": "Default profile", "selected": True}]}

profiles = config.setdefault("profiles", [])
profile = next((p for p in profiles if p.get("selected")), profiles[0] if profiles else None)
if profile is None:
    profile = {"name": "Default profile", "selected": True}
    profiles.append(profile)

existing = profile.setdefault("complex_modifications", {}).setdefault("rules", [])
names = {r["description"] for r in managed}
merged = [r for r in existing if r.get("description") not in names] + managed

if merged != existing:
    profile["complex_modifications"]["rules"] = merged
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    with open(config_path, "w") as f:
        json.dump(config, f, indent=4)
        f.write("\n")
    os.chmod(config_path, 0o600)
    print("changed")
