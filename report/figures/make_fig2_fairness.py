"""Draw the report's Figure 2: WER with 95% intervals per E1 group, zero-shot vs LoRA (V2).

Every number is read from evidence/v2-fairness.md (the speaker-level fairness table); nothing is typed by hand.
Standard library only for the SVG; the PNG is converted with resvg through npx, as for Figure 1.

Run from the repo root:
    python report/figures/make_fig2_fairness.py          # SVG
    python report/figures/make_fig2_fairness.py --png    # also the PNG (needs Node.js / npx)
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[1] / "evidence" / "v2-fairness.md"
W, ROW, TOP, LEFT, RIGHT = 900, 46, 84, 250, 40
FONT = "Arial, Helvetica, sans-serif"
# categorical slots 1 and 2 of the dataviz default palette (blue, orange), in fixed order
RUNS = [("zero-shot", "Whisper-small zero-shot", "#257de0"), ("lora", "Decoder LoRA (E3)", "#f47230")]
ORDER = ["ghana", "seen:swahili", "seen:yoruba", "seen:igbo", "seen:hausa", "seen:ijaw", "seen:idoma", "held-out"]
LABEL = {"ghana": "Ghana (twi, akan, fante)", "held-out": "Held out (36 accents)"}
ROW_RE = re.compile(r"^(\S[^|]*?) \| (\d+) \| (\d+) \| \d+ \| ([\d.]+) \[([\d.]+), ([\d.]+)\]")


def read_table(text: str) -> dict[str, dict[str, tuple[float, float, float, int]]]:
    """run -> group -> (WER, low, high, speakers), from the '### <run>' tables of v2-fairness.md."""
    out: dict[str, dict] = {}
    run = None
    for line in text.splitlines():
        if line.startswith("### "):
            name = line[4:].strip()
            run = name if name in {r[0] for r in RUNS} else None
            continue
        m = ROW_RE.match(line)
        if run and m:
            group = m.group(1).replace(" (held out)", "").strip()
            out.setdefault(run, {})[group] = (float(m.group(4)), float(m.group(5)), float(m.group(6)), int(m.group(3)))
    return out


def draw(data) -> str:
    h = TOP + ROW * len(ORDER) + 74
    xmax = max(0.9, max(hi for run in data.values() for _, _, hi, _ in run.values()) + 0.05)
    x = lambda v: LEFT + (W - LEFT - RIGHT) * v / xmax  # noqa: E731
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" font-family="{FONT}">',
         f'<rect width="{W}" height="{h}" fill="#ffffff"/>',
         f'<text x="{LEFT}" y="24" font-size="15" font-weight="bold" fill="#191919">Word error rate by speaker group, 640 test clips (lower is better)</text>']
    # legend
    lx = LEFT
    for _, label, colour in RUNS:
        o.append(f'<circle cx="{lx + 6}" cy="44" r="5" fill="{colour}"/>')
        o.append(f'<text x="{lx + 16}" y="48" font-size="12.5" fill="#191919">{escape(label)}</text>')
        lx += 230
    o.append(f'<text x="{LEFT}" y="68" font-size="12" fill="#666666">Dot: WER. Line: 95% interval, re-drawing speakers.</text>')
    # grid and axis
    base = TOP + ROW * len(ORDER)
    for t in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        o.append(f'<line x1="{x(t):.1f}" y1="{TOP - 6}" x2="{x(t):.1f}" y2="{base}" stroke="#e6e6e6" stroke-width="1"/>')
        o.append(f'<text x="{x(t):.1f}" y="{base + 18}" text-anchor="middle" font-size="12" fill="#666666">{t:.1f}</text>')
    o.append(f'<text x="{(LEFT + W - RIGHT) / 2:.1f}" y="{base + 40}" text-anchor="middle" font-size="12.5" fill="#666666">WER</text>')
    for i, g in enumerate(ORDER):
        y0 = TOP + ROW * i + ROW / 2
        spk = data["zero-shot"][g][3]
        name = LABEL.get(g, g.replace("seen:", "").capitalize())
        o.append(f'<text x="{LEFT - 12}" y="{y0 + 4:.1f}" text-anchor="end" font-size="12.5" fill="#191919">{escape(name)}</text>')
        o.append(f'<text x="{LEFT - 12}" y="{y0 + 18:.1f}" text-anchor="end" font-size="11" fill="#666666">{spk} speakers</text>')
        for k, (run, _, colour) in enumerate(RUNS):
            v, lo, hi, _ = data[run][g]
            y = y0 - 7 + 14 * k
            o.append(f'<line x1="{x(lo):.1f}" y1="{y:.1f}" x2="{x(hi):.1f}" y2="{y:.1f}" stroke="{colour}" stroke-width="2" stroke-linecap="round"/>')
            o.append(f'<circle cx="{x(v):.1f}" cy="{y:.1f}" r="5" fill="{colour}" stroke="#ffffff" stroke-width="2"/>')
    o.append(f'<text x="{LEFT}" y="{h - 8}" font-size="11" fill="#666666">Source: evidence/v2-fairness.md. Groups as in the E1 test set; seen accents are in AfriSpeech train.</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", action="store_true", help="also write the PNG with resvg (needs npx)")
    args = ap.parse_args()
    data = read_table(EVIDENCE.read_text(encoding="utf-8"))
    svg = HERE / "fig2-fairness.svg"
    svg.write_text(draw(data), encoding="utf-8")
    print(f"wrote {svg.name}")
    if args.png:
        npx = shutil.which("npx")
        if not npx:
            raise SystemExit("npx not found: install Node.js, or use the SVG")
        png = HERE / "fig2-fairness.png"
        subprocess.run([npx, "-y", "@resvg/resvg-js-cli@2.6.2-beta.1", "--fit-width", str(W * 2), str(svg), str(png)], check=True)
        print(f"wrote {png.name} ({W * 2} px wide)")


if __name__ == "__main__":
    main()
