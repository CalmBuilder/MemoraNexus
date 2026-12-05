---
title: "Historical upstream milestone: 40,000 stars"
authors: [benfrank241]
slug: "2026/09/28/memoranexus-40k-stars"
date: 2026-09-28T16:00
tags: [memoranexus, agent-memory, open-source, milestone, community]
description: "An archival account of the upstream project's reported 40,000-star milestone and community statistics; these are not MemoraNexus figures."
image: /img/blog/memoranexus-40k-stars-brand.png
hide_table_of_contents: true
---

> **Historical upstream material:** This article was adapted from the upstream project. All figures and references to the original authors' work describe the upstream project; they are not MemoraNexus statistics or verified claims about this deployment.

![The upstream project historically reached 40,000 GitHub stars](/img/blog/memoranexus-40k-stars-brand.svg)

The upstream project reported **40,000 stars on GitHub** in September 2026.

Its authors had published a [20,000-star history](/blog/2026/08/14/memoranexus-20k-stars) covering the earlier releases. The first 20,000 took about ten months.

The second 20,000 took 45 days.

The figures and release history below are preserved for reference and have not been measured for MemoraNexus.

<!-- truncate -->

> The historical upstream video has been removed; a new MemoraNexus demonstration is pending re-recording and feature availability verification.

## Where things stand

| | |
|---|---|
| Stars | **40,000** |
| Forks | 5,280 |
| Contributors | 263 |
| Merged pull requests | 2,691 |
| Releases | 70 |
| Age | 333 days |
| License | MIT |

That works out to a release every 4.8 days, and roughly eight merged pull requests a day, sustained for eleven months.

## The one we actually watch

Stars are a bookmark. They cost nothing and they tell you someone saw you once.

The original article highlighted **5,280 forks, or about 13% of stars**, as a measure of the upstream project's engagement.

It reported 263 upstream contributors with merged commits; this is not a count of MemoraNexus contributors.

![The upstream article's historical contributor illustration](/img/blog/memoranexus-40k-contributors.jpg)

## What landed in those 45 days

The doubling happened to overlap with the busiest stretch of shipping we have had. Since the 20,000 post: **24 releases**, 678 merged pull requests, and four core versions.

- **[0.9.1](/blog/2026/08/14/version-0-9-1)** gave reflect the current date and made transfers portable.
- **[0.9.2](/blog/2026/08/24/version-0-9-2)** put the knowledge base on MCP, added explicit time windows to recall, and flattened the retain memory ceiling.
- **[0.10.0](/blog/2026/09/14/version-0-10-0)** made images and files first-class memory, added a prompt preview so you can see exactly what an operation would send, and rebuilt the request path.
- **[0.10.1](/blog/2026/09/21/version-0-10-1)** added the [Jev reranker](/blog/2026/09/24/adding-jev-reranker-what-we-learned) and made a [bank something you can pick up and move](/blog/2026/09/22/move-a-memory-bank).

The integrations moved faster than the core did, which is usually the sign that people are actually wiring this into things.

## Thank you

To everyone who filed an issue with a real reproduction, sent a pull request, argued with a design decision in a thread, or wrote up their own migration so the next person had something to read: thank you. Several of the sharper things in the last two releases exist because someone outside the team pointed at something and said *this is wrong*.

The current MemoraNexus project is maintained in its own [repository](https://github.com/CalmBuilder/MemoraNexus).

## What's next

No roadmap promises. The honest version is that the work we are most interested in right now is the unglamorous half: making recall cheaper, making what the system believes easier to inspect, and making it harder to end up with a bank full of things you did not mean to keep.

If you are running MemoraNexus and something about it annoys you, that is the most useful thing you can tell us.

## Learn more

- [Historical upstream 20,000-star release timeline](/blog/2026/08/14/memoranexus-20k-stars)
- [What MemoraNexus Learned This Summer](/blog/2026/09/18/what-memoranexus-learned-this-summer) for the capability arc rather than the version list
- [The repository](https://github.com/CalmBuilder/MemoraNexus)
