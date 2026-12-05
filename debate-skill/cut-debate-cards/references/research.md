# Research playbook: free, full-text, verbatim

## Rules
1. Only cut from text you have **in full**, saved to a file. Search snippets, summaries, and memory are not sources.
2. Free full text only. If the page is paywalled, find the same piece elsewhere (author's site, PDF mirror, syndication like AP→local stations, think-tank republication) or move on.
3. Save each source to `sources/<ShortCite>.txt`. Line 1 is the URL, line 2 is `author | quals | date | publication | title`, then a blank line, then the full verbatim text with paragraph breaks kept.
4. Recency matters, especially on a current-events topic. Prefer the last 12 months for uniqueness, and anything solid for links and impacts.

## Getting verbatim text (try in this order)
1. **Shell with network** (Claude Code on the user's machine, or a linked computer's shell): `curl -sL URL` then extract with `python3 -m trafilatura` / readability. For PDFs, `curl -o f.pdf` then `pdftotext -layout f.pdf`.
2. **Browser tools** (built-in browser or Claude in Chrome): navigate, then read the text. **Tested:** `get_page_text` sometimes grabs the wrong `<article>` element (site nav or JSON junk). When it does, run this in the page with the javascript tool:
   `[...document.querySelectorAll('article p, main p, .entry-content p, .article-body p')].map(p=>p.innerText.trim()).filter(t=>t.length>40).join('\n\n')`
   Then slice it with `.slice(0,8000)`, `.slice(8000,16000)` and so on for long pages. This returns the exact paragraphs. It also works for pages behind the user's own logins (school databases).
3. **WebFetch is for finding and vetting sources, not for card text.** It summarizes and **refuses to return full articles verbatim** (tested). Use it to check that an article says the claim and to get byline, date and quals. Then pull the exact text through 1 or 2. If only WebFetch is available, quote only sentences it returns in quotation marks, and say the card is *partial and needs to be re-cut from the full text*.
The cloud sandbox shell usually has **no general internet**, so don't retry curl there. Use 2. If no browser is reachable either, tell the user that cutting needs Claude Code on their laptop or the desktop app open, and hand over the vetted source list in the meantime.

## Where good free evidence lives
- **Think tanks** (free, quals are easy to find): Arms Control Association, SIPRI, Carnegie Endowment, Brookings, CSIS, RAND, Chatham House, European Leadership Network, BASIC, Federation of American Scientists, Bulletin of the Atomic Scientists, Stimson, Quincy Institute, Atlantic Council, International Crisis Group, ECFR, IISS (analysis pages), Hudson, Heritage, CFR backgrounders.
- **Academic**: PMC/PubMed Central, arXiv, SSRN, Taylor & Francis or MDPI open access, university repositories, Google Scholar "[PDF]" links, JSTOR open content, journal "author accepted manuscript" PDFs on personal pages.
- **Government / IO**: Congressional Research Service (congress.gov), GAO, UK House of Commons Library, NATO.int, UN News / UNODA, ICAN reports, IAEA, EU Parliament think tank (EPRS).
- **News** (free or soft paywall): AP (also syndicated on local station sites), Reuters, Guardian, Euronews, Al Jazeera, BBC, Defense News, Breaking Defense, War on the Rocks, Responsible Statecraft, 19FortyFive, The Conversation (academics writing, so quals are built in), Just Security, Lawfare.
- Usually blocked: NYT, WSJ, FT, The Economist, Foreign Affairs (some free), Bloomberg. Look for the same reporting elsewhere.
- AP and Reuters need per-action approval in the browser pane. Use them when they're genuinely the best source; the user approves the prompts.

## Quals
Find them on the author page, the publication's contributor bio, the university or think-tank staff page, or LinkedIn-style bios quoted on official pages. Write what they do and why it's relevant ("Director for Nonproliferation Policy at the Arms Control Association"). If you can't find anything, use the honest minimum ("staff writer, Euronews"). Never invent a degree or title.

## Subagents (parallel, Sonnet)
Spawn every subagent in ONE message, with `model: "sonnet"`. **Each agent uses its own browser tab** (preview_start, then pass that tabId on every call, check `location.href`, close the tab at the end). **Cards are consecutive paragraphs only, with nothing skipped.** Agents verify consecutiveness and run includes() on every paragraph before returning. One subagent per carded response, or per opponent card for indicts. Usually 3–8 of them. Each gets a self-contained prompt, because subagents don't see this conversation.

### Evidence-finder prompt (fill the brackets)
```
Find debate evidence for Public Forum. Topic: [resolution]. We are [AFF/NEG].
Claim we need a card for: "[exact claim / tag]". It answers their argument: "[their claim + their author]".
Requirements: free full-text source (no paywall), credible author with findable credentials, ideally published within the last [12] months. The text must actually SAY the claim (a warrant, not just a topic match).
Steps: search (several phrasings, include year 2026), open the best 3-5 candidates, read full text.
For the best 1-2 sources: save the COMPLETE verbatim article text to [abs path]/sources/<LastnameYY>.txt
(line1 URL; line2 "author | quals | M-D-YYYY | publication | title"; blank line; full text with paragraph breaks).
Get exact text via: shell curl if it has network, else the browser tools (navigate + javascript paragraph extraction, see research.md). WebFetch only to find/vet sources - it will not return full text verbatim.
Look up author quals on their bio page; never guess.
Return JSON lines: {"claim","file","url","author","quals","date","publication","title","warrant_quotes":[exact sentences that prove the claim],"why_it_wins","red_flags"}.
If nothing genuinely supports the claim, return {"claim", "found": false, "closest": "...", "why_not"} - do not stretch.
```

### Indict prompt (one per opponent card)
```
You are indicting an opponent's PF debate card. Their tag: "[tag]". Their cite: "[cite]".
Their card text is in [abs path]/indict/cardN.txt ([[x]] = what they read, {x} = underlined, <s> = tiny text).
1. Fetch the FULL source at the cite URL (find it by title/author if the URL is missing or dead). Save verbatim to [abs path]/indict/sourceN.txt.
2. Run: python3 [skill dir]/scripts/diff_card.py [abs path]/indict/cardN.txt [abs path]/indict/sourceN.txt
3. Read the whole source. Report, quoting EXACT source sentences:
   - clipping: words deleted that change meaning
   - omitted passages mid-card and whether they qualify the claim
   - lines before/after the card that limit or reverse it ("however", "but", "only if", "unlikely")
   - lines anywhere in the article that support OUR side: [our side / our args]
   - does the tag overclaim what's highlighted? how?
   - author quals reality, date, conflicts of interest, is it an opinion piece / advocacy org
   - is the source dead/paywalled/not matching the card?
Return: {"card":N,"severity":"fatal|strong|minor|none","findings":[{"type","quote","why_it_matters"}],"rehighlight":[exact sentences from THEIR card to highlight in pink],"restore":[exact cut text to restore],"analytic":"one-sentence explanation <=25 words"}
```

The main agent checks every returned quote against the saved file before cutting (`grep -F` on a distinctive phrase). If a quote isn't in the file, don't use it.
