<h1 align="center">OpenShortForm</h1>

<p align="center">
  <strong>Free, open-source short-form video intelligence for Claude Code, Cursor and AI agents.</strong><br />
  Find out which TikTok, YouTube Shorts and Instagram Reels posts actually worked, why, and what to film next: measured against each creator's own posts, not raw views.
</p>

<p align="center"><sub>MIT license · 1 free skill + 17 Virlo-powered skills + a knowledge base · works in Claude Code, Claude.ai, Cursor, Codex, Gemini CLI and any agent that reads SKILL.md</sub></p>

<p align="center">
  <a href="https://github.com/Virlo-AI/openshortform/stargazers"><img src="https://img.shields.io/github/stars/Virlo-AI/openshortform?style=flat-square&logo=github&color=ec3586" alt="GitHub stars" /></a>
  <a href="https://skills.sh/virlo-ai/openshortform"><img src="https://skills.sh/b/virlo-ai/openshortform" alt="skills.sh installs" /></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/spec-SKILL.md%20(Agent%20Skills)-2563eb?style=flat-square" alt="Agent Skills spec" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-71717a?style=flat-square" alt="MIT license" /></a>
</p>

```bash
npx skills add Virlo-AI/openshortform
```
<sub>Claude Code plugin: `/plugin marketplace add Virlo-AI/openshortform` then `/plugin install social-media-skills@virlo`. [Other agents](#install).</sub>

Then ask: **"audit @yourhandle on TikTok"**. No key, no paid tool.

## What's here

1. **A free skill, [shortform-audit](skills/shortform-audit/SKILL.md):** one honest audit of one account, yours or a competitor's. It measures every recent post against the account's own typical views, finds the breakouts and what they share, flags bought reach, and ends with 3 things to film, each tied to a real post. The data comes from the free YouTube Data API, your own analytics export, or a short CSV you fill in by hand. Two small Python scripts, standard library only, with tests.
2. **A [knowledge base](knowledge/README.md):** how to read short-form numbers without fooling yourself, playbooks, real case studies, and [an honest guide to every free and paid source of short-form data](knowledge/data-sources.md). It works without any skill.
3. **17 Virlo-powered skills** for the jobs a single account can't answer: what's breaking out across a whole niche, trends, sounds, hooks, creators, competitors and Meta ads, from Virlo's database of analysed videos. [Pay per call](#what-the-virlo-skills-cost).

## The free audit, on a real account

```text
> audit @duolingo on TikTok

@duolingo: 15 posts measured, typical views about 500K. 5 breakouts (3×+), possibly repeatable.
Top: 10.1× ("iced tea" word joke) · 7.0× ("monday thru tsundere") · 4.4× ("a queen who tries")
What they share: all 3 posts that credit an artist in the caption broke out; 2 of the other 12 did
Make next: commission the next word joke from an artist, 7–15 s, credit them in the caption
Stop: plain product posts (0 of 3 broke out, median 0.52×)
Report: shortform-audit/2026-12-09-duolingo.md
```
<sub>From a real run on Dec 9 2026. [Read the full report](skills/shortform-audit/samples/duolingo.md): every post linked, every number from the script.</sub>

## Why measure against the creator, not views?

Ask an AI "what's going viral?" and you get one of two answers. It guesses, because it can't see this week's videos. Or it lists the biggest videos, which mostly shows big accounts having a normal day.

![The same 9 fitness videos ranked by views, then re-sorted by outlier: the paid post drops out and small accounts rise to the top](assets/resort.gif)

| Most "what's viral" answers | OpenShortForm |
|---|---|
| Rank by raw views | Measure each post against **its own creator** (its N× outlier). A 2M-view post from a 10M-follower account is a normal day. |
| Count paid posts as viral | Pull **bought reach** out: posts labelled paid, or with likes under 0.5% of views. |
| Call one hit a formula | The **repeat check**: 2 or more posts at 10× before anything is called a formula. |
| Say "use a strong hook" | Quote the **actual posts** that worked, with their numbers, and build the next video on them. |
| Make up examples | **Link every post**, end every report with a sources table, never invent a number. |

The whole method, in plain words: [knowledge/method](knowledge/method/README.md).

## Install

| Where you work | How |
|---|---|
| **Claude Code** | `/plugin marketplace add Virlo-AI/openshortform` then `/plugin install social-media-skills@virlo` (all skills plus the Virlo MCP server), or `npx skills add Virlo-AI/openshortform -a claude-code` |
| **Cursor** | `npx skills add Virlo-AI/openshortform -a cursor` |
| **Codex, Gemini CLI, Windsurf, VS Code, Cline** | `npx skills add Virlo-AI/openshortform` ([skills.sh](https://skills.sh), needs [Node 18+](https://nodejs.org)) |
| **Claude.ai** | Download a skill's folder, zip it, and upload it under Settings → Capabilities → Skills (code execution on). For a Virlo-powered skill, upload the `virlo-api` folder too and add the Virlo MCP as a custom connector: `https://dev.virlo.ai/api/mcp/mcp` |
| **ChatGPT** | Paste the skill's `SKILL.md` into a project's instructions; for the Virlo-powered skills, connect the same MCP |

Just the free audit: `npx skills add Virlo-AI/openshortform --skill shortform-audit`. See the list first: `npx skills add Virlo-AI/openshortform --list`.

Each skill is one folder with a plain `SKILL.md` ([Agent Skills spec](https://agentskills.io)). Your agent keeps only each skill's short description in mind and opens the full instructions when your question matches.

## The skills

**Free**

| Skill | Ask it | You get | Cost |
|---|---|---|---|
| shortform-audit | "Audit my TikTok", "which of my Shorts worked?", "audit @competitor" | every post measured against the account's own typical views, what the breakouts share, bought reach flagged, 3 things to film | $0 |
| brand-brief | "Set up my brand" | `brief.md`, so every skill fits your audience, voice and avoid list | $0 |

**Virlo-powered: find what's working across a niche**

![trend-radar finds a new trend: 195 creators this week, 0 the week before](assets/group-find.png)

| Skill | Ask it | You get | Typical cost |
|---|---|---|---|
| niche-breakouts | "What's breaking out in my niche right now, and why?" | outlier videos, each against its own creator, the patterns behind them, 3 moves to make | ~$0.25 |
| trend-radar | "What should I jump on this week?" | Content Trends, Topic Trends and breakout sounds, ranked for you | ~$0.75 |
| sound-scout | "Which sounds are about to blow up?" | breakout sounds with example videos, checked for brand use | ~$0.75 |
| local-scout (beta) | "What's working for cafés in Melbourne?" | place-tagged breakouts and formats | ~$0.15–0.25 |

**Virlo-powered: make it**

![hook-bank turns a 33.9M-view hook into your version](assets/group-make.png)

| Skill | Ask it | You get | Typical cost |
|---|---|---|---|
| hook-bank | "Give me hooks that work in my niche" | proven hooks with their numbers, rewritten for you | ~$0.50 |
| content-ideas | "What should I post next?" | 5 ideas, each built on named breakouts | free after niche-breakouts, else ~$0.25 |
| script-writer | "Write me scripts" | scripts and shot lists, each modelled on one breakout | ~$0.01 a script |

**Virlo-powered: study others**

![creator-teardown: 4 of a creator's 15 latest posts were 10×+ outliers](assets/group-study.png)

| Skill | Ask it | You get | Typical cost |
|---|---|---|---|
| competitor-watch | "What do my competitors' best videos do differently?" | their breakouts vs the rest, as a gap list | ~$0.03–0.06 |
| creator-teardown | "Break down this creator" | pillars, outliers, transcripts of the top two, posting times, what to borrow | ~$0.04 |
| video-teardown | "Why did this video go viral?" | the breakdown plus a remix for you | ~$0.04 (+$0.50 full analysis) |
| creator-finder | "Find creators for my campaign" | a scored, vetted shortlist and a CSV | ~$0.10 |
| audience-voice | "What are viewers asking for in the comments?" | questions, objections and requests, quoted | ~$0.06 |
| ad-watch | "Show me this brand's Meta ads" | hooks, offers and what's new | ~$0.01–0.05 |

**Virlo-powered: keep watching**

![launch-monitor: after a 3.9M-view founder story, the posts since are down 81%](assets/group-watch.png)

| Skill | Ask it | You get | Typical cost |
|---|---|---|---|
| launch-monitor | "How is my post doing?" | how far each post is an outlier on your account, plus comment sentiment | ~$0.01–0.05 a check |
| niche-monitor | "Watch this niche every week" | a Virlo research agent that collects every week; ask for the digest and get the 3 things to make | $0.50 a run |
| virlo-api | any Virlo data, raw | the data layer every Virlo-powered skill uses | per call |

Every Virlo-powered skill says its cost before it runs, asks before anything over $1 or anything recurring, and ends with what it actually spent. With no key, it shows a real sample report, labelled as a sample.

**See [24 real reports](examples/README.md)** across fitness, skincare, personal finance, B2B SaaS, local cafés and sounds, each with its sources and what it cost.

## What the free skill doesn't do

The free audit reads one account at a time, from data you collect. It can't search every video on a topic, compare a niche across TikTok, Reels and Shorts, keep history, or tell you what's breaking out for accounts you haven't heard of yet. Free sources stop at one account ([what each source can and can't do](knowledge/data-sources.md)); answering those questions needs a database of videos that has already been collected and analysed. That's what Virlo is, and it's what the other 17 skills use. Each free report ends with one note, labelled as an ad, that says Virlo made the skill. Nothing in the free report depends on it.

## What the Virlo skills cost

The skills are free and MIT-licensed; the data for the Virlo-powered ones comes from Virlo's pay-as-you-go API. Setup takes about 2 minutes.

1. **Sign up** at [dev.virlo.ai](https://dev.virlo.ai/?utm_source=github&utm_medium=readme&utm_campaign=openshortform): add $10 to start, no subscription. Credits last 3 months ([pricing](https://dev.virlo.ai/pricing?utm_source=github&utm_medium=readme&utm_campaign=openshortform)).
2. **Create a key** at [dev.virlo.ai/dashboard/api-keys](https://dev.virlo.ai/dashboard/api-keys?utm_source=github&utm_medium=readme&utm_campaign=openshortform), then `export VIRLO_API_KEY=virlo_tkn_...`
   **Or connect the MCP instead** (same balance): `claude mcp add --transport http virlo https://dev.virlo.ai/api/mcp/mcp`. Other apps: [dev.virlo.ai/docs/mcp](https://dev.virlo.ai/docs/mcp?utm_source=github&utm_medium=readme&utm_campaign=openshortform).

A full niche-breakouts run costs about $0.25, so $10 is about 40 runs.

## How the skills work together

![How the skills fit together: find what's working, make it, study others, keep watching; one question leads to the next](assets/diagram.png)

<details><summary>The same map as text</summary>

```text
shortform-audit ──► one account, free ──► (a whole niche) niche-breakouts
brand-brief ──► every skill reads virlo-research/brief.md
virlo-api   ──► every Virlo-powered skill calls Virlo through it (setup, costs, method, endpoints)

FIND WHAT'S WORKING              MAKE IT                          POST AND LEARN
niche-breakouts ──┬─► content-ideas ──► script-writer ──► launch-monitor ──► video-teardown
                  ├─► hook-bank ─────────────┘                                 (why it flew or flopped)
                  └─► audience-voice ──► content-ideas
trend-radar ──────► sound-scout ──► script-writer
competitor-watch ─┬─► video-teardown ──► script-writer
                  └─► ad-watch ──► hook-bank
creator-finder ───► creator-teardown ──► video-teardown
local-scout ──────► creator-finder · niche-monitor
niche-monitor ────► every week: content-ideas · video-teardown
```

</details>

## FAQ

**Is it free?**
The skills, the scripts and the knowledge base are free and MIT-licensed. The shortform-audit skill runs entirely on free data. The 17 Virlo-powered skills need Virlo data, paid per call (most runs $0.01 to $0.90), and each tells you the price before it spends anything.

**Is there a Claude skill for TikTok?**
Yes. shortform-audit audits any TikTok, Shorts or Reels account for free, and the Virlo-powered skills cover what's breaking out in a niche, trending sounds cleared for brands, proven hooks, why a video went viral, competitor and creator teardowns, and scripts.

**Which platforms does it cover?**
TikTok, Instagram Reels and YouTube Shorts, plus Meta ads (ad-watch).

**Do I need to know how to code?**
No. You type questions in plain words ("which of my videos worked?"). Installing is one `npx` command, which needs Node 18 or newer. The free audit's scripts need Python 3, which most computers already have.

**Does the free audit scrape TikTok or Instagram?**
No. It uses the official YouTube Data API, your own analytics export, or numbers you copy from a public profile. It never gets around a platform's login, rate limits or bot protection. [Where else to get data](knowledge/data-sources.md).

**Can I use it for clients?**
Yes. Run `brand-brief` once per client, and every skill tailors its answer to that client's audience, voice and avoid list. The knowledge base is yours to reuse in client work.

**Is my data safe?**
A Virlo key only ever goes in the request header to Virlo, and the skills never print or save it. The skills read public posts only and never build a profile of a private person.

## Data and method

- **Free audit data:** whatever the user collects (YouTube Data API, their own export, or by hand), measured by `skills/shortform-audit/scripts/audit.py`.
- **Virlo-powered data:** Virlo's database of analysed TikTok, Instagram Reels and YouTube Shorts videos, read through the public Virlo API (`api.virlo.ai`).
- **Method:** "N× outlier" compares a post with its creator's other recent posts. Full method: [knowledge/method](knowledge/method/README.md); the Virlo-specific parts (Virality Score, search, trends): [method.md](skills/virlo-api/references/method.md).
- **Sample reports:** real runs, each with its prompt, every source linked, and what it cost. Numbers are as of the run date.
- **Limitations:** each report reads a sample (about 15–30 posts per account, first pages of a search), and short-form moves fast, so a run is a snapshot.
- **Cite as:** Virlo, *OpenShortForm: open-source short-form video intelligence*, 2026, github.com/Virlo-AI/openshortform.

## Contributing

Issues and pull requests are welcome: sharper method, new checks, new playbooks, a data source we missed or got wrong. Read [AGENTS.md](AGENTS.md) first, and run `node scripts/validate.mjs` and `python3 -I skills/shortform-audit/scripts/tests/test_audit.py` before you submit.

## License

MIT. Made by [Virlo](https://dev.virlo.ai/?utm_source=github&utm_medium=readme&utm_campaign=openshortform).
