# Audit one account in an hour, free

You need: the account's profile, a spreadsheet, and an hour. No key, no paid tool. The [shortform-audit](../../skills/shortform-audit/SKILL.md) skill does steps 2 to 5 for you if you use an AI agent.

## 1. Collect 20 to 30 recent posts (15–30 minutes)
Copy them into a sheet with these columns (the same as the skill's [template](../../skills/shortform-audit/templates/posts.csv)): link, date, views, likes, comments, shares, saves, length in seconds, caption, pinned, paid. Link and views are enough to start.
- **Your own account:** export from the platform's analytics instead of copying by hand.
- **YouTube Shorts:** the free YouTube Data API returns all of this in one go ([data-sources.md](../data-sources.md)).
- Mark pinned posts, and posts labelled as ads or paid partnerships.

## 2. Find typical views (5 minutes)
Leave out pinned posts and posts with a missing view count. Typical views is the middle value of the rest. For each post, the strict version leaves that post out; with 20+ posts the difference is small.

## 3. Measure every post (5 minutes)
Each post's outlier is how many times more views it got than typical views. Label it: breakout (3×+), above typical (1.5–3×), about typical (0.67–1.5×), below typical. Move any post with likes under 0.5% of its views (1,000+ views) to a "bought reach" list.

## 4. Find what the breakouts share (15 minutes)
Group every post into 3 to 5 pillars by what it's about. For each pillar: posts, breakouts, median outlier. Look for the sharper split inside the best one. Compare breakouts with the rest on length, posting time, and shares and saves per 100 views. Only call a group with 3 or more posts.

## 5. Decide what to film (10 minutes)
Up to 3 videos, each built on a pillar or format that the breakouts share, each citing a real post and its number. One thing to stop: the group with the most posts below typical. If nothing qualifies, say so; fewer, better moves beat filler.

The method behind each step: [method/outliers.md](../method/outliers.md), [method/patterns.md](../method/patterns.md).
