#!/usr/bin/env python3
"""OpenShortForm audit: measure one account's short-form posts against its own typical views.

Reads a CSV of posts (one row per post), writes results JSON and prints a Markdown summary.
Python 3.8+, standard library only.

    python3 audit.py posts.csv --handle @name --platform tiktok --out shortform-audit/

CSV columns (header row required; only url, posted and views are required):
    url, posted, views, likes, comments, shares, saves, duration_s, caption, pinned, paid

- posted: YYYY-MM-DD, or an ISO date-time (a time enables the posting-slot table; UTC is assumed
  unless the value carries an offset).
- pinned, paid: yes/no, true/false, 1/0. Leave blank if you don't know.
- Numbers may use thousands separators or K/M suffixes ("12,400", "1.2M", "38K").
"""
import argparse
import csv
import json
import os
import re
import statistics
import sys
from datetime import datetime, timezone

BANDS = [  # (lower bound, label) checked from the top
    (3.0, "breakout"),
    (1.5, "above typical"),
    (0.67, "about typical"),
    (0.0, "below typical"),
]
MIN_OTHERS = 3          # other posts needed to measure a post
REPEAT_AT = 10.0        # the repeat check uses 10x
LOW_LIKE_RATE = 0.005   # likes under 0.5% of views on a post with 1,000+ views: probably bought reach
LIKE_RATE_MIN_VIEWS = 1000
DURATION_BUCKETS = [(0, 15, "under 15 s"), (15, 30, "15-30 s"), (30, 60, "30-60 s"), (60, 10**9, "60 s or more")]
SLOTS = [(6, 12, "morning 06-12"), (12, 17, "afternoon 12-17"), (17, 22, "evening 17-22")]  # else late 22-06
MIN_GROUP = 3           # a duration bucket needs 3 measured posts; a slot needs 2
TRUE = {"yes", "y", "true", "1", "x"}


def parse_number(raw):
    if raw is None:
        return None
    s = str(raw).strip().replace(",", "").replace("_", "").replace(" ", "").lower()
    if s in ("", "-", "na", "n/a", "none", "null"):
        return None
    mult = 1
    if s.endswith("k"):
        mult, s = 1_000, s[:-1]
    elif s.endswith("m"):
        mult, s = 1_000_000, s[:-1]
    elif s.endswith("b"):
        mult, s = 1_000_000_000, s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return None


def parse_posted(raw):
    """Returns (datetime in UTC, has_time) or (None, False)."""
    s = (raw or "").strip()
    if not s:
        return None, False
    if re.fullmatch(r"\d{8}", s):  # yt-dlp style 20261117
        s = f"{s[:4]}-{s[4:6]}-{s[6:]}"
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc), False
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc), True
    except ValueError:
        return None, False


def band(multiple):
    for lower, label in BANDS:
        if multiple >= lower:
            return label
    return "below typical"


