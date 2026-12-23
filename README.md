# Brainrot Sans

**An OpenType color font that translates formal English into internet / Gen-Z brainrot live as you type — with zero JavaScript.**

Type `"We the People of the United States... secure the Blessings of Liberty... establish this Constitution"` and watch the font itself render `"We the Chat of the United States... secure the Blessings of Main character energy... establish this Server rules"` — while the underlying text, selection, and clipboard stay 100% untouched formal English.

**[Live Interactive Playground & Specimen →](https://edeyow.github.io/brainrot-sans/)**

---

## Live Examples (Exact HarfBuzz Shaping Output)

### US Constitution Preamble
> **Raw text (`calt: 0`):**
> We the People of the United States, in Order to form a more perfect Union, establish Justice, insure domestic Tranquility, provide for the common defence, promote the general Welfare, and secure the Blessings of Liberty to ourselves and our Posterity, do ordain and establish this Constitution for the United States of America.
>
> **Brainrot Sans (`calt: 1`):**
> We the **Chat** of the United States, in Order to form a more **peak** Union, establish **Vibe check**, insure domestic **Chill vibes**, provide for the common defence, promote the general **Bag**, and secure the Blessings of **Main character energy** to ourselves and our Posterity, do ordain and establish this **Server rules** for the United States of America.

### Gettysburg Address
> **Raw text (`calt: 0`):**
> Four score and seven years ago our fathers brought forth on this continent, a new nation, conceived in Liberty, and dedicated to the proposition that all men are created equal. Now we are engaged in a great civil war, testing whether that nation, or any nation so conceived and so dedicated, can long endure. It is altogether fitting and proper that we should do this, and that government of the people, by the people, for the people, shall not perish from the earth.
>
> **Brainrot Sans (`calt: 1`):**
> Four score and seven years ago our **OGs** brought forth on this continent, a new **server**, conceived in **Main character energy**, and **locked in** to the **hot take** that all men are **cooked up** equal. Now we are engaged in a **goated** civil **beef**, **vibe checking** whether that **server**, or any **server** so conceived and so **locked in**, can long endure. It is altogether fitting and **valid** that we should do this, and that **mods** of the **chat**, by the **chat**, for the **chat**, shall not **get ratioed** from the earth.

### Hamlet
> **Raw text (`calt: 0`):**
> To be, or not to be, that is the question: Whether 'tis nobler in the mind to suffer the slings and arrows of outrageous fortune, or to take arms against a sea of troubles, and by opposing end them. To die, to sleep, no more. Thus conscience does make cowards of us all...
>
> **Brainrot Sans (`calt: 1`):**
> To be, or not to be, that is the question: Whether 'tis nobler in the mind to **tank** the slings and arrows of **unhinged** **RNG**, or to take arms against a sea of **skill issues**, and by **ratioing** end them. To die, to **log off**, no more. Thus **aura** does make **NPCs** of us all...

### Steve Jobs iPhone Keynote (2007)
> **Raw text (`calt: 0`):**
> Ladies and gentlemen, good morning! Every once in a while, a revolutionary product comes along that changes everything. Today, Apple is going to reinvent the phone. This is truly amazing, really incredible, and obviously the most impressive thing we have ever created. Pay attention, because this makes sense: it is beautiful, smart, and very good. Thank you!
>
> **Brainrot Sans (`calt: 1`):**
> **Chat**, **gm chat**! Every once in a while, a **generational** product comes along that changes everything. Today, Apple is going to reinvent the phone. This is **lowkey** **goated**, **fr fr** **unreal**, and **literally** the most **fire** thing we have ever **cooked up**. **Lock in chat**, because this **hits different**: it is **valid**, **big brain**, and **absolute cinema**. **Preciate you**!

---

## Features

- **168 curated word & multi-word phrase rules** sorted longest-first (see [`docs/dictionary.json`](docs/dictionary.json))
- **Case-aware matching** — lowercase stays lowercase (`good` → `peak`), Title Case & UPPERCASE preserve capitalization (`Good` → `Peak`, `In conclusion` → `Chat we’re cooked`)
- **Strict word-boundary guards** — `client`, `unbelievable`, `goodness`, `friendship`, `kingdom`, `workingman`, and `forward` are never partially mangled
- **Electric violet/magenta color highlights (`ss12`)** — `COLRv0` + `CPAL` v1 with native Light and Dark palettes (electric violet for single words, electric magenta for multi-word phrases)
- **Lightweight** — `52.5 KB` WOFF2 / `179.6 KB` TTF, based on static Geist Regular (400) with Geist's `GPOS` kerning and `liga` preserved

---

## Usage (CSS)

Download [`BrainrotSans-Regular.woff2`](dist/BrainrotSans-Regular.woff2) (web) or [`BrainrotSans-Regular.ttf`](dist/BrainrotSans-Regular.ttf) (desktop):

```css
@font-face {
  font-family: "Brainrot Sans";
  src:
    url("./BrainrotSans-Regular.woff2") format("woff2"),
    url("./BrainrotSans-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@font-palette-values --brainrot-light {
  font-family: "Brainrot Sans";
  base-palette: 0; /* Words: #9333EA · Phrases: #C026D3 */
}

@font-palette-values --brainrot-dark {
  font-family: "Brainrot Sans";
  base-palette: 1; /* Words: #C084FC · Phrases: #F0ABFC */
}

.brainrot {
  font-family: "Brainrot Sans", sans-serif;
  font-feature-settings: "calt" 1;            /* On by default */
}

.brainrot-highlighted {
  font-family: "Brainrot Sans", sans-serif;
  font-feature-settings: "calt" 1, "ss12" 1;  /* Electric violet/magenta COLR */
  font-palette: --brainrot-light;
}

@media (prefers-color-scheme: dark) {
  .brainrot-highlighted {
    font-palette: --brainrot-dark;
  }
}

.formal-only {
  font-feature-settings: "calt" 0;            /* Instant snap back to formal prose */
}
```

---

## How It Works (Zero JavaScript)

Brainrot Sans is a pure OpenType font — no JavaScript string replacement, no DOM mutation, and copy-paste always preserves the original formal English:

1. **`GSUB calt` Chaining Contextual Substitutions:** 168 longest-first contextual lookups are prepended ahead of Geist's `liga` lookup so standard ligatures (`fi`, `fl`, `ff`, `tt`) never break trigger words like `attention`, `beautiful`, or `excellent`, while regular non-translated words still receive full Geist ligatures.
2. **Word-Boundary `ignore sub` Guards:** Each rule is guarded by `ignore sub @LETTER <word>'` and `ignore sub <word>' @LETTER` (covering all alphabetic glyphs in the font's `cmap`), ensuring `"lie"` never fires inside `"client"` or `"unbelievable"`, `"good"` never fires inside `"goodness"`, and `"friend"` never fires inside `"friendship"`. Possessives (`"friend's"` → `"bro's"`, `"nation's"` → `"server's"`) work naturally.
3. **HarfBuzz-Kerned Composite Glyphs + Ligature Collapse:** Each replacement is compiled into a TrueType composite glyph (`rot.<id>`, `rot.<id>.cap`) using exact HarfBuzz kerning offsets from Geist Regular. Continuation characters `1..N-1` map to a zero-width `zblank` glyph and are immediately collapsed with a `LookupType 4` ligature into the single `rot.<id>` glyph—so multi-word phrases absorb interior spaces cleanly across Chromium, Firefox, and Safari/WebKit with zero phantom spacing.
4. **`COLRv0` + `CPAL` v1 (`ss12`):** Enabling Stylistic Set 12 (`"Highlight Brainrot (Color)"`) swaps every `rot.*` glyph to its `.colr` color alternate, highlighting words in electric violet and phrases in electric magenta with dedicated Light (`USABLE_WITH_LIGHT_BACKGROUND`) and Dark (`USABLE_WITH_DARK_BACKGROUND`) palettes.

---

## Sample Dictionary (168 Total Rules)

| Formal English | Brainrot Sans | Category |
| --- | --- | --- |
| `ladies and gentlemen` | `chat` | Phrase |
| `in conclusion` | `chat we’re cooked` | Phrase |
| `to be honest` | `ngl` | Phrase |
| `for example` | `like deadass` | Phrase |
| `i disagree` / `i agree` | `L take` / `real` | Phrase |
| `very good` / `makes sense` | `absolute cinema` / `hits different` | Phrase |
| `good` / `great` / `excellent` | `peak` / `goated` / `bussin` | Quality |
| `bad` / `terrible` / `awful` | `mid` / `cooked` / `L` | Quality |
| `really` / `truly` / `actually` | `fr fr` / `lowkey` / `deadass` | Discourse |
| `cannot` / `however` / `obviously` | `literally can’t` / `nah tho` / `literally` | Discourse |
| `lying` / `lie` / `truth` / `false` | `capping` / `cap` / `no cap` / `fake news` | Truth |
| `friend` / `friends` / `people` / `enemies` | `bro` / `homies` / `chat` / `opps` | People |
| `respect` / `charisma` / `reputation` | `aura` | Vibes |
| `suspicious` / `awkward` / `crazy` / `focused` | `sus` / `cringe` / `unhinged` / `locked in` | Vibes |
| `speaking` / `working` / `praising` | `yapping` / `cooking` / `glazing` | Action |
| `money` / `style` / `strategy` / `history` | `bread` / `drip` / `meta` / `lore` | Status |
| `constitution` / `government` / `nation` / `liberty` | `server rules` / `mods` / `server` / `main character energy` | Civics |
| `problem` / `mistake` / `victory` | `skill issue` / `massive L` / `massive W` | Civics |

Full 168-entry list: [`docs/dictionary.json`](docs/dictionary.json)

---

## Build & Verify Locally

`build.py` is completely self-contained (it uses `../_base-fonts/Geist-Variable.ttf` if available, or automatically downloads `Geist[wght].ttf` and `OFL.txt` from Google Fonts GitHub):

```bash
# Build dist/BrainrotSans-Regular.ttf, .woff2, and docs/ artifacts
uv run --with fonttools --with brotli --with uharfbuzz python build.py

# Run HarfBuzz verification suite (all 168 entries, case variants, 84 boundary controls, ss12/COLR, presets)
uv run --with fonttools --with brotli --with uharfbuzz python test_font.py
```

---

## License & Credits

Licensed under the **SIL Open Font License 1.1** ([`OFL.txt`](OFL.txt)).
Built on [Geist](https://github.com/vercel/geist-font) by Vercel & Basement.studio.
