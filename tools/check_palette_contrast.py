#!/usr/bin/env python3
"""WCAG contrast check for the per-game palettes in style.css.

Reads the default :root block and every body[data-game="..."] block, resolves
the variables (a game block overrides the root), composites translucent colours
over the page background and prints the ratio of every text-on-background pair.
Exit code 1 if any pair is under its threshold (4.5 text, 3.0 large text / UI).
Usage: python3 tools/check_palette_contrast.py [--md]
"""
import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "style.css"


def parse_color(v):
    v = v.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", v)
    if m:
        h = m.group(1)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (1.0,)
    m = re.fullmatch(r"rgba?\(([^)]*)\)", v)
    if m:
        p = [x.strip() for x in m.group(1).split(",")]
        return int(p[0]), int(p[1]), int(p[2]), float(p[3]) if len(p) > 3 else 1.0
    raise ValueError(v)


def over(fg, bg):
    a = fg[3]
    return tuple(round(fg[i] * a + bg[i] * (1 - a)) for i in range(3)) + (1.0,)


def lum(c):
    def ch(x):
        x /= 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def hexs(c):
    return "#%02X%02X%02X" % c[:3]


def blocks():
    css = CSS.read_text()
    out = {}
    for sel, body in re.findall(r"(:root|body\[data-game=\"[^\"]+\"\])\s*\{(.*?)\n?\}", css, re.S):
        body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
        vars_ = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body))
        key = "default (studio / ninely)" if sel == ":root" else re.search(r'"(.*)"', sel).group(1)
        out[key] = vars_
    return out


def pairs(v):
    p = {k: (parse_color(x) if not x.strip().startswith("var") else None) for k, x in v.items()}
    bgs = {"page top": p["--dark"], "page bottom": p["--darker"]}
    rows = []  # (label, fg, bg, threshold)
    for bn, bg in bgs.items():
        card = over(p["--card-bg"], bg)
        soft_on_card = over(p["--accent-soft"], card)
        rows += [
            (f"text on {bn}", p["--text"], bg, 4.5),
            (f"dim on {bn}", p["--dim"], bg, 4.5),
            (f"accent (links, h1/h2) on {bn}", p["--gold"], bg, 4.5),
            (f"accent hover on {bn}", p["--gold-hover"], bg, 4.5),
            (f"heading h3 on {bn}", p["--head"], bg, 4.5),
            (f"text on card over {bn}", p["--text"], card, 4.5),
            (f"dim on card over {bn}", p["--dim"], card, 4.5),
            (f"accent on card over {bn}", p["--gold"], card, 4.5),
            (f"heading h3 on card over {bn}", p["--head"], card, 4.5),
            (f"accent pill text on its soft fill over {bn}", p["--gold"], soft_on_card, 4.5),
            (f"focus ring on {bn} (UI)", p["--focus-ring"], bg, 3.0),
            (f"card border on {bn} (UI, decorative)", over(p["--border-color"], card), card, 1.0),
        ]
    rows += [
        ("text on felt", p["--text"], p["--felt"], 4.5),
        ("dim on felt", p["--dim"], p["--felt"], 4.5),
        ("accent on felt", p["--gold"], p["--felt"], 4.5),
        ("on-accent text on accent button", p["--on-accent"], p["--gold"], 4.5),
        ("on-accent text on accent hover", p["--on-accent"], p["--gold-hover"], 4.5),
        ("language select: accent on --darker", p["--gold"], p["--darker"], 4.5),
        ("language select option: text on --darker", p["--option-text"], p["--darker"], 4.5),
    ]
    return rows


def main():
    md = "--md" in sys.argv
    allb = blocks()
    root = allb["default (studio / ninely)"]
    bad = 0
    for name, vars_ in allb.items():
        v = dict(root)
        v.update(vars_)
        print(("\n### " if md else "\n== ") + name)
        print("| pair | fg | bg | ratio | need |" if md else "")
        if md:
            print("|---|---|---|---|---|")
        for label, fg, bg, need in pairs(v):
            r = ratio(over(fg, bg) if fg[3] < 1 else fg, bg)
            flag = "" if r >= need else "  FAIL"
            if r < need:
                bad += 1
            line = f"| {label} | {hexs(fg)} | {hexs(bg)} | {r:.2f} | {need} |{flag}" if md else \
                f"  {r:5.2f} (need {need:>3}) {label}: {hexs(fg)} on {hexs(bg)}{flag}"
            print(line)
    print(f"\n{'FAILED' if bad else 'ok'}: {bad} pair(s) under threshold")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
