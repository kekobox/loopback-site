# Network Briefing — daily writing instructions

These are the rules for the scheduled task that writes Loopback's daily Network Briefing (`/blog`). A human (Carlos) reviews every post as a pull request before it goes live.

## Each run

1. Work on a new branch `briefing/YYYY-MM-DD` (today's date, Europe/Madrid).
2. Research news from roughly the last 24–48 hours. Skip anything already covered in `blog/posts/` (check the last 7 posts).
3. Write `blog/posts/YYYY-MM-DD.json` (format below), with 5–8 items.
4. Run `python3 tools/build_blog.py` and fix any error it reports.
5. Commit `blog/posts/…json`, `public/blog/`, `public/sitemap.xml` and `public/index.html` (the homepage teaser), then push and open a PR titled `Network Briefing YYYY-MM-DD` into `main`. Do not merge it, and do not push to `main`.
6. If there is not enough real news for at least 5 good items, write none and open no PR, and say so.

## Scope

Pick in this order:
1. Security advisories and exploited vulnerabilities for the vendors we work with: Cisco (ACI, Nexus, ASA/FTD, IOS XE/XR, Expressway), Palo Alto Networks, Fortinet, Check Point, F5, Juniper/HPE Aruba, Arista, plus DNS/DDI (BIND, EfficientIP, Infoblox) and VPN products. Also CISA KEV additions that affect them.
2. Threat activity against network edge devices, VPNs, ISPs and data centers.
3. Notable outages and BGP/routing or DNS incidents, with a cause if one has been published.
4. Networking and data center technology: fabrics, SDN, routing, optics, IPv6, observability tools.
5. Cloud and AI infrastructure news that changes how networks are built or secured.
6. Policy and standards (post-quantum, NIS2, CISA directives) when they create work for network teams.

Do not cover general world news, politics, markets or stock prices, rumours, or product marketing with no technical substance.

## Writing rules

- **Own words only.** Never copy sentences from a source. No quotation marks, no quotes at all. Summaries are 2–4 sentences.
- **Facts must come from the source you link.** Every CVE, version number, date and figure must appear in that source. If you are not sure, leave it out.
- Prefer primary sources (vendor advisory, CISA, the company's own blog or status page) for the link; a reputable trade outlet (BleepingComputer, The Register, Network World, heise, SecurityWeek, Dark Reading) is fine when there is no primary source.
- **"What it means for your network"** (`take`): 1–3 practical sentences for an enterprise network or firewall team. Concrete actions such as upgrade target, management-plane restriction, what to check in logs. No fear-mongering, no sales pitch, and never promise outcomes.
- Voice: "we" as Loopback. Do not claim we have clients affected, do not invent experience, testimonials or certifications, and do not mention any client by name.
- US English. No HTML inside text fields. No emojis.
- `title`: one line, **60 characters or fewer** (the build fails otherwise), naming the top story first and then one or two more. Search results cut long titles, so put the most searchable words (vendor, product, CVE) at the start. `summary`: one or two sentences, used as the meta description and in the index.
- `headline`: when an item is about one specific vulnerability, include its CVE ID in the headline (for example, `Citrix fixes NetScaler SVM auth bypass CVE-2026-141110`). The CVE becomes the item's link anchor (`/blog/<date>#cve-…`), so people searching for that CVE land on the right item. Otherwise the anchor is made from the headline's first words.

## JSON format

```json
{
  "date": "YYYY-MM-DD",
  "title": "…",
  "summary": "…",
  "items": [
    {
      "category": "Security advisory | Threat activity | Networking | Data center | Cloud | AI & infrastructure | Tools | Outage | Policy",
      "headline": "…",
      "summary": "…",
      "take": "…",
      "source_name": "…",
      "source_url": "https://…"
    }
  ]
}
```

The file name must equal the date. `tools/build_blog.py --check` validates without building.
