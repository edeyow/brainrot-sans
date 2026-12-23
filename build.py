#!/usr/bin/env python3
"""
Build script for Brainrot Sans — an OpenType color font that translates formal
English into internet / Gen-Z brainrot live as you type, with zero JavaScript.

Usage:
    uv run --with fonttools --with brotli --with uharfbuzz python build.py
"""

from __future__ import annotations

import copy
import io
import json
import re
import shutil
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.colorLib.builder import ColorPaletteType, buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
DOCS_DIR = ROOT / "docs"
CACHE_DIR = ROOT / ".cache"

BASE_FONT_LOCAL = ROOT.parent / "_base-fonts" / "Geist-Variable.ttf"
BASE_OFL_LOCAL = ROOT.parent / "_base-fonts" / "Geist-OFL.txt"

BASE_FONT_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/ofl/geist/Geist%5Bwght%5D.ttf"
)
BASE_OFL_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/ofl/geist/OFL.txt"
)

# ---------------------------------------------------------------------------
# Curated Brainrot Dictionary
# Format: (source_phrase_lower, target_lower, target_cap, category)
# Multi-word phrases and longer words automatically get priority (sorted
# longest-first in build). Word-boundary guards prevent partial-word matches.
# ---------------------------------------------------------------------------
RAW_DICTIONARY: list[tuple[str, str, str, str]] = [
    # --- Multi-word phrases (high comedic impact, matched first) ---
    ("ladies and gentlemen", "chat", "Chat", "phrase"),
    ("in conclusion", "chat we’re cooked", "Chat we’re cooked", "phrase"),
    ("pay attention", "lock in chat", "Lock in chat", "phrase"),
    ("good morning", "gm chat", "Gm chat", "phrase"),
    ("to be honest", "ngl", "Ngl", "phrase"),
    ("let him work", "let him cook", "Let him cook", "phrase"),
    ("let them work", "let them cook", "Let them cook", "phrase"),
    ("for example", "like deadass", "Like deadass", "phrase"),
    ("makes sense", "hits different", "Hits different", "phrase"),
    ("make sense", "hit different", "Hit different", "phrase"),
    ("i disagree", "L take", "L take", "phrase"),
    ("go outside", "touch grass", "Touch grass", "phrase"),
    ("no problem", "all good fam", "All good fam", "phrase"),
    ("excuse me", "yo bro", "Yo bro", "phrase"),
    ("thank you", "preciate you", "Preciate you", "phrase"),
    ("of course", "bet", "Bet", "phrase"),
    ("very good", "absolute cinema", "Absolute cinema", "phrase"),
    ("i agree", "real", "Real", "phrase"),

    # --- Quality, reactions & verdicts ---
    ("extraordinary", "generational", "Generational", "quality"),
    ("revolutionary", "generational", "Generational", "quality"),
    ("remarkable", "goated", "Goated", "quality"),
    ("incredible", "unreal", "Unreal", "quality"),
    ("excellent", "bussin", "Bussin", "quality"),
    ("delicious", "bussin", "Bussin", "quality"),
    ("impressive", "fire", "Fire", "quality"),
    ("beautiful", "valid", "Valid", "quality"),
    ("amazing", "goated", "Goated", "quality"),
    ("awesome", "goated", "Goated", "quality"),
    ("perfect", "peak", "Peak", "quality"),
    ("proper", "valid", "Valid", "quality"),
    ("great", "goated", "Goated", "quality"),
    ("good", "peak", "Peak", "quality"),
    ("cool", "fire", "Fire", "quality"),
    ("terrible", "cooked", "Cooked", "quality"),
    ("horrible", "cooked", "Cooked", "quality"),
    ("mediocre", "mid", "Mid", "quality"),
    ("boring", "mid", "Mid", "quality"),
    ("awful", "L", "L", "quality"),
    ("bad", "mid", "Mid", "quality"),

    # --- Intensifiers & discourse markers ---
    ("obviously", "literally", "Literally", "discourse"),
    ("seriously", "deadass", "Deadass", "discourse"),
    ("extremely", "lowkey", "Lowkey", "discourse"),
    ("certainly", "100% fr", "100% fr", "discourse"),
    ("actually", "deadass", "Deadass", "discourse"),
    ("clearly", "literally", "Literally", "discourse"),
    ("however", "nah tho", "Nah tho", "discourse"),
    ("perhaps", "lowkey maybe", "Lowkey maybe", "discourse"),
    ("cannot", "literally can’t", "Literally can’t", "discourse"),
    ("really", "fr fr", "Fr fr", "discourse"),
    ("indeed", "fr", "Fr", "discourse"),
    ("truly", "lowkey", "Lowkey", "discourse"),
    ("very", "mad", "Mad", "discourse"),

    # --- Truth, lies & hot takes ---
    ("controversy", "drama", "Drama", "truth"),
    ("proposition", "hot take", "Hot take", "truth"),
    ("argument", "beef", "Beef", "truth"),
    ("opinion", "hot take", "Hot take", "truth"),
    ("honest", "real", "Real", "truth"),
    ("lying", "capping", "Capping", "truth"),
    ("false", "fake news", "Fake news", "truth"),
    ("truth", "no cap", "No cap", "truth"),
    ("lies", "caps", "Caps", "truth"),
    ("true", "real", "Real", "truth"),
    ("lie", "cap", "Cap", "truth"),

    # --- People, roles & hierarchy ---
    ("colleagues", "the homies", "The homies", "people"),
    ("colleague", "bro", "Bro", "people"),
    ("president", "sigma", "Sigma", "people"),
    ("opponents", "opps", "Opps", "people"),
    ("strangers", "NPCs", "NPCs", "people"),
    ("stranger", "NPC", "NPC", "people"),
    ("citizens", "chat", "Chat", "people"),
    ("audience", "chat", "Chat", "people"),
    ("everyone", "chat", "Chat", "people"),
    ("opponent", "opp", "Opp", "people"),
    ("friends", "homies", "Homies", "people"),
    ("leaders", "sigmas", "Sigmas", "people"),
    ("fathers", "OGs", "OGs", "people"),
    ("enemies", "opps", "Opps", "people"),
    ("cowards", "NPCs", "NPCs", "people"),
    ("friend", "bro", "Bro", "people"),
    ("people", "chat", "Chat", "people"),
    ("leader", "sigma", "Sigma", "people"),
    ("enemy", "opp", "Opp", "people"),
    ("king", "goat", "Goat", "people"),
    ("ceo", "goat", "Goat", "people"),

    # --- Vibes, emotions & aura ---
    ("embarrassing", "cringe", "Cringe", "vibes"),
    ("tranquility", "chill vibes", "Chill vibes", "vibes"),
    ("reputation", "aura", "Aura", "vibes"),
    ("suspicious", "sus", "Sus", "vibes"),
    ("determined", "locked in", "Locked in", "vibes"),
    ("delusional", "delulu", "Delulu", "vibes"),
    ("conscience", "aura", "Aura", "vibes"),
    ("outrageous", "unhinged", "Unhinged", "vibes"),
    ("dedicated", "locked in", "Locked in", "vibes"),
    ("charisma", "aura", "Aura", "vibes"),
    ("presence", "aura", "Aura", "vibes"),
    ("obsessed", "down bad", "Down bad", "vibes"),
    ("respect", "aura", "Aura", "vibes"),
    ("awkward", "cringe", "Cringe", "vibes"),
    ("strange", "sus", "Sus", "vibes"),
    ("focused", "locked in", "Locked in", "vibes"),
    ("insane", "unhinged", "Unhinged", "vibes"),
    ("crazy", "unhinged", "Unhinged", "vibes"),
    ("weird", "sus", "Sus", "vibes"),
    ("angry", "pressed", "Pressed", "vibes"),
    ("upset", "salty", "Salty", "vibes"),
    ("wild", "unhinged", "Unhinged", "vibes"),
    ("mad", "pressed", "Pressed", "vibes"),

    # --- Actions, speech, grind & glazing ---
    ("complimenting", "glazing", "Glazing", "action"),
    ("understand", "bet", "Bet", "action"),
    ("greetings", "yo", "Yo", "action"),
    ("attention", "yo chat", "Yo chat", "action"),
    ("listening", "tuned in", "Tuned in", "action"),
    ("praising", "glazing", "Glazing", "action"),
    ("speaking", "yapping", "Yapping", "action"),
    ("creating", "cooking", "Cooking", "action"),
    ("building", "cooking", "Cooking", "action"),
    ("working", "cooking", "Cooking", "action"),
    ("talking", "yapping", "Yapping", "action"),
    ("believe", "lowkey think", "Lowkey think", "action"),
    ("created", "cooked up", "Cooked up", "action"),
    ("goodbye", "peace out", "Peace out", "action"),
    ("praise", "glaze", "Glaze", "action"),
    ("speech", "yap", "Yap", "action"),
    ("listen", "yo chat", "Yo chat", "action"),
    ("agreed", "bet", "Bet", "action"),
    ("suffer", "tank", "Tank", "action"),
    ("opposing", "ratioing", "Ratioing", "action"),
    ("testing", "vibe checking", "Vibe checking", "action"),
    ("perish", "get ratioed", "Get ratioed", "action"),
    ("talked", "yapped", "Yapped", "action"),
    ("think", "lowkey think", "Lowkey think", "action"),
    ("hello", "yo", "Yo", "action"),
    ("sleep", "log off", "Log off", "action"),
    ("talks", "yaps", "Yaps", "action"),
    ("talk", "yap", "Yap", "action"),
    ("work", "grind", "Grind", "action"),

    # --- Status, money, drip & lore ---
    ("intelligent", "big brain", "Big brain", "status"),
    ("strategy", "meta", "Meta", "status"),
    ("fashion", "drip", "Drip", "status"),
    ("welfare", "bag", "Bag", "status"),
    ("history", "lore", "Lore", "status"),
    ("fortune", "RNG", "RNG", "status"),
    ("wealth", "bread", "Bread", "status"),
    ("outfit", "drip", "Drip", "status"),
    ("genius", "big brain", "Big brain", "status"),
    ("money", "bread", "Bread", "status"),
    ("style", "drip", "Drip", "status"),
    ("smart", "big brain", "Big brain", "status"),

    # --- Wins, losses, crises & civics ---
    ("constitution", "server rules", "Server rules", "civics"),
    ("government", "mods", "Mods", "civics"),
    ("defeated", "cooked", "Cooked", "civics"),
    ("problems", "skill issues", "Skill issues", "civics"),
    ("troubles", "skill issues", "Skill issues", "civics"),
    ("mistakes", "massive Ls", "Massive Ls", "civics"),
    ("freedom", "main character energy", "Main character energy", "civics"),
    ("liberty", "main character energy", "Main character energy", "civics"),
    ("country", "server", "Server", "civics"),
    ("justice", "vibe check", "Vibe check", "civics"),
    ("problem", "skill issue", "Skill issue", "civics"),
    ("mistake", "massive L", "Massive L", "civics"),
    ("victory", "massive W", "Massive W", "civics"),
    ("success", "massive W", "Massive W", "civics"),
    ("nation", "server", "Server", "civics"),
    ("ruined", "cooked", "Cooked", "civics"),
    ("failed", "cooked", "Cooked", "civics"),
    ("crisis", "skill issue", "Skill issue", "civics"),
    ("error", "massive L", "Massive L", "civics"),
    ("war", "beef", "Beef", "civics"),
]

