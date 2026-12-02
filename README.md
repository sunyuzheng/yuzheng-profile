# Yuzheng Sun / 立正

Public profile and context library for Yuzheng Sun (孙煜征), whose current personal brand is 立正. 课代表立正 remains the established name of his channels, podcast, historical public content, and an important search alias.

This repository is a source kit, not a style guide or publicity review system. It keeps the durable story, current facts, working theses, reusable bios, evidence, cases, and dated judgments in one place so a writer, collaborator, or AI can retrieve what Yuzheng may not remember, connect material across time, and assemble the strongest useful introduction for a specific audience.

> **The shared belief**
>
> **MAKE WHAT LASTS.**
>
> **做点真东西。**

This is both Yuzheng's public theme and Superlinear's core brand command. The English line names the time horizon: make work that keeps creating value. The Chinese line names the first move: take judgment out of your head and make something reality can use, test, reject, improve, or keep choosing. `真东西` is not a claim the maker awards themself; it is something concrete enough for the world to answer. `点` lowers the threshold for beginning without lowering reality's standard. `学点真本事，做点真东西` is Yuzheng's personal thread: develop capability that survives beyond a credential or title, then make work that survives beyond the internal system that scores it. It can serve as his social signature without becoming a second brand command. `做出你的代表作` remains the expanded long-term aspiration.

The two public lines are coordinated expressions, not translations that automatically replace one another. **`MAKE WHAT LASTS.` remains the fixed English mother command.** `做点真东西。` is the current Chinese expression chosen for Chinese rhythm, memorability, and action. A revision to the Chinese line must never be inferred as a revision to the English line; either language changes only through an explicit decision for that language.

Yuzheng is the author, practitioner, and public representative of that belief. Superlinear is both his defining work in progress and the institution he is building to help other people make work that can define and represent them. AI is where much of this work happens today; the belief is larger than AI.

## Public Source-Kit Map

| Need | Read |
|---|---|
| Get the short version before important work | [CONTEXT.md](CONTEXT.md) |
| Understand who Yuzheng is and how the career story connects | [PROFILE.md](PROFILE.md) |
| Understand the durable belief and intellectual foundations behind the work | [THESIS.md](THESIS.md) |
| Inspect time-sensitive AI and business hypotheses separately | [DATED_VIEWS.md](DATED_VIEWS.md) |
| See how content, products, community, enterprise work, books, and tools fit together | [ECOSYSTEM.md](ECOSYSTEM.md) |
| Use a ready Chinese or English introduction | [BIOS.md](BIOS.md) |
| Verify a claim, quote, date, or link | [EVIDENCE.md](EVIDENCE.md) |
| Load current facts programmatically | [facts.json](facts.json) |
| Find reusable first-party career and operating visuals | [Career Compounding asset pack](assets/career-compounding/INDEX.md) |

For public-facing and collaborator work, start with `CONTEXT.md`, then load the smallest set of task-specific files needed to answer the actual question. One additional file is often enough; work that crosses claim types or owners may need more. Do not load every file by default. Yuzheng's internal master map lives in the private strategy repository.

## The Short Version

Yuzheng has a PhD in Economics from Cornell and has worked as an economist, data scientist, product and AI leader, founder, educator, author, and community builder across the United States and China. His path includes Amazon, Meta, Tencent IEG, and Statsig, followed by Superlinear Academy, the parent institution through which he now builds a free community, AI Builders, Stay Superlinear, enterprise work, books, public conversations, and public tools.

The throughline is not a list of jobs. It is the attempt to make work that lasts: let explicit world models and tacit, result-answerable craft continually correct one another; internalize enough conviction to act without becoming immune to evidence; and remain responsible for the standards and consequences of the work while reality tests it and time reveals what continues to matter.

That intellectual spine connects his work in causal reasoning, product analytics, experimentation, AI-native building, teaching, enterprise transformation, community design, public communication, and the systems he uses to preserve what he learns. The library makes several kinds of signal available—reach, dated public judgments, work inside serious organizations, learner and member projects, substantive conversations, and systems that continue to produce results—so each surface can show how the belief has been practiced rather than merely repeat the words.

