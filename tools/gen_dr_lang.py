#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Double Rainbow in another language: DR_LANG=LL in the environment (tools/lang/LL.py), then build.py's generate().
  python3 tools/gen_dr_lang.py OUT.c     dr.c with the language's texts (melodee.c includes it when built -DDR_LANG=1)
dr.c and dr_codex.inc stay the English source. CAST and BEATS are matched by their place, CODE by exact pieces of
dr.c: a piece that isn't there stops the build, so a change in dr.c is a translation to look at again.
The screen's text is one byte a letter: Windows-1250, which has the fonts' own extra letters at the same codes.
gen_aa_font.py (letters), gen_dr_songs.py (SONGS) and gen_dr_text.py (codex) ask this module for the language.
Every text is measured in its font here (the widths dr.c's dr_text_check uses, and the rest of the messages)."""
import importlib.util
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
ENC = "cp1250"
CODEX_LINES = {"lore": (6, 224), "body": (6, 224), "tip": (4, 216), "guide": (9, 166)}   # guide: dr.c DRA_GUIDE_W
KNOB = re.compile(r'^        \{"([^"]+)", "([^"]+)", (?=\d+, \{\{DR_)', re.M)      # a knob in dr.c's cast
LINE_MAX = 39                            # dr.c dr_tx's buffer, less the 0


@lru_cache(None)
def extra_songs():
    """TRACE songs of one's own, kept outside the repository: DR_SONGS_EXTRA=FILE.py in the environment, its
    EXTRA = [(place in the list, (title, who) for the language, a song as in gen_dr_songs.py SONGS)]"""
    path = os.environ.get("DR_SONGS_EXTRA")
    return load("dr_songs_extra", path).EXTRA if path else []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@lru_cache(None)
def lang():
    """the language's module, None for English"""
    ll = os.environ.get("DR_LANG")
    if not ll:
        return None
    m = load("dr_lang_" + ll, ROOT / "tools" / "lang" / (ll + ".py"))
    for place, titles, _ in extra_songs():
        m.SONGS.insert(place, titles)
    return m


@lru_cache(None)
def synths():
    """the synths on the codex's second page: names, the same in every language"""
    import gen_dr_text
    return [page[8].decode("ascii") for page in gen_dr_text.english()]


def titles(m):
    """what AF_L (sparse, capitals) draws in this language"""
    return synths() + re.findall(r'"([^"]*)"', next(new for old, new in m.CODE if old == '"YOUR NAME"'))


def texts(m):
    out = [s for c in m.CAST for s in (*c[:2], *c[2], *c[3:])] + [*m.BEATS.values(), *m.GUIDE]
    return out + [s for pair in m.SONGS for s in pair] + [new for _, new in m.CODE]


def letters(face):
    """the letters the language adds to a face (S, M, L), beyond ASCII"""
    m = lang()
    if not m:
        return []
    src = "".join(titles(m) if face == "L" else texts(m))
    have = set("" if face == "L" else "©°·ÄÖÜäöü")
    return sorted({ord(c) for c in src if ord(c) > 126} - {ord(c) for c in have})


@lru_cache(None)
def face(name):
    import aa_raster as ar
    import gen_aa_font as g
    n, font, px, (a, b), extras, track, _ = next(f for f in g.preset("inter-tight") if f[0] == name)
    return ar.raster_font(font, px, [chr(c) for c in range(a, b + 1)] + [chr(c) for c in extras], track, 1.0, True, 1, 1)


def width(name, s):
    """gfx.c text_w"""
    f = face(name)
    miss = [c for c in s if c not in f["glyphs"]]
    if miss:
        raise SystemExit(f"dr lang: AF_{name} has no {miss} for {s!r}")
    return (sum(f["glyphs"][c][0] for c in s) + sum(f["kern"].get(p, 0) for p in zip(s, s[1:])) + 8) >> 4


def wrap(text, kind):
    """a paragraph -> the codex's lines (kind: CODEX_LINES)"""
    n, room = CODEX_LINES[kind]
    # a one-letter word (k, s, v, z, a, i, o, u) stays with the word after it, as Czech is set
    words, lines = re.sub(r"(?<!\S)([^\W\d_]) (?=\S)", "\\1~", text).split(), [""]
    for w in (w.replace("~", " ") for w in words):
        t = (lines[-1] + " " + w).strip()
        if width("S", t) <= room and len(t) <= LINE_MAX:
            lines[-1] = t
        else:
            lines.append(w)
    if len(lines) > n:
        raise SystemExit(f"dr lang: {len(lines)} lines, room for {n}: {text!r} (left over: {lines[n:]})")
    return lines + [""] * (n - len(lines))


def guide():
    """as dr.c DRA_GUIDE: the arp's settings explained, lines joined with '|', at most nine for a group's four"""
    out = [[ln for ln in wrap(t, "guide") if ln] for t in lang().GUIDE]
    for g in range(0, len(out), 4):
        if sum(map(len, out[g:g + 4])) > CODEX_LINES["guide"][0]:
            raise SystemExit(f"dr lang: the arp's guide, group {g // 4 + 1}: too many lines: {out[g:g + 4]}")
    return ["|".join(x) for x in out]


def codex():
    """as dr_codex.inc: twenty lines a character"""
    out = []
    for (_, _, knobs, entry, when, lore, sub, body, tip), title in zip(lang().CAST, synths(), strict=True):
        out.append([entry, when, *wrap(lore, "lore"), title, sub, *wrap(body, "body"), *wrap(tip.format(*knobs), "tip")])
    return out


def c_lit(s):
    """the inside of a C string literal: three-digit octal, so no digit after a letter joins it"""
    return "".join(c if ord(c) < 127 else "\\%03o" % c.encode(ENC)[0] for c in s)


def check(m, src):
    bad = []

    def fit(f, s, room):
        if width(f, s) > room:
            bad.append(f"{s!r}: {width(f, s)} px of {room} (AF_{f})")

    tags = re.findall(r'^    \{"[A-Z]+", "([^"]+)", "[^"]+", ENGI_', src, re.M)
    for c, tag, page in zip(m.CAST, tags, codex()):
        fit("M", c[0], 175 - width("S", tag) - 10 - 8 - 3)       # (up to the tag's chip: dr_draw_head)
        fit("S", c[1], 224)
        for k in c[2]:
            fit("S", k, 51)
        fit("M", page[0], 224), fit("S", page[1], 224), fit("L", page[8], 224), fit("S", page[9], 224)
        bad += [f"{s!r}: over {LINE_MAX} letters" for s in page if len(s) > LINE_MAX]
    for title, who in m.SONGS:
        fit("S", title, 224), fit("S", who, 224)
    for _, new in m.CODE:                                         # dr_say's messages: a line of 39 letters, 224 px
        for s in re.findall(r'"([^"]*)"', new):
            fit("S", s, 224)
            bad += [f"{s!r}: over 39 letters"] if len(s) > 39 else []
    if bad:
        raise SystemExit("dr lang: does not fit:\n  " + "\n  ".join(bad))


def main():
    m, src = lang(), (ROOT / "firmware" / "src" / "dr.c").read_text()
    check(m, src)
    quote = lambda s: '"' + s + '"'
    # the cast: a head "NAME", "TAG", "line", ENGI_ and its four knobs, in order
    head = re.compile(r'^    \{"([A-Z]+)", ("[^"]+"), "[^"]+", (?=ENGI_)', re.M)
    heads = list(head.finditer(src))
    if len(heads) != len(m.CAST) or len(KNOB.findall(src)) != sum(len(c[2]) for c in m.CAST):
        raise SystemExit(f"dr lang: {len(heads)} characters, {len(KNOB.findall(src))} knobs in dr.c; {len(m.CAST)} here")
    it, ks = iter(m.CAST), iter(k for c in m.CAST for k in c[2])
    src = KNOB.sub(lambda x: f"        {{{quote(next(ks))}, {quote(x[2])}, ", src)

    def one(x):
        c = next(it)
        return f"    {{{quote(c[0])}, {x[2]}, {quote(c[1])}, "
    src = head.sub(one, src)
    beat = re.compile(r'^    \{"([^"]+)"(?=, \d+, \d+, \d+, )', re.M)
    if sorted(beat.findall(src)) != sorted(m.BEATS):
        raise SystemExit(f"dr lang: the beats differ: {set(beat.findall(src)) ^ set(m.BEATS)}")
    src = beat.sub(lambda x: "    {" + quote(m.BEATS[x[1]]), src)
    table = re.compile(r"(DRA_GUIDE\[DRA_N\] = \{\n)(.*?)(\n\};)", re.S)
    if len(m.GUIDE) != len(re.findall(r'^ +"', table.search(src)[2], re.M)):
        raise SystemExit("dr lang: the arp's guide has a text for every setting")
    src = table.sub(lambda x: x[1] + "\n".join(f"    {quote(t)}," for t in guide()) + x[3], src)
    for old, new in m.CODE:
        if old not in src:
            raise SystemExit(f"dr lang: not in dr.c: {old!r}")
        src = src.replace(old, new)
    src = re.sub(r"/\*.*?\*/", lambda x: re.sub(r"[^\n]", "", x[0]), src, flags=re.S)
    Path(sys.argv[1]).write_text("/* generated by tools/gen_dr_lang.py from firmware/src/dr.c */\n" + c_lit(src))
    print(f"dr lang: {os.environ['DR_LANG']}, {len(m.CAST)} characters, {len(m.CODE)} pieces -> {sys.argv[1]}")


if __name__ == "__main__":
    main()
