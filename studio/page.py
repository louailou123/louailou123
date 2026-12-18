"""Writes the README.md of this profile from README.template.md and the list in tapes.py.

To change the pictures: pip install PySide6 numpy, then in this folder run
hero.py (opening; the subtitles are in SUBS), status.py (skills; GROUPS),
tapes.py (projects; TAPES), ending.py and page.py. Needs Windows for its fonts.
"""
import re
from pathlib import Path
from tapes import TAPES
root = Path(__file__).resolve().parent.parent
repo = {"agentico": "Agentico", "langgraph": "langGraph-tutorial", "mcp": "MCP_Server", "battle-royale": "some-designs-patterns-as-a-battle-royal-game", "petri": "Creation-et-visualisation-de-graphe-de-marquage-pour-les-reseaux-de-Petri", "school": "School_Project_RestfulAPI"}
md = (root / "studio" / "README.template.md").read_text(encoding="utf-8")
md = md.replace('<a href="https://github.com/louailou123?tab=repositories"><picture>', "<picture>", 1).replace('<a href="#read-this-page-as-plain-text"><picture>', "<picture>", 1).replace("</picture></a>", "</picture>")
url = lambda k: f"https://github.com/louailou123/{repo[k]}"
md = md.replace("TAPES", "\n".join(f'<a href="{url(k)}"><picture><source media="(max-width: 600px)" srcset="assets/tape-{k}-phone.svg"><img src="assets/tape-{k}.svg" width="100%" alt="{t} ({l}). {d}"></picture></a>' for k, t, _, d, l, *_ in TAPES))
md = md.replace("PROJECTS", "\n".join(f"- [{t}]({url(k)}) ({l}): {d[0].lower() + d[1:] if not d.startswith(('A ',)) else 'a' + d[1:]}" for k, t, _, d, l, *_ in TAPES))
md = re.sub(r'<source media="\(max-width: 600px\)" srcset="assets/([\w-]+)-phone\.svg">', lambda m: f'<source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="assets/{m[1]}-phone-still.svg"><source media="(prefers-reduced-motion: reduce)" srcset="assets/{m[1]}-still.svg"><source media="(max-width: 600px)" srcset="assets/{m[1]}-phone.svg">', md)
(root / "README.md").write_text(md, encoding="utf-8", newline="\n")
