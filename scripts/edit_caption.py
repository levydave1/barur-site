#!/usr/bin/env python3
"""Edit the caption of a published Facebook video/reel (description) or post (message).
Usage: POST_ID=<id> POST_KEY=<posts.json id> python scripts/edit_caption.py
The new text is the current 'text' of that entry in social/posts.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import publish_social as ps

post_id = os.environ.get("POST_ID", "").strip(); key = os.environ.get("POST_KEY", "").strip()
if not post_id or not key:
    sys.exit("POST_ID and POST_KEY are required")
d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "social", "posts.json"), encoding="utf-8"))
text = next(p["text"] for p in d["posts"] if p["id"] == key)
tok = ps.page_token()
for field in ("description", "message"):
    try:
        res = ps.graph("POST", post_id, tok, **{field: text})
        print(f"::notice::updated {field} of {post_id} {res}"); break
    except Exception as e:
        print(f"::warning::{field} failed: {ps.scrub(e)}")
else:
    sys.exit(1)
