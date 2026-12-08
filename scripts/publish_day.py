"""Katha Chitra auto-upload.
Owner ka niyam (8 Dec 2026): video roz upload ho, par PRIVATE. Public owner khud karega.
Isliye yahan se na YouTube par public/schedule hota hai, na Instagram par post.
"""
import argparse, datetime, json, subprocess, sys
from composio_mcp import MCP
import post_youtube

EP = "../episodes.json"
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

def now_ist():
    return datetime.datetime.now(IST)


def at_seven(day, hhmm="19:00"):
    h, m = (int(x) for x in (hhmm or "19:00").split(":"))
    return datetime.datetime.combine(day, datetime.time(h, m), IST)


def slot_of(e):
    """Is episode ka post-samay: episodes.json ka "time" (jaise "09:00"), na ho to shaam 7 baje."""
    return at_seven(episode_day(e), e.get("time") or "19:00")


def save(eps, msg):
    json.dump(eps, open(EP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    subprocess.run(["git", "add", "episodes.json"], cwd="..", check=False)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd="..").returncode != 0:
        subprocess.run(["git", "commit", "-m", msg], cwd="..", check=False)
        for _ in range(3):
            if subprocess.run(["git", "push"], cwd="..").returncode == 0:
                return
            subprocess.run(["git", "pull", "--rebase"], cwd="..", check=False)
        raise SystemExit("episodes.json push nahi hua; dohri post se bachne ke liye ruk rahe hain")


def episode_day(e):
    try:
        return datetime.date.fromisoformat(e.get("date", ""))
    except ValueError:
        return None


def pending(eps):
    return [(k, eps[k]) for k in sorted(eps, key=lambda x: int(x))
            if eps[k].get("auto") and eps[k].get("status") != "posted" and episode_day(eps[k])]


def youtube_early(m, eps, k, e, dry):
    """YouTube upload. True = theek."""
    checked, vid = post_youtube.find_existing(m, e["title"])
    if not checked:
        print(f"Bhag {k}: channel ki list nahi mili, dohri video se bachne ke liye upload roka")
        return False
    if vid:
        print(f"Bhag {k}: yeh video channel par pehle se hai ({vid}), dobara upload nahi")
        if not dry:
            e["youtube_id"] = vid
            e["status"] = "uploaded_private"
            save(eps, f"Bhag {k}: YouTube par pehle se tha ({vid})")
        return True
    # owner khud public karega: hamesha private, koi schedule nahi
    ok, vid = post_youtube.upload(m, e, privacy="private", dry=dry)
    if not ok:
        return False
    if dry:
        return True
    e["youtube_id"] = vid
    e["status"] = "uploaded_private"
    save(eps, f"Bhag {k}: YouTube par private upload ({vid})")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.date and not a.dry_run:
        # haath se date dene par bhi asli ghadi chalegi, taaki samay se pehle post na ho
        print("Note: asli post mein date input nahi maana jata")
    eps = json.load(open(EP, encoding="utf-8"))
    cache = {}

    def client():
        if "m" not in cache:
            cache["m"] = MCP()
        return cache["m"]

    def clock():
        if a.dry_run and a.date:
            return at_seven(datetime.date.fromisoformat(a.date)) - datetime.timedelta(hours=11)
        return now_ist()

    failed = []

    # 1) Aaj (ya chhooti hui purani tarikh) ki YouTube video upload
    for k, e in pending(eps):
        if episode_day(e) <= clock().date() and not e.get("youtube_id"):
            if not youtube_early(client(), eps, k, e, a.dry_run):
                failed.append(f"Bhag {k}: YouTube")

    if failed:
        print("FAIL:", failed)
        sys.exit(1)
    print("Theek")


if __name__ == "__main__":
    main()
