# Learnings log

Lessons from real use. Read this before converting or merging files. Append new entries **only after the user approves them** (see SKILL.md §Getting better over time).

- 2026-12-04: **Card tags stay verbatim.** When cards are copied from a teammate's file, their tag line is copied exactly, apostrophes and quotation marks included. Only strip a leading position number ("1.", "3]", "[2]") when blocks are reordered. Never shorten or "clean up" a tag. A writer brief that says "short tags" must also say "unless one exists". Only write a new tag when the source has none, and say how many you wrote.
- 2026-12-04: **Never let the model retype card text.** Copy paragraphs as XML (`copy` items), then run `scripts/audit_copy.py`. Report the result: paragraphs checked, mismatches (must be 0), and highlight-color totals before and after (must match).
- 2026-12-04: Highlight colors in teammate files are mixed (green, cyan, yellow, magenta). Keep them as they are unless the user asks for a recolor.
- 2026-12-04: Card text is sometimes mis-styled as Heading 2 in teammate files. When copying, don't inherit heading fonts.
- 2026-12-04: A section labeled "2NC" in a friend's round doc held AFF frontline material. Check whose side the cards help before filing them.
- 2026-12-04: WebFetch summarizes and refuses to return full articles verbatim. Get card text through curl on the user's machine, or through the browser plus JS paragraph extraction.
- 2026-12-04: Lay files: parent judges almost never read the cards, so put the effort into the spoken responses and leave the cards alone.
- 2026-12-04: To reorganize a messy blockfile, work from the headers only. Map each section's paragraph range into Pocket/Hat/Block, copy the ranges verbatim, turn the source's tag lines into Heading 4 in the verbatim version, then run the audit. No need to read the cards.
