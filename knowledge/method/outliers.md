# Which posts actually worked: measuring a post against its own creator

Raw views mislead. A 2M-view video from a 10M-follower account is a normal day. 400K views from a 15K-follower account is a breakout. Ranking by views mostly shows you big accounts having an ordinary week.

So measure every post against the account that posted it.

## Typical views and the N× outlier
- **Typical views** is what the account's other recent posts typically get. Use the middle value of those posts (the median), not the average, so one huge hit doesn't drag the baseline up.
- **A post never counts toward its own typical views.** Compare it with the others only.
- **N× outlier** is how many times more views a post got than the account's typical views. A post on 50K views from an account that typically gets 10K is a 5× outlier.
- You need **at least 3 other posts** to measure one. With fewer, call the post unmeasured. Don't guess.

## Four bands
| Band | Outlier |
|---|---|
| **Breakout** | 3× or more |
| Above typical | 1.5× to 3× |
| About typical | 0.67× to 1.5× |
| Below typical | under 0.67× |

**Tuning a shortlist:** start at 3×. If fewer than about 5 posts pass, drop to 2× and say so. If more than half pass, raise it to 5×. Tuning changes which posts you look at, never the bands: a 2.1× post is still "above typical".

## Clean the baseline before you trust it
- **Pinned posts.** A post at the top of a profile that is far older than the posts after it is probably pinned. Leave it out of typical views and out of the shortlist. Platforms don't always flag pins, so say "probably pinned".
- **Missing counts.** A post showing 0 views but with comments is a missing number, not a flop. Leave it out and say how many.
- **Fresh posts.** Views from the last two or three days are still growing. Say so beside them.

## Bought reach is not a breakout
Ads, boosted posts and paid partnerships get views that a normal post can't.
- A post **labelled paid**, or with **likes under about 0.5% of views** (on posts with 1,000+ views), most likely had its views bought. Organic short-form usually earns several likes per 100 views; 7M views with 7K likes is an ad budget.
- Below 1,000 views, don't judge the like rate: one like more or less swings it.
- List these posts apart. They stay in typical views (they're part of what the page gets), but they never count as breakouts or in patterns.

## One hit is not a formula: the repeat check
Small accounts make 3× easy: 5K views on typical views of 1.5K is a 3.3× outlier. So the repeat check uses 10×.
- **2 or more posts at 10× or more:** repeatable. The account has a formula worth studying.
- **Exactly 1:** possibly repeatable. One more would confirm it.
- **None:** one-off. Borrow the idea, not the playbook.

Say "4 of 15 posts", never "their defining hit".

## Across accounts and platforms
To compare posts from different accounts, compare their outliers, never their raw views. Across platforms, compare each post with its own creator's audience the same way; never rank a TikTok against a YouTube Short by views.

## Run it
The free [shortform-audit](../../skills/shortform-audit/SKILL.md) skill applies every rule on this page to one account, from a CSV you can fill in by hand. Its script, `scripts/audit.py`, has tests you can read.
