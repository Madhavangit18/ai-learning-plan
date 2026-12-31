"""Builds index.html from the files in the content/ folder.

Usage:
    python build.py                     build index.html
    python build.py --push "message"    build, then git add, commit and push
"""
import html
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
LABELS = ["Days 1–2", "Day 3", "Days 4–5"]


def read(name):
    return (CONTENT / name).read_text(encoding="utf-8")


def esc(text):
    return html.escape(text, quote=True)


def week_card(number, week):
    """Return the HTML for one week card."""
    video = "https://www.youtube.com/results?search_query=" + quote_plus(week["yt"])
    items = ""
    for j, text in enumerate(week["minis"]):
        label = LABELS[j] if j < len(LABELS) else f"Project {j + 1}"
        items += (
            f'<li><label><input type="checkbox" class="mini" data-k="{number}-{j}">'
            f"<span><b>{label}</b>{esc(text)}</span></label></li>"
        )
    return f"""<article class="week p{week['phase']}" id="w{number}"><details>
<summary><span class="no">{number}</span><span class="t"><b>{esc(week['title'])}</b><small>Build: {esc(week['build'])}</small></span><span class="st"></span></summary>
<div class="inner"><p><b>You will learn:</b> {esc(week['learn'])}</p>
<ul class="minis">{items}</ul>
<p><a href="{esc(week['docs'])}" target="_blank" rel="noopener">Official docs</a> · <a href="{esc(video)}" target="_blank" rel="noopener">Find a video on YouTube</a></p></div>
</details></article>
"""


def build():
    data = json.loads(read("weeks.json"))
    challenges = json.loads(read("challenges.json"))

    weeks_html = ""
    last_phase = -1
    total_minis = 0
    for number, week in enumerate(data["weeks"], start=1):
        if week["phase"] != last_phase:
            phase = data["phases"][week["phase"]]
            weeks_html += (
                f'<div class="phase p{week["phase"]}"><div class="k">Phase {week["phase"] + 1}</div>'
                f'<h3>{esc(phase["name"])}</h3><p>{esc(phase["blurb"])}</p></div>\n'
            )
            last_phase = week["phase"]
        weeks_html += week_card(number, week)
        total_minis += len(week["minis"])

    challenges_html = '<div class="grid">'
    for k, c in enumerate(challenges, start=1):
        challenges_html += (
            f'<details class="ch"><summary><b>{k}. {esc(c["title"])}</b></summary>'
            f'<p>{esc(c["problem"])}</p><p class="mut"><b>Hint:</b> {esc(c["hint"])}</p></details>'
        )
    challenges_html += "</div>"

    page = read("template.html") if (CONTENT / "template.html").exists() else (ROOT / "template.html").read_text(encoding="utf-8")
    parts = {
        "WEEK1": read("week1.html"),
        "EDITOR": read("editor.html"),
        "WEEKS": weeks_html,
        "CHALLENGES": challenges_html,
        "EXTRA": read("extra.html"),
        "EDITOR_JS": read("editor.js"),
        "TOTAL": str(total_minis),
    }
    for key, value in parts.items():
        page = page.replace("{{" + key + "}}", value)

    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"Built index.html with {len(data['weeks'])} weeks and {total_minis} mini projects.")


def push(message):
    subprocess.run(["git", "add", "-A"], check=True)
    subprocess.run(["git", "commit", "-m", message])
    subprocess.run(["git", "push"], check=True)


if __name__ == "__main__":
    build()
    if "--push" in sys.argv:
        position = sys.argv.index("--push") + 1
        push(sys.argv[position] if position < len(sys.argv) else "Update plan")
