#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The manual of Melodee as it is inside Double Rainbow, one file with its pictures inside: landing/melodee/index.html
  node tools/landing/melodee_shots.mjs build/emu/melodee.wasm RAW_DIR
  python3 tools/landing/make_melodee.py RAW_DIR
Its text is tools/landing/melodee.html; the styles and the panel are the guides' (make_navod.py)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "landing"))
from make_landing import screen   # noqa: E402
from make_navod import SEL_ENV, head, page   # noqa: E402


def main():
    shots = {r.stem: screen(r) for r in Path(sys.argv[1]).glob("*.raw")}
    body = page("melodee.html", shots, SEL_ENV + ((0, "FX", 18), (3, "LFO", 19)))
    top = head((("<title>How to play Double Rainbow</title>",
                 "<title>How to play Melodee, the synth under Double Rainbow</title>"),
                (".scroll { overflow-x: auto; }", ".scroll { overflow-x: auto; margin: 0 0 18px; }")),
               "How to use Melodee 0.13.1, the full synth hidden inside Double Rainbow on the M-VAVE FM-1. "
               "With pictures of every main screen.",
               "Made by tools/landing/make_melodee.py.")
    out = ROOT / "landing" / "melodee" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(top + body)
    print(f"Melodee manual: {out.stat().st_size} B -> {out}")


if __name__ == "__main__":
    main()
