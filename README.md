# PF-HEX-skill

A Claude skill for Public Forum debate prep, built by the HEX prep group. It cuts and recuts cards, writes responses and frontlines to an opponent's case, finds indicts, writes lay prose, and handles weighing, metaweighing, and progressive (theory, K, framing) prep. Every request produces two files: a Verbatim-styled `.docx` and a plain `.docx`.

## Contents

- `debate-skill/cut-debate-cards/SKILL.md`: the skill's instructions and workflow
- `debate-skill/cut-debate-cards/references/`: formatting spec, response taxonomy, lay style, research guide, topics, weighing, progressive
- `debate-skill/cut-debate-cards/scripts/`: Python helpers (`build_cards.py`, `read_case.py`, `audit_copy.py`, `diff_card.py`, `index_doc.py`)
- `debate-skill/cut-debate-cards/assets/template.docx`: the document template

## Install

Copy the `cut-debate-cards/` folder into your Claude skills directory (for Claude Code, `~/.claude/skills/`), or zip it and upload it as a skill in Claude.

The scripts need `python-docx`:

```
pip install python-docx
```
