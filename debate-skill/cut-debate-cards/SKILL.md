---
name: cut-debate-cards
description: Use for any PF debate prep, tech or lay. Covers cutting or recutting cards, finding evidence, writing blocks, frontlines and A2 responses to an opponent's case, indicts and rehighlights, analytics, lay overviews, weighing and metaweighing, and progressive (theory, K, framing) prep. Always delivers a Verbatim .docx plus a plain .docx.
---

# Cutting debate cards + writing responses (PF, tech and lay)

Three modes. Pick from the request and say which one you're running in one line.
- **TECH**: carded responses + snappy analytics, NU/NL/T codes, cyan cards. Default when they attach a case and say "give me responses".
- **LAY**: same research rigor, but the output is persuasive prose a parent judge enjoys hearing. Use it when they say lay, parent judge, or traditional.
- **INDICT**: find the problems inside the opponent's own cards and rehighlight them in pink. Can run alone, and it also runs inside TECH and LAY when the case is attached.
- **WEIGHING** (tech only): comparative weighing plus metaweighing for the back half (2nd rebuttal, summary, final focus). Follow `references/weighing.md`.
- **PROGRESSIVE** (tech, non-topical, only when requested): theory shells, Ks, framing, judge instruction, and layer and standards metaweighing. Follow `references/progressive.md`. "LARP" in their files means ordinary substance (topical) debate, which is the default.

Card cutting, indicts, analytics and the docx output are the same in every mode. In lay files, the parent judge almost never reads the cards, so put the effort into the spoken responses. Keep existing card highlights unless asked.

Every request ends with **two files** built by `scripts/build_cards.py` from one JSON spec: `<Name>_verbatim.docx` (Verbatim styles, so nav pane, F-keys and send-to-speech work) and `<Name>.docx` (same look with plain formatting). Never hand-format a docx, and never deliver only one of the two.

Scripts need `python-docx` (`pip install python-docx`; add `--break-system-packages` if pip refuses). To render a check, use LibreOffice (`soffice`) if it's present.