def read_posts(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    posts = []
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
        posted, has_time = parse_posted(r.get("posted"))
        posts.append({
            "row": i,
            "url": r.get("url", ""),
            "posted": posted.isoformat() if posted else None,
            "_dt": posted,
            "_has_time": has_time,
            "views": parse_number(r.get("views")),
            "likes": parse_number(r.get("likes")),
            "comments": parse_number(r.get("comments")),
            "shares": parse_number(r.get("shares")),
            "saves": parse_number(r.get("saves")),
            "duration_s": parse_number(r.get("duration_s")),
            "caption": r.get("caption", ""),
            "pinned": r.get("pinned", "").lower() in TRUE,
            "paid": r.get("paid", "").lower() in TRUE,
        })
    return posts


def clean(posts):
    """Splits posts into usable ones and notes on what was left out of typical views."""
    notes, usable = [], []
    missing = [p for p in posts if not p["views"] and (p["comments"] or 0) > 0]
    unusable = [p for p in posts if p["views"] is None and p not in missing]
    for p in posts:
        if p in missing or p in unusable:
            continue
        usable.append(p)
    if missing:
        notes.append(f"{len(missing)} post(s) show 0 or no views but have comments: a missing count, left out.")
    if unusable:
        notes.append(f"{len(unusable)} row(s) have no views value, left out (rows {', '.join(str(p['row']) for p in unusable)}).")

    # Probably pinned: marked, or at the top of a newest-first list and far older than the rest.
    dated = [p for p in usable if p["_dt"]]
    if len(dated) >= 5:
        median_dt = sorted(p["_dt"] for p in dated)[len(dated) // 2]
        newest_rest = sorted((p["_dt"] for p in dated), reverse=True)
        for p in usable[:3]:
            if p["pinned"] or not p["_dt"]:
                continue
            later = [d for d in newest_rest if d > p["_dt"]]
            if p["_dt"] < median_dt and len(later) >= len(dated) // 2 and (median_dt - p["_dt"]).days > 60:
                p["pinned"] = True
                p["pinned_guess"] = True
    pinned = [p for p in usable if p["pinned"]]
    if pinned:
        guessed = sum(1 for p in pinned if p.get("pinned_guess"))
        notes.append(f"{len(pinned)} pinned post(s) left out of typical views"
                     + (f" ({guessed} probably pinned: at the top and far older than the rest)" if guessed else "") + ".")
    return usable, notes


def bought_reach(p):
    if p["paid"]:
        return "labelled paid"
    if p["views"] and p["views"] >= LIKE_RATE_MIN_VIEWS and p["likes"] is not None:
        if p["likes"] < LOW_LIKE_RATE * p["views"]:
            return "like rate under 0.5%"
    return None


def measure(usable):
    baseline_pool = [p for p in usable if not p["pinned"]]
    for p in usable:
        others = [q["views"] for q in baseline_pool if q is not p]
        p["bought_reach"] = bought_reach(p)
        if len(others) < MIN_OTHERS:
            p["typical_views"], p["outlier"], p["label"] = None, None, "unmeasured"
            continue
        typical = statistics.median(others)
        if typical <= 0:
            p["typical_views"], p["outlier"], p["label"] = typical, None, "unmeasured"
            continue
        p["typical_views"] = typical
        p["outlier"] = round(p["views"] / typical, 2)
        p["label"] = band(p["outlier"])
    return baseline_pool


def per_100_views(p, key):
    if p.get(key) is None or not p["views"]:
        return None
    return round(100 * p[key] / p["views"], 2)


def groups(measured, key_fn, min_n):
    out = {}
    for p in measured:
        k = key_fn(p)
        if k:
            out.setdefault(k, []).append(p)
    rows = []
    for k, ps in out.items():
        rows.append({
            "group": k,
            "posts": len(ps),
            "median_outlier": round(statistics.median(x["outlier"] for x in ps), 2),
            "breakouts": sum(1 for x in ps if x["outlier"] >= 3),
            "enough": len(ps) >= min_n,
        })
    return sorted(rows, key=lambda r: (-r["enough"], -r["median_outlier"]))


def duration_bucket(p):
    d = p["duration_s"]
    if d is None:
        return None
    for lo, hi, label in DURATION_BUCKETS:
        if lo <= d < hi:
            return label
    return None


def slot(p):
    if not p["_has_time"]:
        return None
    h = p["_dt"].hour
    for lo, hi, label in SLOTS:
        if lo <= h < hi:
            return label
    return "late 22-06"


def cadence(posts):
    dts = sorted(p["_dt"] for p in posts if p["_dt"])
    if len(dts) < 2:
        return None
    span_days = max((dts[-1] - dts[0]).days, 1)
    gaps = [((b - a).days, a, b) for a, b in zip(dts, dts[1:])]
    longest = max(gaps, key=lambda g: g[0])
    return {
        "first": dts[0].date().isoformat(),
        "last": dts[-1].date().isoformat(),
        "posts": len(dts),
        "posts_per_week": round(7 * (len(dts) - 1) / span_days, 1),
        "longest_gap_days": longest[0],
        "longest_gap_from": longest[1].date().isoformat(),
        "longest_gap_to": longest[2].date().isoformat(),
    }


def shortlist_threshold(organic):
    passing = [p for p in organic if p["outlier"] >= 3]
    if len(passing) < 5 and len(organic) >= 5:
        return 2.0, "fewer than 5 posts reached 3x, so the shortlist starts at 2x"
    if len(passing) > len(organic) / 2:
        return 5.0, "more than half the posts reached 3x, so the shortlist starts at 5x"
    return 3.0, None


def fmt_n(x):
    if x is None:
        return "-"
    x = float(x)
    if x >= 1_000_000:
        return f"{x / 1_000_000:.1f}M"
    if x >= 10_000:
        return f"{x / 1_000:.0f}K"
    if x >= 1_000:
        return f"{x / 1_000:.1f}K"
    return f"{x:.0f}"


def run(args):
    posts = read_posts(args.csv)
    if not posts:
        sys.exit("The CSV has no rows.")
    usable, notes = clean(posts)
    baseline_pool = measure(usable)
    measured = [p for p in usable if p["outlier"] is not None]
    organic = [p for p in measured if not p["bought_reach"]]
    bought = [p for p in measured if p["bought_reach"]]
    if len(bought) >= 3:
        notes.append(f"{len(bought)} posts look like bought reach. They stay in typical views, so typical views are not all organic reach.")

    # Pinned posts count in the repeat check, but not in the shortlist, bands or groups.
    recent = [p for p in organic if not p["pinned"]]
    threshold, tune_note = shortlist_threshold(recent) if recent else (3.0, None)
    if tune_note:
        notes.append(tune_note + " (the labels don't change).")
    shortlist = sorted((p for p in recent if p["outlier"] >= threshold), key=lambda p: -p["outlier"])
    repeat = [p for p in organic if p["outlier"] >= REPEAT_AT]
    repeat_read = (f"repeatable: {len(repeat)} posts at 10x or more" if len(repeat) >= 2 else
                   "possibly repeatable: exactly 1 post at 10x or more" if len(repeat) == 1 else
                   "no post at 10x or more: no formula to borrow yet")

    for p in measured:
        p["shares_per_100"] = per_100_views(p, "shares")
        p["saves_per_100"] = per_100_views(p, "saves")
        p["likes_per_100"] = per_100_views(p, "likes")

    def med(ps, key):
        vals = [p[key] for p in ps if p.get(key) is not None]
        return round(statistics.median(vals), 2) if vals else None
    breakouts = [p for p in recent if p["outlier"] >= 3]
    rest = [p for p in recent if p["outlier"] < 3]
    engagement = {k: {"breakouts": med(breakouts, k), "rest": med(rest, k)}
                  for k in ("likes_per_100", "shares_per_100", "saves_per_100")} if breakouts and rest else None

    typical_all = statistics.median(p["views"] for p in baseline_pool) if baseline_pool else None
    result = {
        "handle": args.handle,
        "platform": args.platform,
        "source_csv": os.path.basename(args.csv),
        "run_date": datetime.now(timezone.utc).date().isoformat(),
        "posts_in_csv": len(posts),
        "posts_measured": len(measured),
        "typical_views": typical_all,
        "notes": notes,
        "shortlist_threshold": threshold,
        "repeat_check": {"posts_at_10x": len(repeat), "read": repeat_read},
        "bands": {label: sum(1 for p in recent if p["label"] == label) for _, label in BANDS},
        "by_duration": groups(recent, duration_bucket, MIN_GROUP),
        "by_slot": groups(recent, slot, 2),
        "cadence": cadence(usable),
        "engagement_breakouts_vs_rest": engagement,
        "shortlist": [strip(p) for p in shortlist],
        "bought_reach": [strip(p) for p in bought],
        "posts": [strip(p) for p in usable],
    }

    os.makedirs(args.out, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", (args.handle or "account").lower()).strip("-") or "account"
    out_json = os.path.join(args.out, f"{result['run_date']}-{slug}-results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(summary(result, out_json))
    return result


def strip(p):
    return {k: v for k, v in p.items() if not k.startswith("_")}


def summary(r, out_json):
    lines = [f"# {r['handle'] or 'Account'} on {r['platform'] or 'short-form'}: {r['posts_measured']} posts measured",
             f"Typical views across the cleaned posts (each post is measured against the others only): {fmt_n(r['typical_views'])}"]
    c = r["cadence"]
    if c:
        lines.append(f"Posts {c['first']} to {c['last']}: {c['posts_per_week']} a week; longest gap {c['longest_gap_days']} days "
                     f"({c['longest_gap_from']} to {c['longest_gap_to']})")
    lines.append("Bands (organic posts): " + " · ".join(f"{k} {v}" for k, v in r["bands"].items()))
    lines.append(f"Repeat check: {r['repeat_check']['read']}")
    for n in r["notes"]:
        lines.append(f"Note: {n}")
    lines += ["", f"## Shortlist ({r['shortlist_threshold']:g}x and up, organic)",
              "| # | Post | Posted | Views | Typical | Outlier | Likes/100 | Shares/100 | Saves/100 | Length | Caption |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, p in enumerate(r["shortlist"], 1):
        cap = (p["caption"] or "").replace("|", "/")[:60]
        lines.append(f"| {i} | [link]({p['url']}) | {(p['posted'] or '-')[:10]} | {fmt_n(p['views'])} | {fmt_n(p['typical_views'])} | "
                     f"{p['outlier']:g}x | {p['likes_per_100'] if p['likes_per_100'] is not None else '-'} | "
                     f"{p['shares_per_100'] if p['shares_per_100'] is not None else '-'} | "
                     f"{p['saves_per_100'] if p['saves_per_100'] is not None else '-'} | "
                     f"{fmt_n(p['duration_s'])}{' s' if p['duration_s'] is not None else ''} | {cap} |")
    if not r["shortlist"]:
        lines.append("| - | No organic post reached the shortlist threshold. | | | | | | | | | |")
    e = r.get("engagement_breakouts_vs_rest")
    if e:
        lines += ["", "## Breakouts vs the rest (median per 100 views)", "| | Breakouts (3x+) | The rest |", "|---|---|---|"]
        for k, label in (("likes_per_100", "Likes"), ("shares_per_100", "Shares"), ("saves_per_100", "Saves")):
            lines.append(f"| {label} | {e[k]['breakouts'] if e[k]['breakouts'] is not None else '-'} | {e[k]['rest'] if e[k]['rest'] is not None else '-'} |")
    for title, key in (("By length", "by_duration"), ("By posting slot (UTC)", "by_slot")):
        rows = r[key]
        if rows:
            lines += ["", f"## {title}", "| Group | Posts | Median outlier | Breakouts (3x+) | Enough posts to call it |", "|---|---|---|---|---|"]
            for g in rows:
                lines.append(f"| {g['group']} | {g['posts']} | {g['median_outlier']:g}x | {g['breakouts']} | {'yes' if g['enough'] else 'no'} |")
    if r["bought_reach"]:
        lines += ["", "## Probably bought reach (not counted as breakouts)"]
        for p in r["bought_reach"]:
            lines.append(f"- [link]({p['url']}) {fmt_n(p['views'])} views, {p['bought_reach']}")
    lines += ["", f"Saved: {out_json}"]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Measure one account's short-form posts against its own typical views.")
    ap.add_argument("csv", help="posts CSV (see the header of this script)")
    ap.add_argument("--handle", default="", help="the account, e.g. @name")
    ap.add_argument("--platform", default="", help="tiktok, youtube, instagram")
    ap.add_argument("--out", default="shortform-audit", help="output folder (default: shortform-audit)")
    return run(ap.parse_args(argv))


if __name__ == "__main__":
    main()
