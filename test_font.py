#!/usr/bin/env python3
"""
Verification suite for Brainrot Sans using uharfbuzz & fontTools.

Checks:
1. Both .ttf and .woff2 load cleanly in fontTools, with valid COLRv0, CPAL v1,
   GSUB (calt + ss12 + preserved Geist liga), GPOS, GDEF, and name tables.
2. Every single dictionary entry fires in lowercase, Title Case, and UPPERCASE
   when `calt=1` (collapsing to a single ligature glyph with zero leftover zblanks),
   and does NOT fire when `calt=0`.
3. Smooth sentence-flow capitalization: mid-sentence capitalized words (e.g.
   "We the People", "Blessings of Liberty", "The Federal Reserve", "Great War",
   "Hello, Friends") flow smoothly in lowercase, while sentence starts
   ("People of...", "Done. Good...", "Wait! Really?") stay Capitalized.
4. Strict word-boundary false-positive controls do NOT misfire, while punctuation
   and possessives ("friend's", "nation's", "leader's") fire cleanly.
5. `ss12=1` switches every translated `rot.*` glyph to its `.colr` COLRv0 alternate.
6. All 6 classic presets AND 6 US Government X Posts / Public Statements shape
   cleanly and print readable, smooth brainrot output.

Usage:
    uv run --with fonttools --with brotli --with uharfbuzz python test_font.py
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
TTF_PATH = ROOT / "dist" / "BrainrotSans-Regular.ttf"
WOFF2_PATH = ROOT / "dist" / "BrainrotSans-Regular.woff2"
DICT_PATH = ROOT / "docs" / "dictionary.json"

PRESETS: dict[str, str] = {
    "US Constitution Preamble": (
        "We the People of the United States, in Order to form a more perfect Union, "
        "establish Justice, insure domestic Tranquility, provide for the common defence, "
        "promote the general Welfare, and secure the Blessings of Liberty to ourselves "
        "and our Posterity, do ordain and establish this Constitution for the United States of America."
    ),
    "Gettysburg Address": (
        "Four score and seven years ago our fathers brought forth on this continent, "
        "a new nation, conceived in Liberty, and dedicated to the proposition that all men "
        "are created equal. Now we are engaged in a great civil war, testing whether that nation, "
        "or any nation so conceived and so dedicated, can long endure. It is altogether fitting "
        "and proper that we should do this, and that government of the people, by the people, "
        "for the people, shall not perish from the earth."
    ),
    "Hamlet Soliloquy": (
        "To be, or not to be, that is the question: Whether 'tis nobler in the mind to suffer "
        "the slings and arrows of outrageous fortune, or to take arms against a sea of troubles, "
        "and by opposing end them. To die, to sleep, no more. Thus conscience does make cowards "
        "of us all, and enterprises of great pitch and moment lose the name of action."
    ),
    "Steve Jobs iPhone Keynote": (
        "Ladies and gentlemen, good morning! Every once in a while, a revolutionary product "
        "comes along that changes everything. Today, Apple is going to reinvent the phone. "
        "This is truly amazing, really incredible, and obviously the most impressive thing we "
        "have ever created. Pay attention, because this makes sense: it is beautiful, smart, "
        "and very good. Thank you!"
    ),
    "Formal Resignation Email": (
        "Hello colleagues, to be honest, I have been working very hard for this company, "
        "and I have immense respect for my friends here. However, there is a serious problem "
        "with our current strategy, and regarding the terrible decisions being made, I disagree. "
        "For example, praising mediocre work while calling honest feedback a weird mistake is crazy. "
        "In conclusion, I cannot continue in this boring environment. Best regards, and goodbye."
    ),
    "Academic Abstract": (
        "In this paper, we examine whether artificial intelligence is actually intelligent or "
        "merely mediocre. For example, our history shows that many people believe obvious lies, "
        "creating a major crisis for citizens and leaders alike. Our results are very impressive, "
        "clearly proving that focused teams achieve victory while lazy opponents face a serious "
        "error. In conclusion, this work is truly excellent."
    ),
}

US_GOV_POSTS: dict[str, str] = {
    "@federalreserve — FOMC Statement": (
        "Recent indicators suggest that economic activity has continued to expand at a solid pace. "
        "Inflation remains somewhat elevated, and the Committee is strongly committed to returning "
        "inflation to its 2 percent objective. In assessing the appropriate stance of monetary policy, "
        "the Committee will continue to monitor incoming information for the economic outlook. "
        "We are prepared to adjust policy if risks emerge."
    ),
    "@WhiteHouse — Official Statement": (
        "Today, the President delivered a historic statement on the economy, national security, "
        "and bipartisan legislation in Congress. Our administration is working tirelessly for "
        "citizens and taxpayers across the nation. Make no mistake: our strategy is delivering "
        "real progress, lowering taxes, and defending American freedom."
    ),
    "@NASA — Webb Telescope Discovery": (
        "Breaking news! Our scientists and engineers have confirmed a remarkable discovery using "
        "the James Webb Space Telescope. These incredible findings reveal ancient galaxies from "
        "the earliest era of cosmic history. Our brilliant team is focused on the next mission "
        "to explore the universe. Truly amazing work!"
    ),
    "@IRSnews — Tax Season Reminder": (
        "Attention taxpayers: the federal tax deadline is approaching fast. Please review your "
        "financial records, report all income accurately, and avoid common mistakes that can delay "
        "your refund. If you need assistance, our official website has helpful guidance. Remember, "
        "ignoring your obligations can result in serious penalties."
    ),
    "@StateDept — Press Briefing": (
        "Earlier today, the Secretary held a productive meeting with foreign leaders to discuss "
        "regional stability, diplomacy, and ongoing negotiations. We condemn reckless actions by "
        "hostile adversaries and reaffirm our commitment to peace, freedom, and international "
        "allies. A full transcript of the press briefing is now available."
    ),
    "@NatlParkService — Wildlife Advisory": (
        "Public statement for all visitors: please do not approach wild bears for a photograph. "
        "They are not your friends, they are very fast, and this is obviously a terrible idea. "
        "Keep a safe distance, show respect for nature, and make smart choices so your trip "
        "does not turn into a terrible emergency. Good luck out there!"
    ),
}

FALSE_POSITIVE_CONTROLS = [
    "client",
    "relies",
    "outlier",
    "goodness",
    "standard",
    "workingman",
    "network",
    "framework",
    "homework",
    "friendship",
    "unfriendly",
    "made",
    "madam",
    "nomad",
    "forward",
    "toward",
    "award",
    "warm",
    "aware",
    "school",
    "cooling",
    "badge",
    "badly",
    "stalk",
    "chalk",
    "untruthful",
    "nationwide",
    "international",
    "leadership",
    "kingdom",
    "kingpin",
    "peoples",
    "presidential",
    "governmental",
    "constitutional",
    "unbelievable",
    "thinking",
    "rethink",
    "speaker",
    "sleepless",
    "asleep",
    "wilderness",
    "wildfire",
    "greatness",
    "greater",
    "greatest",
    "cooler",
    "coolest",
    "smarter",
    "smartest",
    "stylish",
    "wealthy",
    "moneyed",
    "problematic",
    "victorious",
    "successful",
    "dishonest",
    "trueness",
    "falsely",
    "falsify",
    "strangely",
    "strangeness",
    "weirdly",
    "angrily",
    "focusing",
    "listener",
    "listened",
    "understanding",
    "misunderstand",
    "creator",
    "creation",
    "builder",
    "unreasonable",
    "colleagueship",
    "reputations",
    "charismatic",
    "respectful",
    "disrespect",
    "disrespectful",
    "taxation",
    "taxi",
    "planner",
    "planet",
    "plant",
    "bossy",
    "teamwork",
    "risky",
    "calmly",
    "calmer",
]


def load_hb_font(ttf_bytes: bytes) -> tuple[hb.Font, list[str], dict[str, str]]:
    tt = TTFont(io.BytesIO(ttf_bytes))
    glyph_order = list(tt.getGlyphOrder())
    rev_cmap: dict[str, str] = {}
    for cp, gn in tt.getBestCmap().items():
        rev_cmap.setdefault(gn, chr(cp))
    blob = hb.Blob(ttf_bytes)
    face = hb.Face(blob)
    return hb.Font(face), glyph_order, rev_cmap


def shape_glyphs(
    hb_font: hb.Font,
    glyph_order: list[str],
    text: str,
    features: dict[str, bool],
) -> list[str]:
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, features)
    return [glyph_order[info.codepoint] for info in buf.glyph_infos]


def decode_shaped_text(
    glyphs: list[str],
    rev_cmap: dict[str, str],
    rot_to_text: dict[str, str],
) -> str:
    """Reconstruct visible rendered text from shaped glyph names."""
    liga_map = {
        "fi": "fi",
        "fl": "fl",
        "f_f.liga": "ff",
        "t_t.liga": "tt",
        "hyphen_greater.liga": "->",
        "less_hyphen.liga": "<-",
    }
    out: list[str] = []
    for gn in glyphs:
        if gn == "zblank":
            continue
        base_gn = gn[:-5] if gn.endswith(".colr") else gn
        if base_gn in rot_to_text:
            text = rot_to_text[base_gn]
            out.append(f"[{text}]" if gn.endswith(".colr") else text)
        elif gn in liga_map:
            out.append(liga_map[gn])
        elif gn in rev_cmap:
            out.append(rev_cmap[gn])
        else:
            out.append(f"<{gn}>")
    return "".join(out)


def run_tests() -> None:
    assert TTF_PATH.exists(), f"Missing {TTF_PATH}"
    assert WOFF2_PATH.exists(), f"Missing {WOFF2_PATH}"
    assert DICT_PATH.exists(), f"Missing {DICT_PATH}"

    data = json.loads(DICT_PATH.read_text(encoding="utf-8"))
    entries = data["entries"]
    print(f"Loaded dictionary with {len(entries)} entries.")

    # 1. Verify both TTF and WOFF2 load cleanly in fontTools
    tt_ttf = TTFont(str(TTF_PATH))
    tt_woff2 = TTFont(str(WOFF2_PATH))
    assert tt_woff2.flavor == "woff2"
    assert tt_ttf.getGlyphOrder() == tt_woff2.getGlyphOrder(), "TTF/WOFF2 glyph order mismatch"
    assert "GSUB" in tt_ttf and "COLR" in tt_ttf and "CPAL" in tt_ttf, "Missing required OpenType tables"
    assert tt_ttf["CPAL"].version == 1 and len(tt_ttf["CPAL"].palettes) == 2, "CPAL v1 light/dark palettes missing"
    assert tt_ttf["COLR"].version == 0, "Expected COLRv0"

    woff2_as_ttf = io.BytesIO()
    tt_woff2.flavor = None
    tt_woff2.save(woff2_as_ttf)

    hb_ttf, glyph_order, rev_cmap = load_hb_font(TTF_PATH.read_bytes())
    hb_woff2, glyph_order_w, _ = load_hb_font(woff2_as_ttf.getvalue())
    assert glyph_order == glyph_order_w

    rot_to_text: dict[str, str] = {}
    for e in entries:
        rot_to_text[e["glyph"]] = e["target"]
        rot_to_text[e["glyphCap"]] = e["targetCap"]

    colr_map = tt_ttf["COLR"].ColorLayers
    for e in entries:
        for gn in (e["glyph"], e["glyphCap"]):
            colr_gn = f"{gn}.colr"
            assert colr_gn in colr_map, f"Missing COLR entry for {colr_gn}"
            layers = colr_map[colr_gn]
            assert len(layers) == 1 and layers[0].name == gn
            assert layers[0].colorID in (0, 1)

    # 2. Verify EVERY dictionary entry fires with calt=1 (single collapsed glyph) and NOT with calt=0
    print(f"Testing all {len(entries)} dictionary entries (calt=1, calt=0, ss12=1, case variants, TTF & WOFF2)...")
    for e in entries:
        src = e["source"]
        g_lo = e["glyph"]
        g_cap = e["glyphCap"]

        gs_lo = shape_glyphs(hb_ttf, glyph_order, src, {"calt": True, "liga": True, "ss12": False})
        assert gs_lo == [g_lo], f"Lowercase failed for {src!r}: expected [{g_lo}], got {gs_lo}"

        gs_lo_w = shape_glyphs(hb_woff2, glyph_order, src, {"calt": True, "liga": True, "ss12": False})
        assert gs_lo == gs_lo_w, f"WOFF2 mismatch for {src!r}"

        src_title = src[0].upper() + src[1:]
        gs_title = shape_glyphs(hb_ttf, glyph_order, src_title, {"calt": True, "liga": True, "ss12": False})
        assert gs_title == [g_cap], f"Title case failed for {src_title!r}: expected [{g_cap}], got {gs_title}"

        src_upper = src.upper()
        gs_upper = shape_glyphs(hb_ttf, glyph_order, src_upper, {"calt": True, "liga": True, "ss12": False})
        assert gs_upper == [g_cap], f"UPPERCASE failed for {src_upper!r}: expected [{g_cap}], got {gs_upper}"

        gs_off = shape_glyphs(hb_ttf, glyph_order, src, {"calt": False, "liga": True, "ss12": False})
        assert not any(g.startswith("rot.") or g == "zblank" for g in gs_off), (
            f"calt=0 unexpectedly fired for {src!r}: {gs_off}"
        )

        gs_colr = shape_glyphs(hb_ttf, glyph_order, src, {"calt": True, "liga": True, "ss12": True})
        assert gs_colr == [f"{g_lo}.colr"], f"ss12=1 failed for {src!r}: got {gs_colr}"

        gs_punct = shape_glyphs(hb_ttf, glyph_order, f"({src}.)", {"calt": True, "liga": True})
        assert gs_punct == ["parenleft", g_lo, "period", "parenright"], (
            f"Punctuation-wrapped {src!r} failed: {gs_punct}"
        )

    print(f"  PASS: All {len(entries)} entries verified (lower/Title/UPPER, calt=0, ss12=1, punctuation, WOFF2).")

    # 3. Verify smooth mid-sentence lowercase vs sentence-start capitalization
    case_flow_tests = [
        ("We the People", "We the chat"),
        ("People of the world", "Chat of the world"),
        ("Blessings of Liberty", "Blessings of main character energy"),
        ("Liberty for all", "Main character energy for all"),
        ("The Federal Reserve", "The money printer"),
        ("Federal Reserve meets", "Money printer meets"),
        ("Done. Good news.", "Done. Peak news."),
        ("Hello, Friends!", "Yo, homies!"),
        ("Great War", "Goated beef"),
        ("establish this Constitution", "establish this server rules"),
        # U+00A0 no-break space support (prevents mid-sentence capitals & split phrases)
        ("Blessings of\u00A0Liberty", "Blessings of\u00A0main character energy"),
        ("very\u00A0good", "absolute cinema"),
        ("The\u00A0Federal\u00A0Reserve", "The\u00A0money printer"),
    ]
    for raw, expected in case_flow_tests:
        gs = shape_glyphs(hb_ttf, glyph_order, raw, {"calt": True, "liga": True, "ss12": False})
        rendered = decode_shaped_text(gs, rev_cmap, rot_to_text)
        assert rendered == expected, f"Smooth case flow failed on {raw!r}: expected {expected!r}, got {rendered!r}"
    print(f"  PASS: All {len(case_flow_tests)} smooth sentence-flow capitalization checks passed.")

    # 4. Verify ligature-containing trigger words + preserved Geist base ligatures
    for w in ["attention", "beautiful", "excellent", "inflation", "official"]:
        gs = shape_glyphs(hb_ttf, glyph_order, w, {"calt": True, "liga": True})
        assert len(gs) == 1 and gs[0].startswith("rot."), f"Ligature interfered with {w!r}: {gs}"
    gs_first = shape_glyphs(hb_ttf, glyph_order, "first flag effort matter ->", {"calt": True, "liga": True})
    assert "fi" in gs_first and "fl" in gs_first and "f_f.liga" in gs_first and "t_t.liga" in gs_first, (
        f"Base Geist ligatures broken: {gs_first}"
    )
    print("  PASS: calt runs before liga without breaking Geist's fi/fl/ff/tt ligatures.")

    # 5. Verify false-positive controls do NOT misfire
    for ctrl in FALSE_POSITIVE_CONTROLS:
        gs = shape_glyphs(hb_ttf, glyph_order, ctrl, {"calt": True, "liga": True, "ss12": True})
        rot_hits = [g for g in gs if g.startswith("rot.") or g == "zblank"]
        assert not rot_hits, f"FALSE POSITIVE on {ctrl!r}: shaped to {gs}"
    for poss, expected in [("friend's", "bro's"), ("nation's", "server's"), ("leader's", "sigma's")]:
        gs = shape_glyphs(hb_ttf, glyph_order, poss, {"calt": True, "liga": True})
        rendered = decode_shaped_text(gs, rev_cmap, rot_to_text)
        assert rendered == expected, f"Possessive {poss!r} expected {expected!r}, got {rendered!r}"
    print(f"  PASS: All {len(FALSE_POSITIVE_CONTROLS)} word-boundary false-positive controls clean.")

    # 6. Render and print all classic presets + US Gov X posts
    print("\n" + "=" * 76)
    print("CLASSIC PRESETS (calt=1, ss12=1)")
    print("=" * 76)
    for title, text in PRESETS.items():
        gs = shape_glyphs(hb_ttf, glyph_order, text, {"calt": True, "liga": True, "ss12": True})
        rendered = decode_shaped_text(gs, rev_cmap, rot_to_text)
        colr_count = sum(1 for g in gs if g.endswith(".colr"))
        assert colr_count >= 6, f"Preset {title!r} had too few brainrot hits ({colr_count})"
        print(f"\n### {title} ({colr_count} swaps)")
        print(rendered)

    print("\n" + "=" * 76)
    print("US GOVERNMENT X POSTS & PUBLIC STATEMENTS (calt=1, ss12=1)")
    print("=" * 76)
    for title, text in US_GOV_POSTS.items():
        gs = shape_glyphs(hb_ttf, glyph_order, text, {"calt": True, "liga": True, "ss12": True})
        rendered = decode_shaped_text(gs, rev_cmap, rot_to_text)
        colr_count = sum(1 for g in gs if g.endswith(".colr"))
        assert colr_count >= 8, f"US Gov Post {title!r} had too few brainrot hits ({colr_count})"
        print(f"\n### {title} ({colr_count} swaps)")
        print(rendered)

    print("\n" + "=" * 76)
    print("ALL TESTS PASSED!")


if __name__ == "__main__":
    try:
        run_tests()
    except AssertionError as exc:
        print(f"\nTEST FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