Read these when the step calls for them:
- `references/formatting.md`: exact card/cite/highlight spec and the JSON contract. Read it **before writing any spec**.
- `references/responses.md`: response taxonomy (NU, NL, DL, T, ID, AC, NI, weighing), how to balance them, how to write analytics.
- `references/lay-style.md`: how lay blocks read and sound, with full model blocks.
- `references/research.md`: where to find free full-text evidence, how to get it verbatim, and the subagent prompts.
- `references/topics.md`: current resolution by month, plus topic notes.
- `references/weighing.md`: weighing mechanisms, metaweighing, when to weigh, answering their weighing (built from the user's weighing masterfiles).
- `references/progressive.md`: theory, Ks, framing, judge instruction, layer weighing in PF.

## Step 0: settle the job (fast)
1. **Topic**: get today's date (use a clock tool if one exists) and look up the month in `references/topics.md`. If the attached case is clearly on a different topic, the case wins.
2. **Side + target**: which case or argument they are answering. Work out the side from the case if they didn't say it.
3. **Colors**: our read text is **cyan** and indict rehighlights are **magenta (pink)**. Ask once, in one short line alongside your first results ("Cyan + pink as usual, or a different color?"), and don't block on it. If nobody is around, use the defaults.
4. **Weighing check** (tech): if the request is for back-half material (2nd rebuttal, summary, FF, "what do we collapse on"), or the responses leave a clean weighing opening, ask in one line: "Want weighing too? Which argument are you collapsing on, and do you know what they're going for?" Every weighing request needs **both cases** (ask for whichever is missing) and **our collapse**. If their collapse is unknown, weigh our collapse against **every** opponent argument. In lay mode, weighing is folded into the prose ("even if both are true, ours matters more because...") and doesn't use the tech mechanisms.
5. If they gave a URL or a source, cut **that** source first. Only research when nothing was provided or the source doesn't support the claim.

## Step 1: understand the opponent's case before answering it
Run `python3 scripts/read_case.py CASE.docx`. It gives you every tag, cite, **what they actually read** (the highlighted text), tiny or condensed text, and flags (ellipses, brackets, missing URL or quals).

Then write a private **case map**, one line per contention: `uniqueness → link → internal link(s) → impact`, plus which card carries each step. For each step, note:
- the claim the tag makes vs. what the highlighted text actually proves (power-tagging is free offense)
- the weakest step in the chain, which is where responses go
- their own cards that contradict each other, or contradict their other contention

You can't answer an argument you can't restate. If you can't explain the link chain in two sentences, read the full card text again.

## Step 1b: counter-uniqueness first
Every block opens with counter-uniqueness evidence from the last 2 weeks (definition and rules in `references/learnings.md`). If the existing uniqueness card is newer than anything you find, move it to first. Put a status list at the top of the doc.

## Step 2: choose the responses
Use `references/responses.md`. The default mix for one contention in TECH:
- **1–2 offensive** responses (a link turn *or* an impact turn, never both on the same link)
- **2–3 defensive** responses (NL/DL, NU, ID, NI/mitigation), each hitting a **different** step of the chain
- **1 weighing/analytic** line (prefer-our-evidence, timeframe, probability)

Put the strongest first and number them. Check that the responses don't contradict each other (NU + link turn on the same link is the classic mistake). Each response becomes either a **carded response** (tag + cite + card) or an **analytic** (no card). Use analytics for logic, empirics everyone knows, and their own concessions. Use cards for facts, numbers, and expert causal claims.

## Step 3: research (parallel, Sonnet subagents)
Follow `references/research.md`. Spawn one subagent per carded response on **model: sonnet**, all in one message so they run in parallel. Each one finds 1–2 free, full-text sources, saves the **verbatim full text** to `sources/<ShortCite>.txt`, and returns the cite data and author quals. You cut from the saved files, not from summaries. Never cut from a search snippet or from memory. If nothing supports the claim, say so and turn that response into an analytic. Never stretch a tag to fit.

## Step 4: cut the cards (the rules from the original skill, kept)
- Quote the article's words **exactly**. No paraphrasing, fixing, or adding. Use `<<<TEXT CONDENSED NONE OMITTED>>>` for long gaps, never `...`.
- **Card length**: the warrant plus enough context that nobody can call it clipped. Typically 3–6 paragraphs: about 1–2 above the warrant and 1–2 below, or as many as the user asks for. Condense long stretches in between.
- **Tag**: an argument, not a summary. It claims exactly what the highlighted text proves. Tech: `N. [CODE]---claim with __key words__ underlined.` Lay: a plain sentence.
- **Cite**: `Short YY [Full name(s), quals blurb, M-D-YYYY, Publication, "Title", URL, DOA: M-D-YYYY]`. The quals blurb says who the author is and what they do. Look it up and never guess it. No `//name` sign-off.
- **Highlight**: read text is bold + underline + cyan at 11pt. It must read as grammatical English when read aloud. Tech can be choppy but connected; lay should be full clauses. Important unread context is bold + underline at 11pt with no highlight, used sparingly. Everything else is 8pt.
Exact sizes and examples are in `references/formatting.md`.

## Step 5: indicts (parallel)
For each opponent card worth attacking, spawn one Sonnet subagent (prompt in `references/research.md`). It fetches the **full source** from the cite URL, runs `scripts/diff_card.py card.txt source.txt`, and reports:
- words deleted inside sentences (clipping)
- passages skipped mid-card
- qualifiers or "however" lines right before or after the card
- lines that say the opposite of their tag
- the author's actual quals and date, plus any conflict of interest
- whether the tag overclaims what's highlighted
- whether their own other cards contradict this one

Then build the indict:
1. Paste their card (`read_case.py --json`, which keeps their highlights as `~~x~~` in their color).
2. Restore any text they cut from the source, and mark it.
3. Rehighlight the damning lines with `!!x!!` (pink, bold, underline).
4. Tag it like `N. [ID]---1AC Devyatkin concedes ... __key words__ --- !!PINK!! = our rehighlight`.
5. Follow it with an analytic explaining why this kills their link.
If the source is gone or paywalled, say so. That is itself an analytic ("their card has no accessible source").

## Step 6: analytics
Snappy: claim + because + so-what, usually one or two sentences and 25 words or fewer each. No throat-clearing, and only re-explain if the original is a mouthful. Model them on `references/responses.md` §Analytics.

LAY analytics follow `references/lay-style.md`. Offer an optional **lay narrative overview** whenever the response set is for a lay round.

## Step 6b: weighing and progressive layers (when in scope)
- **Weighing**: per matchup (our collapse vs. each of their arguments), write numbered weighing analytics using the mechanisms in `references/weighing.md`, plus **metaweighing** lines explaining why our mechanism comes first, plus answers to the weighing they're likely to read. Card it when the weighing makes a factual claim (probability, timeframe). Lay it out like the user's weighing masterfiles: a `pocket` named `Weighing`, then one `hat` per matchup or mechanism (`Our Collapse > Their C2`, `Probability > Magnitude`, `A2 Try or Die`), then numbered `analytic` items. Add a 3-line "Shorter version" for time-pressed speeches. New weighing belongs in 2nd rebuttal or summary, never first appearing in FF.
- **Progressive**: ask which layer they're running or answering (theory, K, framework) and what the judge's paradigm says. Output follows `references/progressive.md`: shell or K text, blocks to the common responses, framing and judge-instruction lines, and metaweighing between standards, voters and layers. Evidence-based parts (K links, alt solvency, framing cards) are cut by the normal rules.

## Step 7: build, check, deliver
1. Write the JSON spec per `references/formatting.md`: pocket/hat/block headings, `A2 <their argument>` blocks, numbered responses.
2. `python3 scripts/build_cards.py spec.json "A2 <Argument> - <AFF|NEG>"`. Fix every WARN it prints.
3. Check: convert to PDF (`soffice --headless --convert-to pdf`), view page 1, and confirm cyan/pink highlights, 8pt unread text, and cites present.
4. Deliver both files (send them, or write them to the user's folder if one is connected). Reply with: the response list in one line each (`1. [NU] ...`), anything you couldn't card and why, and sources.

## Converting or merging existing files (e.g. tech blockfile + round docs → lay blockfile)
1. `python3 scripts/index_doc.py FILE.docx T out.idx` for each source. This gives one line per paragraph with its kind and the highlighted READ text, and its numbers are the `copy` indexes.
2. Split the sources into argument groups, sized at about 30–60 KB of index each. Give each group to a parallel Sonnet writer with a brief. The writer returns JSON blocks: `{"block","speaker_note","responses":[{"tag","text"}],"cards":[{"tag","src","from","to"}]}`. Writers merge overlapping answers, order them best first, and keep good existing rhetoric verbatim.
3. Assemble into `pocket` / `hat` / `block` / `response` / `label` / `copy` items, then build both files. Cards stay exactly as their authors cut them unless the user asks for a recut.
4. **Coverage check before delivering**: every highlighted paragraph in the sources must land in some `copy` range, or be an exact duplicate of one that does. List anything deliberately left out (K material, placeholders) in the reply.
5. Check for side mix-ups: a "2NC" section in someone's round doc can actually be AFF material. Read the cards before filing them.

## Getting better over time (self-improving)
- Read `references/learnings.md` at the start of any conversion, merge or bulk job.
- While working, keep a private list of **candidate learnings**. These are:
  - corrections the user makes ("keep the tags the same")
  - debate insights or norms the user teaches
  - formatting preferences
  - research sources or methods that worked or failed
  - mistakes caught in audits
- At a natural stopping point (the round is over, the file is delivered, or the user says they're done), ask **once**, in a short list: "Want me to add these to the skill?" Never interrupt mid-round for this.
- Only on a yes: turn each approved item into a one-line dated rule.
  - SKILL.md-only changes: propose them with the skill-proposal tool.
  - Changes to references or scripts (including appending to `references/learnings.md`): send a repackaged `.skill` of the whole folder.
- Never change the skill silently. If the user declines, don't ask again about the same items in that conversation.

## Hard rules
- Never fabricate evidence, quotes, quals, dates, or URLs. A missing card is an analytic, not an invention.
- Never quote a source you haven't read in full text.
- Tags never claim more than the highlighted words prove.
- Cards already in a teammate's file stay in their original format, **including their tag text and highlight colors**. Copy them with `copy` items and verify with `scripts/audit_copy.py`. This format applies only to cards you cut or recut.
- When asked whether cards can be trusted, answer with the audit numbers, not reassurance.
