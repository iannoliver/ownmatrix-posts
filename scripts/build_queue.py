#!/usr/bin/env python3
"""Gera queue.json na raiz: lista dos posts (pasta, data, status, título)."""
import json, os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "posts")
items = []
for name in sorted(os.listdir(POSTS)):
    path = os.path.join(POSTS, name, "post.json")
    if not os.path.isfile(path):
        continue
    meta = json.load(open(path, encoding="utf-8"))
    first = (meta.get("caption") or "").strip().splitlines()
    items.append({
        "folder": name,
        "date": meta.get("date"),
        "status": meta.get("status"),
        "title": first[0] if first else "",
    })
out = {"generated_at": datetime.now(timezone.utc).isoformat(), "posts": items}
json.dump(out, open(os.path.join(ROOT, "queue.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(f"queue.json com {len(items)} post(s).")
