"""Read-only report: status and reach of recent Facebook reels and IG posts -> social/fb-insights.json"""
import json, os, requests
G = "https://graph.facebook.com/v21.0"; PAGE = "1311897388675254"
T = os.environ["META_PAGE_TOKEN"]
def get(path, **p):
    r = requests.get(f"{G}/{path}", params={**p, "access_token": tok}, timeout=60)
    try: return r.json()
    except Exception: return {"http": r.status_code, "text": r.text[:300]}
tok = T
pt = get(PAGE, fields="access_token").get("access_token")
if pt: tok = pt
out = {"page": get(PAGE, fields="name,followers_count,fan_count,is_published,verification_status")}
posts = json.load(open("social/posts.json"))["posts"]
rows = []
for x in posts:
    if x.get("publish_at", "") < "2026-11-20": continue
    fb = (x.get("results") or {}).get("facebook") or {}
    ig = (x.get("results") or {}).get("instagram") or {}
    row = {"id": x["id"], "status": x["status"]}
    if fb.get("id"):
        v = fb["id"]
        row["fb_video"] = get(v, fields="status,published,permalink_url,length,created_time,is_crossposting_eligible")
        row["fb_insights"] = {m: get(f"{v}/video_insights", metric=m) for m in ["blue_reels_play_count","fb_reels_total_plays","fb_reels_replay_count","post_video_avg_time_watched","post_video_social_actions"]}
        pid = get(v, fields="post_id").get("post_id")
        if pid: row["fb_post"] = get(f"{PAGE}_{pid}" if "_" not in str(pid) else pid, fields="shares")
    if ig.get("id") and ig["id"].isdigit():
        row["ig"] = get(ig["id"], fields="permalink,like_count,comments_count")
        row["ig_insights"] = get(f"{ig['id']}/insights", metric="reach,views,shares,ig_reels_avg_watch_time")
    rows.append(row)
out["posts"] = rows
out["page_reels"] = get(f"{PAGE}/video_reels", fields="id,status,published,created_time", limit=30)
json.dump(out, open("social/fb-insights.json", "w"), ensure_ascii=False, indent=1)
print("ok", len(rows))
