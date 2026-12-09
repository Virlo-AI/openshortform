#!/usr/bin/env python3
"""Fetch a YouTube channel's recent Shorts into the audit CSV, with the official YouTube Data API v3.

Needs a free API key from Google Cloud (YouTube Data API v3 enabled) in $YOUTUBE_API_KEY.
Python 3.8+, standard library only. The key is read from the environment and never printed.

    python3 youtube_posts.py @channelhandle --max 60 --out posts.csv

Quota: about 1 unit to find the channel, plus about 2 units per 50 uploads read.
The free default quota is 10,000 units a day, so one audit uses a tiny part of it.

Which uploads count as Shorts: the API has no Shorts flag, so this keeps uploads of 180 seconds
or less (the Shorts length limit) and says how many longer uploads it skipped. A short upload
that was posted as a regular video is counted too; say so in the report.
"""
import argparse
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3/"
SHORTS_MAX_S = 180


def get(endpoint, key, **params):
    params["key"] = key
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "openshortform-audit"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(body)["error"]["message"]
        except (ValueError, KeyError):
            msg = body[:200]
        sys.exit(f"YouTube API {endpoint} failed ({e.code}): {msg}")


def iso_duration_s(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return None
    days, h, mi, s = (int(x or 0) for x in m.groups())
    return days * 86400 + h * 3600 + mi * 60 + s


def channel(key, ref):
    ref = ref.strip()
    m = re.search(r"youtube\.com/(@[\w.\-]+|channel/(UC[\w\-]{22}))", ref)
    if m:
        ref = m.group(2) or m.group(1)
    if ref.startswith("UC") and len(ref) == 24:
        data = get("channels", key, part="snippet,contentDetails,statistics", id=ref)
    else:
        data = get("channels", key, part="snippet,contentDetails,statistics", forHandle=ref if ref.startswith("@") else "@" + ref)
    items = data.get("items") or []
    if not items:
        sys.exit(f"No channel found for {ref}.")
    return items[0]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fetch a channel's recent Shorts into the audit CSV.")
    ap.add_argument("channel", help="@handle, channel URL or UC... channel id")
    ap.add_argument("--max", type=int, default=60, help="Shorts to keep (default 60)")
    ap.add_argument("--scan", type=int, default=300, help="uploads to read at most while looking for Shorts (default 300)")
    ap.add_argument("--out", default="posts.csv")
    args = ap.parse_args(argv)

    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY first (a free key: Google Cloud console, enable YouTube Data API v3, create an API key).")

    ch = channel(key, args.channel)
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    title = ch["snippet"]["title"]
    subs = ch.get("statistics", {}).get("subscriberCount")

    rows, skipped, read, token = [], 0, 0, None
    while len(rows) < args.max and read < args.scan:
        page = get("playlistItems", key, part="contentDetails", playlistId=uploads, maxResults=50, **({"pageToken": token} if token else {}))
        ids = [it["contentDetails"]["videoId"] for it in page.get("items", [])]
        read += len(ids)
        if ids:
            vids = get("videos", key, part="snippet,statistics,contentDetails", id=",".join(ids), maxResults=50)
            for v in vids.get("items", []):
                dur = iso_duration_s(v["contentDetails"].get("duration"))
                if dur is None or dur > SHORTS_MAX_S:
                    skipped += 1
                    continue
                st = v.get("statistics", {})
                rows.append({
                    "url": f"https://www.youtube.com/shorts/{v['id']}",
                    "posted": v["snippet"]["publishedAt"],
                    "views": st.get("viewCount", ""),
                    "likes": st.get("likeCount", ""),  # hidden like counts come back empty
                    "comments": st.get("commentCount", ""),
                    "shares": "",
                    "saves": "",
                    "duration_s": dur,
                    "caption": v["snippet"]["title"],
                    "pinned": "",
                    "paid": "",
                })
                if len(rows) >= args.max:
                    break
        token = page.get("nextPageToken")
        if not token:
            break

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["url", "posted", "views", "likes", "comments", "shares", "saves", "duration_s", "caption", "pinned", "paid"])
        w.writeheader()
        w.writerows(rows)
    print(f"{title} ({subs or 'hidden'} subscribers): {len(rows)} Shorts written to {args.out}; "
          f"{read} uploads read, {skipped} longer than {SHORTS_MAX_S} s skipped.")


if __name__ == "__main__":
    main()