## How To Use This Repository

- Start with the audience, decision, and format. Retrieve the facts, scenes, people, predictions, cases, and language that could matter, including connections the user may not remember.
- Treat the material as evidence and building blocks, not mandatory wording or a checklist that every piece must satisfy.
- Develop strong framing options. A company may care about operating experience; a technical audience may care about dated AI judgments; a learner may care about projects and outcomes. When several framings are plausible, show the trade-offs instead of enforcing one house style.
- Keep canonical career records precise while adapting expression to the surface. Formal profiles and structured data usually use official titles and chronology; social profiles, headlines, spoken introductions, and short bios may use conventional shorthand when it does not materially mislead.
- Only material labeled verbatim, or high-risk wording such as promises, disputes, legal or safety claims, normally needs word-for-word matching. Ordinary media quotations can clean up fillers, repetition, obvious grammatical slips, or translate when meaning and tone remain faithful. Mark material edits; use unquoted paraphrase for substantive rewriting, and never invent a view or endorsement.
- These are defaults for owned media. When an external publisher or collaborator has a known house style or approval process, adapt to it unless that would create a material falsehood.
- Treat evidence strength as relative to the question. A single case is often excellent for showing possibility, mechanism, character, or a concrete result; aggregates, ratings, titles, and relationships can add scale, context, or confidence.
- Prefer a coherent scene or result over a pile of titles when that makes the story travel better; use the credential stack directly when the format calls for fast authority.
- `400K+` is a useful shorthand for an established cross-platform audience. Retrieve platform, engagement, guest, enterprise, or builder evidence when the audience question needs more resolution.
- Keep `as_of` dates in the ledger. Repeat them in public copy when freshness or comparison is part of the claim, not as a mechanical requirement on every headline or spoken introduction.
- Preserve uncertainty. A working thesis can evolve without rewriting the durable biography.

## Source Hierarchy

1. `facts.json` and `EVIDENCE.md` govern typed public records, factual claims, dates, titles, changing numbers, and their boundaries. `facts.json` also contains clearly separated dated judgments and third-party quotations; those are not facts merely because they are machine-readable.
2. `CONTEXT.md` is the short starting context for important work.
3. `PROFILE.md` governs the coherent narrative; `THESIS.md` owns the durable belief, intellectual foundations, and supporting principles; `DATED_VIEWS.md` keeps time-sensitive hypotheses separate.
4. `ECOSYSTEM.md` governs the relationship between the parts.
5. `BIOS.md` starts with how to choose an introduction for an audience, then gives ready-to-use copy and the owner-approved precedents. It is generated from `bios/template.md`, `bios/PRECEDENTS.md`, and `facts.json`; edit those, not `BIOS.md`.
6. The public website at [lizheng.ai](https://www.lizheng.ai/) is the current presentation layer.

## Maintenance

- **Changing numbers update themselves.** `tools/refresh_metrics.py` reads three public sources every day (community members from the community map data, project posts from the project wall data, guests from the Open Context catalog) and writes `facts.json` when the rounded public wording changes or the stored date is a week old. The GitHub workflow `refresh-profile.yml` runs it and rebuilds `BIOS.md`. Metrics without a public source (followers, paying learners, Maven) are listed by the script when they have not been checked for 120 days.
- **Bios are built, not hand-copied.** `python3 tools/build_bios.py` renders `BIOS.md`; `--check` fails when `BIOS.md` is stale or when the template types a changing number by hand.
- **Precedents grow from real use.** When Yuzheng approves or corrects how he is introduced somewhere, add a dated entry to `bios/PRECEDENTS.md` (the local nightly review proposes these from his conversations; he approves them). Precedents set a floor for similar surfaces; they are not templates.
- **Public pages are checked weekly.** `python3 tools/check_surfaces.py` lists numbers on lizheng.ai, ai-builders.com, staysuperlinear.com and this repository's narrative files that no longer match `facts.json`, plus retired wording. It only reports.

When a role or a non-automated number changes, update the smallest relevant fact, its `as_of` date, and the supporting evidence. Git history serves as the changelog; this repository intentionally avoids a large governance layer.
