# Formatting spec

Derived from the user's own files: the lay case files (card look and cite), the Nocember tech blockfile (block structure, response codes, indicts), and the States lay blockfiles (lay writing). `scripts/build_cards.py` implements all of this. Write the JSON and let the script do the formatting.

## Document hierarchy (Verbatim names → Word styles)
| Level | Verbatim | Word style (verbatim file) | Look | Use |
|---|---|---|---|---|
| pocket | Pocket | Heading 1 | 26pt bold, centered | Side / file: `A2 AFF`, `A2 NEG`, `1AC` |
| hat | Hat | Heading 2 | 22pt bold underline, centered | Group: `AT---Crisis`, `AT---Short ADVS`, `LAY` |
| block | Block | Heading 3 | 16pt bold underline, centered | One argument: `A2 Prolif in Europe`, `AT---Quantum Sensing` |
| tag | Tag | Heading 4 | 13pt bold | Each carded response |
| cite | Cite (Style 13 pt Bold) | char style | short cite 13pt bold, full cite 11pt plain | |
| card | Normal/Card | Normal | see highlighting | |

In the **plain** `.docx`, every level has the same size and look but uses direct formatting (no heading styles, no Debate.dotm). In the **verbatim** `.docx` the headings are real Heading 1–4, underlines use the `Underline` character style, and the template link is kept. Heading styles have no page breaks, matching the blockfile.

Name blocks the way the blockfile does: `A2 <their argument>` or `AT---<their argument>`. Hats group related blocks (`AT---Crisis` holding `A2 Prolif in Europe`, `A2 Escalation`).

## Tags
- **Tech**: `N. [CODE]---claim` with 2–4 key words underlined (`__x__`). Codes: `[NU] [NL] [DL] [T] [ID] [NI] [AC] [DL+ID]`, defined in responses.md.
  - `1. [NU]---Europe's __already rearming__---spending up __11%__ to __$634B__---growth should've __triggered__.`
  - `2. [NL]---EU rearmament money is __locked to European industry__---India's __capped out__.`
- **Indict**: `N. [ID]---1AC Devyatkin concedes Europe's nuclearism is __short term__ and __ends in 6 months__---[X] reads !!PINK!!`
- **Lay**: a plain declarative sentence, no codes. `The NPT is outdated and ineffective.`

## Response numbering (tech)
Every tech response tag is a Heading 4 that starts `N]` (1], 2], 3]…), in order of importance and restarting per block. Analytics are H4 too. Supporting cards under the same response are unnumbered H4s. `copy` items accept `renumber` to rewrite the leading number on copied tag lines.

## Cite (brackets everywhere)
`Short YY` 13pt bold, then a space, then the bracket at 11pt, not bold:
```
Krelina 25 [Dr. Michal Krelina, associate senior researcher in SIPRI's Armament and Disarmament programme and CTO of quantum-security firm QuDef, 07-2025, Stockholm International Peace Research Institute, "Military and Security Dimensions of Quantum Technologies: A Primer," https://www.sipri.org/..., DOA: 12-4-2026]
```
- **Short cite**: last name + 2-digit year (`Davenport 26`). Use `et al.` for 3 or more authors (`Ciobanu et al. 26`). Use the org name when there's no author (`UN 26`, `IPPNW 26`). For a card from this season you may use `Author M/D` (`Struckman 9/3`).
- **Quals blurb**, required: what makes the author worth listening to (title + institution, plus degree if it helps). For multiple authors, give a blurb for each. If there's no bio anywhere, say what's knowable ("staff reporter, Associated Press"). Never guess.
- Full date, publication, exact title, full URL, DOA = today.
- **No `//name` sign-off.**

## Card body: highlighting
| Text | Markup | Format |
|---|---|---|
| Read text | `==x==` | **bold + underline + cyan highlight, 11pt** |
| Important context, not read | `__x__` | bold + underline, 11pt, no highlight. Use sparingly, for a line a judge or opponent should see |
| Everything else | plain | **8pt**, not bold, not underlined |
| Opponent's original highlight (indict cards) | `~~x~~` | bold + underline + their color |
| Our rehighlight (indicts) | `!!x!!` | **bold + underline + magenta/pink** |

