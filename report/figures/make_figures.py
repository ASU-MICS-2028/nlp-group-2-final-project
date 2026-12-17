"""Draw the report's Figure 1 (the pipeline as built in the sprint) as SVG, PNG and Mermaid.

Standard library only for the SVG and Mermaid files. The PNG is converted from the SVG with resvg
(npm package @resvg/resvg-js-cli, run through npx; nothing is added to the repo).

Run from the repo root:
    python report/figures/make_figures.py          # SVG + Mermaid
    python report/figures/make_figures.py --png    # also the PNG (needs Node.js / npx)
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
W, H = 1000, 480
FONT = "Arial, Helvetica, sans-serif"

# fill, stroke per kind of box
STYLE = {
    "data": ("#f4f6f8", "#455a64"),
    "speech": ("#fff6dc", "#8d6e00"),
    "nlp": ("#e3f0fb", "#1f5f99"),
    "human": ("#e8f5e9", "#2e7d32"),
    "eval": ("#ffffff", "#6a4c93"),
}


def box(x, y, w, h, title, lines, kind, dashed=False):
    fill, stroke = STYLE[kind]
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash}/>']
    cx = x + w / 2
    out.append(f'<text x="{cx}" y="{y + 22}" text-anchor="middle" font-weight="bold" font-size="13.5" fill="#1b1b1b">{escape(title)}</text>')
    for i, line in enumerate(lines):
        out.append(f'<text x="{cx}" y="{y + 42 + i * 16}" text-anchor="middle" font-size="12" fill="#333">{escape(line)}</text>')
    return out


def arrow(x1, y1, x2, y2, label=None, dashed=False, lx=None, ly=None, anchor="middle"):
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#37474f" stroke-width="1.6" marker-end="url(#head)"{dash}/>']
    if label:
        lx = (x1 + x2) / 2 if lx is None else lx
        ly = (y1 + y2) / 2 - 6 if ly is None else ly
        out.append(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="11.5" font-style="italic" fill="#37474f">{escape(label)}</text>')
    return out


def path_arrow(points, label=None, lx=0, ly=0, dashed=False, color="#37474f"):
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    d = "M " + " L ".join(f"{x} {y}" for x, y in points)
    out = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.6" marker-end="url(#head)"{dash}/>']
    if label:
        out.append(f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="11.5" font-style="italic" fill="{color}">{escape(label)}</text>')
    return out


def pipeline_svg() -> str:
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
         '<title>Figure 1. The pipeline as built</title>',
         '<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#37474f"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']

    # Row A: speech recognition, measured on real speech
    p += box(20, 20, 250, 92, "Real speech (test sets)", ["AfriSpeech-200: 640 accented-", "English clips", "UGSpeechData Akan: 500 Twi clips"], "speech")
    p += box(330, 20, 330, 92, "1. Speech recognition (§3.3–3.4)", ["English: Whisper-small, zero-shot vs LoRA", "Twi: Akan model (§3.4)", "measured: WER and error mix (S/D/I)"], "speech")
    p += arrow(270, 66, 328, 66)

    # Row B: the note pipeline on the scripted consultations
    y, h, w = 205, 100, 145
    xs = [20, 183, 346, 509, 672, 835]
    p += box(xs[0], y, w, h, "Consultation script", ["c01–c10, fictional", "turns: speaker,", "language, text"], "data")
    p += box(xs[1], y, w, h, "Error injector (X3)", ["errors at the", "measured WER and", "mix (or none: clean)"], "data")
    p += box(xs[2], y, w, h, "Transcript", ["clean or damaged,", "numbered turns", "(en / tw / mixed)"], "data")
    p += box(xs[3], y, w, h, "2. Note generator", ["Gemini, one prompt:", "English SOAP note,", "each sentence cites turns"], "nlp")
    p += box(xs[4], y, w, h, "3. Grounding check", ["each sentence vs its", "cited turns: supported,", "flagged or unverifiable"], "nlp")
    p += box(xs[5], y, w, h, "4. Doctor review", ["reads the note with", "its flags and", "signs off"], "human")
    for a, b in zip(xs, xs[1:]):
        p += arrow(a + w, y + h / 2, b - 2, y + h / 2)
    # measured WER and mix feed the injector
    p += path_arrow([(495, 112), (495, 160), (xs[1] + w / 2, 160), (xs[1] + w / 2, y - 2)], "WER, error mix", lx=380, ly=154)
    # the transcript is also read by the grounding check
    p.append(f'<path d="M {xs[2] + w / 2} {y + h} C {xs[2] + w / 2} {y + h + 45}, {xs[4] + w / 2} {y + h + 45}, '
             f'{xs[4] + w / 2} {y + h + 2}" fill="none" stroke="#1f5f99" stroke-width="1.6" marker-end="url(#head)"/>')
    p.append(f'<text x="{(xs[2] + xs[4]) / 2 + w / 2}" y="{y + h + 50}" text-anchor="middle" font-size="11.5" font-style="italic" fill="#1f5f99">cited turns</text>')

    # Row C: evaluation (dashed: used to score, not part of the product)
    ey = 390
    p += box(183, ey, 634, 62, "Evaluation only (§3.5–3.6)", ["fact recall against 124 gold facts (10 scripts); grounding check on 47 notes with planted errors"], "eval", dashed=True)
    p += path_arrow([(xs[0] + w / 2, y + h), (xs[0] + w / 2, ey + 31), (181, ey + 31)], "gold facts", lx=xs[0] + w / 2 + 42, ly=ey + 24, dashed=True)
    p += path_arrow([(xs[4] + w - 20, y + h), (xs[4] + w - 20, ey - 2)], "notes and flags", lx=xs[4] + w - 20 + 52, ly=ey - 30, dashed=True)

    # legend
    lx, ly = 690, 22
    for i, (kind, text) in enumerate([("speech", "measured on real speech"), ("data", "scripted data (no recordings)"),
                                      ("nlp", "note generation and checking"), ("human", "the clinician")]):
        fill, stroke = STYLE[kind]
        p.append(f'<rect x="{lx}" y="{ly + i * 22}" width="16" height="14" rx="3" fill="{fill}" stroke="{stroke}"/>')
        p.append(f'<text x="{lx + 24}" y="{ly + i * 22 + 12}" font-size="12" fill="#333">{escape(text)}</text>')
    i = 4
    p.append(f'<line x1="{lx}" y1="{ly + i * 22 + 7}" x2="{lx + 16}" y2="{ly + i * 22 + 7}" stroke="#6a4c93" stroke-width="1.6" stroke-dasharray="4 3"/>')
    p.append(f'<text x="{lx + 24}" y="{ly + i * 22 + 12}" font-size="12" fill="#333">evaluation only</text>')
    p.append("</svg>")
    return "\n".join(p) + "\n"


MERMAID = """flowchart LR
    R[Real speech test sets<br/>AfriSpeech-200: 640 English clips<br/>UGSpeechData Akan: 500 Twi clips] --> A[1. Speech recognition<br/>English: Whisper-small, zero-shot vs LoRA<br/>Twi: Akan model<br/>measured: WER and error mix]
    S[Consultation script<br/>c01-c10, fictional] --> X[Error injector X3<br/>errors at the measured WER and mix<br/>or none: clean]
    A -- WER, error mix --> X
    X --> T[Transcript<br/>numbered turns, en / tw / mixed]
    T --> N1[2. Note generator<br/>Gemini, one prompt<br/>each sentence cites turns]
    N1 --> N2[3. Grounding check<br/>supported / flagged / unverifiable]
    T -- cited turns --> N2
    N2 --> D[4. Doctor review<br/>reads note with flags, signs off]
    S -. gold facts .-> V[Evaluation only<br/>fact recall vs 124 gold facts, 10 scripts<br/>grounding check on 47 planted-error notes]
    N2 -. notes and flags .-> V
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", action="store_true", help="also write the PNG with resvg (needs npx)")
    args = ap.parse_args()
    svg = HERE / "fig1-pipeline.svg"
    svg.write_text(pipeline_svg(), encoding="utf-8")
    (HERE / "fig1-pipeline.mmd").write_text(MERMAID, encoding="utf-8")
    print(f"wrote {svg.name} and fig1-pipeline.mmd")
    if args.png:
        npx = shutil.which("npx")
        if not npx:
            raise SystemExit("npx not found: install Node.js, or use the SVG")
        png = HERE / "fig1-pipeline.png"
        subprocess.run([npx, "-y", "@resvg/resvg-js-cli@2.6.2-beta.1", "--fit-width", str(W * 2), str(svg), str(png)], check=True)
        print(f"wrote {png.name} ({W * 2} px wide)")


if __name__ == "__main__":
    main()