# Deduplicate check and deterministic longest-first ordering
def get_sorted_dictionary() -> list[tuple[str, str, str, str]]:
    seen: set[str] = set()
    entries: list[tuple[str, str, str, str]] = []
    for src, tgt_lo, tgt_cap, cat in RAW_DICTIONARY:
        key = src.lower().strip()
        if key in seen:
            raise ValueError(f"Duplicate dictionary entry: {key!r}")
        seen.add(key)
        entries.append((key, tgt_lo, tgt_cap, cat))
    # Sort longest-first, then multi-word before single-word, then alphabetically
    entries.sort(key=lambda item: (-len(item[0]), -item[0].count(" "), item[0]))
    return entries


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        alpha,
    )


def ensure_base_assets() -> tuple[Path, Path]:
    """Locate shared _base-fonts assets or download from Google Fonts GitHub."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if BASE_FONT_LOCAL.exists():
        font_path = BASE_FONT_LOCAL
    else:
        font_path = CACHE_DIR / "Geist-Variable.ttf"
        if not font_path.exists():
            print(f"Downloading base font from {BASE_FONT_URL} ...")
            urllib.request.urlretrieve(BASE_FONT_URL, font_path)

    if BASE_OFL_LOCAL.exists():
        ofl_path = BASE_OFL_LOCAL
    else:
        ofl_path = CACHE_DIR / "Geist-OFL.txt"
        if not ofl_path.exists():
            print(f"Downloading OFL license from {BASE_OFL_URL} ...")
            urllib.request.urlretrieve(BASE_OFL_URL, ofl_path)

    return font_path, ofl_path


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def shape_for_components(
    hb_font: hb.Font,
    glyph_order: list[str],
    text: str,
) -> tuple[list[tuple[str, int, int]], int]:
    """
    Shape replacement text with HarfBuzz (kerning ON, ligatures OFF) to obtain
    exact kerned (glyph_name, x, y) placements and total advance width.
    """
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, {"kern": True, "liga": False, "calt": False, "dlig": False})

    placements: list[tuple[str, int, int]] = []
    cursor_x = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gname = glyph_order[info.codepoint]
        gx = cursor_x + pos.x_offset
        gy = pos.y_offset
        placements.append((gname, gx, gy))
        cursor_x += pos.x_advance

    return placements, cursor_x


def build_composite_glyph(
    glyph_set,
    glyf_table,
    placements: list[tuple[str, int, int]],
    total_advance: int,
) -> tuple[Glyph, tuple[int, int]]:
    """Build a TrueType composite glyph from shaped glyph placements."""
    pen = TTGlyphPen(glyph_set)
    for gname, gx, gy in placements:
        base_g = glyf_table[gname]
        # Skip empty glyphs (e.g., space) — their advance is already in gx/total_advance
        if base_g.numberOfContours == 0:
            continue
        pen.addComponent(gname, (1, 0, 0, 1, int(round(gx)), int(round(gy))))
    glyph = pen.glyph()
    glyph.recalcBounds(glyf_table)
    lsb = int(glyph.xMin) if glyph.numberOfContours != 0 else 0
    return glyph, (int(round(total_advance)), lsb)


def shift_lookup_indices(obj, offset: int, visited: set[int] | None = None) -> None:
    """Recursively shift all SubstLookupRecord.LookupListIndex values by offset."""
    if visited is None:
        visited = set()
    oid = id(obj)
    if oid in visited:
        return
    visited.add(oid)

    if isinstance(obj, list):
        for item in obj:
            shift_lookup_indices(item, offset, visited)
        return

    if not hasattr(obj, "__dict__"):
        return

    if hasattr(obj, "SubstLookupRecord") and obj.SubstLookupRecord:
        for rec in obj.SubstLookupRecord:
            rec.LookupListIndex += offset

    for attr, val in obj.__dict__.items():
        if attr == "SubstLookupRecord":
            continue
        if isinstance(val, list) or hasattr(val, "__dict__"):
            shift_lookup_indices(val, offset, visited)


def merge_gsub_prepend(orig_gsub, new_gsub) -> object:
    """
    Prepend new_gsub lookups BEFORE orig_gsub lookups so `calt` runs before
    Geist's `liga` (preventing f+i, f+f, f+l, t+t ligatures from breaking words)
    and `ss12` runs right after `calt`, while preserving all original Geist GSUB
    features (`ccmp`, `locl`, `liga`, `ss01`..`ss11`, `frac`, `tnum`, etc.).
    """
    orig_tbl = orig_gsub.table
    new_tbl = new_gsub.table

    new_lookups = list(new_tbl.LookupList.Lookup)
    orig_lookups = list(orig_tbl.LookupList.Lookup)
    offset = len(new_lookups)

    # Shift original lookup references
    shift_lookup_indices(orig_lookups, offset)
    for frec in orig_tbl.FeatureList.FeatureRecord:
        frec.Feature.LookupListIndex = [idx + offset for idx in frec.Feature.LookupListIndex]

    # Combine LookupLists: new lookups at [0..offset-1], original at [offset..]
    orig_tbl.LookupList.Lookup = new_lookups + orig_lookups
    orig_tbl.LookupList.LookupCount = len(orig_tbl.LookupList.Lookup)

    # Track original feature records with their old indices
    combined_features: list[tuple[str, object, int | None]] = [
        (frec.FeatureTag, frec, i)
        for i, frec in enumerate(orig_tbl.FeatureList.FeatureRecord)
    ]

    # Add new features (calt, ss12)
    new_tags_added: set[str] = set()
    for frec in new_tbl.FeatureList.FeatureRecord:
        combined_features.append((frec.FeatureTag, frec, None))
        new_tags_added.add(frec.FeatureTag)

    # OpenType requires FeatureRecords sorted alphabetically by FeatureTag
    combined_features.sort(key=lambda item: item[0])

    old_to_new_feat_idx: dict[int, int] = {}
    new_feat_indices: list[int] = []
    final_feature_records = []
    for new_idx, (tag, frec, old_idx) in enumerate(combined_features):
        final_feature_records.append(frec)
        if old_idx is not None:
            old_to_new_feat_idx[old_idx] = new_idx
        elif tag in new_tags_added:
            new_feat_indices.append(new_idx)

    orig_tbl.FeatureList.FeatureRecord = final_feature_records
    orig_tbl.FeatureList.FeatureCount = len(final_feature_records)

    # Update every ScriptRecord / LangSys to remap old feature indices and include new features
    def update_langsys(langsys):
        if langsys is None:
            return
        remapped = [old_to_new_feat_idx[idx] for idx in langsys.FeatureIndex]
        for nf_idx in new_feat_indices:
            if nf_idx not in remapped:
                remapped.append(nf_idx)
        remapped.sort()
        langsys.FeatureIndex = remapped
        langsys.FeatureCount = len(remapped)

    for srec in orig_tbl.ScriptList.ScriptRecord:
        update_langsys(srec.Script.DefaultLangSys)
        for lsrec in srec.Script.LangSysRecord:
            update_langsys(lsrec.LangSys)

    return orig_gsub


def update_name_table(font: TTFont) -> None:
    """Set clean, spec-compliant OpenType name table records for Brainrot Sans."""
    name_table = font["name"]
    entries = {
        0: "Copyright 2024 The Geist Project Authors; Brainrot Sans modifications 2026 edeyow (SIL OFL 1.1)",
        1: "Brainrot Sans",
        2: "Regular",
        3: "1.000;EDYW;BrainrotSans-Regular",
        4: "Brainrot Sans Regular",
        5: "Version 1.000",
        6: "BrainrotSans-Regular",
        8: "edeyow (based on Geist by Vercel & Basement.studio)",
        9: "edeyow (based on Geist by Basement.studio, Andrés Briganti, Mateo Zaragoza)",
        10: "An OpenType color font that translates formal English into internet brainrot live as you type, with zero JavaScript.",
        11: "https://github.com/edeyow/brainrot-sans",
        12: "https://github.com/edeyow/brainrot-sans",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
        16: "Brainrot Sans",
        17: "Regular",
    }
    # Clear existing standard nameIDs (keep any higher IDs like ss01..ss11 UI names)
    name_table.names = [r for r in name_table.names if r.nameID not in entries]
    for name_id, text in entries.items():
        # Windows Unicode BMP (platformID=3, platEncID=1, langID=0x0409)
        name_table.setName(text, name_id, 3, 1, 0x0409)
        # macOS Roman (platformID=1, platEncID=0, langID=0)
        try:
            text.encode("mac_roman")
            name_table.setName(text, name_id, 1, 0, 0)
        except UnicodeEncodeError:
            ascii_fallback = text.encode("ascii", "replace").decode("ascii")
            name_table.setName(ascii_fallback, name_id, 1, 0, 0)


def generate_fea(
    font: TTFont,
    entries: list[tuple[str, str, str, str]],
    glyph_ids: dict[str, tuple[str, str]],
) -> str:
    """Generate OpenType Feature File (.fea) for `calt` and `ss12`."""
    cmap = font.getBestCmap()

    # Build @LETTER class containing every alphabetic glyph in the base font
    letter_glyphs: list[str] = []
    seen_letters: set[str] = set()
    for cp in sorted(cmap.keys()):
        if chr(cp).isalpha():
            gn = cmap[cp]
            if gn not in seen_letters:
                seen_letters.add(gn)
                letter_glyphs.append(gn)

    lines: list[str] = []
    lines.append("languagesystem DFLT dflt;")
    lines.append("languagesystem latn dflt;")
    lines.append("")

    # Letter classes for case-insensitive matching
    lines.append(f"@LETTER = [{' '.join(letter_glyphs)}];")
    for ch in "abcdefghijklmnopqrstuvwxyz":
        lo_g = cmap[ord(ch)]
        hi_g = cmap[ord(ch.upper())]
        lines.append(f"@L_{ch.upper()} = [{lo_g} {hi_g}];")
    lines.append("")

    # Helper lookup: replace matched continuation characters (chars 1..N-1) with zblank
    # Covers all lowercase/uppercase ASCII letters + space
    blank_sources: list[str] = [cmap[ord(" ")]]
    for ch in "abcdefghijklmnopqrstuvwxyz":
        blank_sources.append(cmap[ord(ch)])
        blank_sources.append(cmap[ord(ch.upper())])
    lines.append(f"@BLANK_SRC = [{' '.join(blank_sources)}];")
    lines.append("lookup to_zblank {")
    lines.append("    sub @BLANK_SRC by zblank;")
    lines.append("} to_zblank;")
    lines.append("")

    # Per-entry first-glyph replacement lookups (preserving lowercase vs Capitalized)
    for src, _, _, _ in entries:
        slug = slugify(src)
        g_lo, g_cap = glyph_ids[src]
        first_ch = src[0]
        lo_g = cmap[ord(first_ch)]
        hi_g = cmap[ord(first_ch.upper())]
        lines.append(f"lookup sub_{slug} {{")
        lines.append(f"    sub {lo_g} by {g_lo};")
        lines.append(f"    sub {hi_g} by {g_cap};")
        lines.append(f"}} sub_{slug};")
    lines.append("")

    # Contextual chaining lookups (longest-first) with strict word-boundary guards
    ctx_lookup_names: list[str] = []
    for src, _, _, _ in entries:
        slug = slugify(src)
        lk_name = f"ctx_{slug}"
        ctx_lookup_names.append(lk_name)

        tokens: list[str] = []
        for ch in src:
            if ch == " ":
                tokens.append(cmap[ord(" ")])
            else:
                tokens.append(f"@L_{ch.upper()}")

        marked_ignore = " ".join(f"{tok}'" for tok in tokens)
        sub_parts = [f"{tokens[0]}' lookup sub_{slug}"]
        for tok in tokens[1:]:
            sub_parts.append(f"{tok}' lookup to_zblank")
        sub_seq = " ".join(sub_parts)

        lines.append(f"lookup {lk_name} {{")
        lines.append(f"    ignore sub @LETTER {marked_ignore};")
        lines.append(f"    ignore sub {marked_ignore} @LETTER;")
        lines.append(f"    sub {sub_seq};")
        lines.append(f"}} {lk_name};")
    lines.append("")

    # Collapse lookup: ligate `rot.<slug> + zblank*(N-1)` into a single `rot.<slug>` glyph.
    # This absorbs interior spaces inside multi-word phrases so WebKit/Safari never
    # preserves phantom space advances after phrase translations.
    lines.append("lookup collapse_zblank {")
    seen_collapse: set[tuple[str, int]] = set()
    for src, _, _, _ in entries:
        n_blanks = len(src) - 1
        if n_blanks <= 0:
            continue
        blanks = " ".join(["zblank"] * n_blanks)
        g_lo, g_cap = glyph_ids[src]
        for g in (g_lo, g_cap):
            key = (g, n_blanks)
            if key not in seen_collapse:
                seen_collapse.add(key)
                lines.append(f"    sub {g} {blanks} by {g};")
    lines.append("} collapse_zblank;")
    lines.append("")

    # Feature: calt (on by default in browsers & modern apps)
    lines.append("feature calt {")
    for lk_name in ctx_lookup_names:
        lines.append(f"    lookup {lk_name};")
    lines.append("    lookup collapse_zblank;")
    lines.append("} calt;")
    lines.append("")

    # Feature: ss12 (Highlight brainrot words in vibrant electric violet/magenta via COLRv0)
    lines.append("feature ss12 {")
    lines.append("    featureNames {")
    lines.append('        name "Highlight Brainrot (Color)";')
    lines.append("    };")
    seen_ss12: set[str] = set()
    for src, _, _, _ in entries:
        g_lo, g_cap = glyph_ids[src]
        for g in (g_lo, g_cap):
            if g not in seen_ss12:
                seen_ss12.add(g)
                lines.append(f"    sub {g} by {g}.colr;")
    lines.append("} ss12;")
    lines.append("")

    return "\n".join(lines)


def build() -> None:
    font_path, ofl_path = ensure_base_assets()
    entries = get_sorted_dictionary()
    print(f"Building Brainrot Sans with {len(entries)} curated brainrot entries...")

    # 1. Load base variable Geist font and instantiate static Regular (wght=400)
    base_font = TTFont(str(font_path))
    font = instantiateVariableFont(base_font, {"wght": 400})

    # Prepare an in-memory HarfBuzz face of the static base font for accurate kerning
    buf_io = io.BytesIO()
    font.save(buf_io)
    hb_blob = hb.Blob(buf_io.getvalue())
    hb_face = hb.Face(hb_blob)
    hb_font = hb.Font(hb_face)
    base_glyph_order = list(font.getGlyphOrder())

    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()
    glyph_order = list(font.getGlyphOrder())

    # 2. Add zero-width blank glyph `zblank`
    glyf["zblank"] = Glyph()
    hmtx.metrics["zblank"] = (0, 0)
    glyph_order.append("zblank")

    # 3. Build composite glyphs (`rot.<slug>`, `rot.<slug>.cap`) and color alternates (`.colr`)
    glyph_ids: dict[str, tuple[str, str]] = {}
    colr_glyphs: dict[str, list[tuple[str, int]]] = {}
    new_glyph_names: list[str] = ["zblank"]

    for src, tgt_lo, tgt_cap, cat in entries:
        slug = slugify(src)
        g_lo = f"rot.{slug}"
        g_cap = f"rot.{slug}.cap"
        # Palette index 0 = Electric Violet (single words), index 1 = Electric Magenta (phrases)
        palette_idx = 1 if cat == "phrase" else 0

        # Lowercase variant
        placements_lo, adv_lo = shape_for_components(hb_font, base_glyph_order, tgt_lo)
        glyph_lo, metric_lo = build_composite_glyph(glyph_set, glyf, placements_lo, adv_lo)
        glyf[g_lo] = glyph_lo
        hmtx.metrics[g_lo] = metric_lo
        glyph_order.append(g_lo)
        new_glyph_names.append(g_lo)

        # Color alternate for lowercase (identical fallback outline + COLRv0 layer)
        g_lo_colr = f"{g_lo}.colr"
        glyf[g_lo_colr] = copy.deepcopy(glyph_lo)
        hmtx.metrics[g_lo_colr] = metric_lo
        glyph_order.append(g_lo_colr)
        new_glyph_names.append(g_lo_colr)
        colr_glyphs[g_lo_colr] = [(g_lo, palette_idx)]

        # Capitalized variant (reuse g_lo if identical, e.g. "L take", "L", "NPC")
        if tgt_cap == tgt_lo:
            glyph_ids[src] = (g_lo, g_lo)
        else:
            placements_cap, adv_cap = shape_for_components(hb_font, base_glyph_order, tgt_cap)
            glyph_cap, metric_cap = build_composite_glyph(glyph_set, glyf, placements_cap, adv_cap)
            glyf[g_cap] = glyph_cap
            hmtx.metrics[g_cap] = metric_cap
            glyph_order.append(g_cap)
            new_glyph_names.append(g_cap)

            g_cap_colr = f"{g_cap}.colr"
            glyf[g_cap_colr] = copy.deepcopy(glyph_cap)
            hmtx.metrics[g_cap_colr] = metric_cap
            glyph_order.append(g_cap_colr)
            new_glyph_names.append(g_cap_colr)
            colr_glyphs[g_cap_colr] = [(g_cap, palette_idx)]

            glyph_ids[src] = (g_lo, g_cap)

    font.setGlyphOrder(glyph_order)

    # Update GDEF GlyphClassDef so all new glyphs are clean Base glyphs (class 1)
    if "GDEF" in font and font["GDEF"].table.GlyphClassDef is not None:
        class_defs = font["GDEF"].table.GlyphClassDef.classDefs
        for gn in new_glyph_names:
            class_defs[gn] = 1

    # 4. Update name table before adding CPAL/feaLib UI names
    update_name_table(font)

    # 5. Build GSUB (calt + ss12) and merge ahead of Geist's existing liga lookup
    orig_gsub = copy.deepcopy(font["GSUB"])
    fea_source = generate_fea(font, entries, glyph_ids)
    addOpenTypeFeaturesFromString(font, fea_source, tables=["GSUB"])
    new_gsub = font["GSUB"]
    font["GSUB"] = merge_gsub_prepend(orig_gsub, new_gsub)

    # 6. Build COLRv0 + CPAL v1 (Light & Dark electric violet/magenta palettes)
    # Palette 0 (Light background): high-contrast Electric Violet (#9333EA) & Electric Magenta (#C026D3)
    # Palette 1 (Dark background):  luminous Electric Violet (#C084FC) & Electric Magenta (#F0ABFC)
    palettes = [
        [hex_to_rgba("#9333EA"), hex_to_rgba("#C026D3")],
        [hex_to_rgba("#C084FC"), hex_to_rgba("#F0ABFC")],
    ]
    font["CPAL"] = buildCPAL(
        palettes,
        paletteTypes=[
            ColorPaletteType.USABLE_WITH_LIGHT_BACKGROUND,
            ColorPaletteType.USABLE_WITH_DARK_BACKGROUND,
        ],
        paletteLabels=["Electric Light", "Electric Dark"],
        paletteEntryLabels=["Brainrot Word (Violet)", "Brainrot Phrase (Magenta)"],
        nameTable=font["name"],
    )
    font["COLR"] = buildCOLR(colr_glyphs, version=0)

    # Ensure post table uses format 2.0 (supports arbitrary glyph names)
    font["post"].formatType = 2.0

    # 7. Export .ttf, .woff2, OFL.txt, and dictionary.json
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    ttf_path = DIST_DIR / "BrainrotSans-Regular.ttf"
    woff2_path = DIST_DIR / "BrainrotSans-Regular.woff2"

    font.save(str(ttf_path))

    # Reload TTF cleanly to write WOFF2
    woff_font = TTFont(str(ttf_path))
    woff_font.flavor = "woff2"
    woff_font.save(str(woff2_path))

    # Copy artifacts to docs/ and OFL.txt to repo root + docs/
    shutil.copy2(ttf_path, DOCS_DIR / ttf_path.name)
    shutil.copy2(woff2_path, DOCS_DIR / woff2_path.name)
    shutil.copy2(ofl_path, ROOT / "OFL.txt")
    shutil.copy2(ofl_path, DOCS_DIR / "OFL.txt")

    # Export canonical dictionary JSON for docs/ landing page & tests
    dict_payload = {
        "name": "Brainrot Sans",
        "version": "1.0.0",
        "entryCount": len(entries),
        "features": {
            "calt": "Live formal-English to brainrot contextual translation (on by default)",
            "ss12": "Highlight translated brainrot words & phrases in electric violet/magenta (COLRv0/CPAL)",
        },
        "palettes": {
            "light": {"index": 0, "word": "#9333EA", "phrase": "#C026D3"},
            "dark": {"index": 1, "word": "#C084FC", "phrase": "#F0ABFC"},
        },
        "entries": [
            {
                "source": src,
                "target": tgt_lo,
                "targetCap": tgt_cap,
                "category": cat,
                "glyph": glyph_ids[src][0],
                "glyphCap": glyph_ids[src][1],
            }
            for src, tgt_lo, tgt_cap, cat in entries
        ],
    }
    (DOCS_DIR / "dictionary.json").write_text(
        json.dumps(dict_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    ttf_kb = ttf_path.stat().st_size / 1024
    woff2_kb = woff2_path.stat().st_size / 1024
    print(f"Done! {len(entries)} rules, {len(font.getGlyphOrder())} total glyphs.")
    print(f"  TTF:   {ttf_path} ({ttf_kb:.1f} KB)")
    print(f"  WOFF2: {woff2_path} ({woff2_kb:.1f} KB)")
    print(f"  Copied fonts + OFL.txt + dictionary.json to {DOCS_DIR}")


if __name__ == "__main__":
    build()