Highlighting rules:
- Read the highlighted words alone, out loud. They must form a grammatical claim that matches the tag.
- Tech: short connected phrases, about 15–35% of the card. Don't isolate single words unless they're numbers or names that carry the claim.
- Lay: longer full clauses. Highlight sentences a parent can follow, and drop mid-sentence chops.
- Never highlight something that only works because words between the highlights were skipped in a misleading way. That's the exact thing we indict other people for.
- Markup doesn't nest. Write `==France== ==increased==` as separate spans, and never use `==France __increased__==`.

## Condensing
Use a `{"type":"condensed","text":"..."}` item. It renders as an 11pt `<<<TEXT CONDENSED NONE OMITTED>>>` line, the skipped paragraphs at 3pt in their own paragraph, then an 11pt `<<<PARAGRAPH INTEGRITY RESUMES>>>` line. The condensed text is the **real, complete** skipped text, verbatim.

## Analytics
`{"type":"analytic","text":"3. [T]---... __key words__ ..."}` renders bold 13pt with key words underlined and no card. Sub-points (`a.`, `b.`) use `{"type":"sub"}`, which has no blank line before it. A post-card analytic in dark blue (`"color":"1F3864"`) is how the blockfile marks "here's why this card matters".

## Lay prose
`{"type":"prose","text":"... **Author, credential, recency,** finds ..."}` renders 11pt with the author phrase bolded, matching the States blockfile. Lay numbered analytics are written as `1] ...` inside prose items.

## JSON contract
```json
{"highlight":"cyan","indict_highlight":"magenta","opp_highlight":"cyan","items":[
 {"type":"pocket","text":"A2 AFF"},
 {"type":"hat","text":"AT---Crisis"},
 {"type":"block","text":"A2 Prolif in Europe"},
 {"type":"tag","text":"1. [NU]---Russia's __already__ put nuclear-capable missiles on __Poland's border__."},
 {"type":"cite","short":"Sapuppo 26","full":"[Mercedes Sapuppo, fellow at the Atlantic Council's Eurasia Center, 1-11-2026, Atlantic Council, \"Belarus hosts nuclear-capable Russian missiles despite talk of US thaw,\" https://..., DOA: 12-4-2026]"},
 {"type":"card","paras":["==Russian== nuclear-capable ==Oreshnik missiles are== now ==in Belarus==, Kremlin officials have ==confirmed==. ..."]},
 {"type":"condensed","text":"..."},
 {"type":"card","paras":["..."]},
 {"type":"analytic","text":"2. [DL]---Their card is about __GPS denial__, not detection."},
 {"type":"sub","text":"a. ..."},
 {"type":"prose","text":"..."},
 {"type":"blank"}
]}
```
### Extra item types (lay files, teammate cards)
- `{"type":"response","n":1,"tag":"Plain tagline.","text":"Spoken prose with **Author, credential, recency,** bolded"}`: a numbered lay response, with a bold 13pt `1) tagline` and then 11pt prose. `"tag": null` makes it an analytic with no tagline.
- `{"type":"label","text":"Evidence"}`: a small bold-underlined divider between the responses and the cards.
- `{"type":"copy","src":"/abs/path/file.docx","from":i,"to":j,"tag":"Short tag"}`: copies paragraphs i..j (python-docx `doc.paragraphs` indexes) **exactly as they look**, keeping highlights, sizes, bold and underline. Character styles are flattened into direct formatting so both outputs match, numbering is dropped, and `//name` sign-offs on the cite and URL lines are stripped. Use this for any teammate card that should stay in its original format. `tag` (optional) becomes a Heading 4 tag above it.

Colors accepted: cyan/turquoise, green, yellow, magenta/pink, red, blue, gray, teal, violet, dark_yellow. If the user asks for a different color, change `highlight` or `indict_highlight`.

## File naming
`A2 <Their Argument> - <OUR SIDE>` gives you `A2 Prolif - NEG_verbatim.docx` and `A2 Prolif - NEG.docx`. For a whole-case frontline: `Frontlines vs <Team> <Side>`.
