# Brainrot Sans

**An OpenType color font that translates formal English into internet / Gen-Z brainrot live as you type — with zero JavaScript.**

Type `"We the People of the United States... secure the Blessings of Liberty... establish this Constitution"` and watch the font itself render `"We the chat of the United States... secure the Blessings of main character energy... establish this server rules"` — with **427 curated word & phrase rules**, **smooth sentence-flow capitalization**, and **electric violet/magenta `COLRv0` highlights**, while the underlying text, selection, and clipboard stay 100% untouched formal English.

**[Live Interactive Playground & US Government Feed →](https://edeyow.github.io/brainrot-sans/)**

---

## Live Examples (Exact HarfBuzz Shaping Output)

### `@federalreserve` — FOMC Statement
> **Raw text (`calt: 0`):**
> Recent indicators suggest that economic activity has continued to expand at a solid pace. Inflation remains somewhat elevated, and the Committee is strongly committed to returning inflation to its 2 percent objective. In assessing the appropriate stance of monetary policy, the Committee will continue to monitor incoming information for the economic outlook. We are prepared to adjust policy if risks emerge.
>
> **Brainrot Sans (`calt: 1`):**
> Recent indicators suggest that **bread** activity has continued to expand at a solid pace. **Cooked prices** remains somewhat **tweaking**, and the **groupchat** is **100% locked in** to returning **cooked prices** to its 2 percent **win condition**. In assessing the appropriate stance of **money printer meta**, the **groupchat** will continue to **lurk on** incoming **lore** for the **bread** **vibe forecast**. We are prepared to adjust **patch notes** if **red flags** emerge.

### `@IRSnews` — Tax Season Reminder
> **Raw text (`calt: 0`):**
> Attention taxpayers: the federal tax deadline is approaching fast. Please review your financial records, report all income accurately, and avoid common mistakes that can delay your refund. If you need assistance, our official website has helpful guidance. Remember, ignoring your obligations can result in serious penalties.
>
> **Brainrot Sans (`calt: 1`):**
> **Yo chat pay up**: the federal **fanum tax** **final boss** is approaching fast. Please review your **bread** records, report all **bread** accurately, and avoid common **massive Ls** that can delay your **cashback**. If you need **a carry**, our **mod** website has helpful guidance. Remember, **ghosting** your **side quests** can result in serious **aura debt**.

### `@WhiteHouse` — Official Statement
> **Raw text (`calt: 0`):**
> Today, the President delivered a historic statement on the economy, national security, and bipartisan legislation in Congress. Our administration is working tirelessly for citizens and taxpayers across the nation. Make no mistake: our strategy is delivering real progress, lowering taxes, and defending American freedom.
>
> **Brainrot Sans (`calt: 1`):**
> Today, the **sigma** delivered a **canon** **yap session** on the **bread supply**, **server defense**, and **cross-server** **new patch** in **the groupchat**. Our **mod team** is **cooking** tirelessly for **chat** and **subscribers** across the **server**. **No cap**: our **meta** is delivering real **motion**, lowering **fanum tax**, and **glazing** American **main character energy**.

### US Constitution Preamble
> **Raw text (`calt: 0`):**
> We the People of the United States, in Order to form a more perfect Union, establish Justice, insure domestic Tranquility, provide for the common defence, promote the general Welfare, and secure the Blessings of Liberty to ourselves and our Posterity, do ordain and establish this Constitution for the United States of America.
>
> **Brainrot Sans (`calt: 1`):**
> We the **chat** of the United States, in Order to form a more **peak** Union, establish **vibe check**, insure domestic **chill vibes**, provide for the common defence, promote the general **bag**, and secure the Blessings of **main character energy** to ourselves and our Posterity, do ordain and establish this **server rules** for the United States of America.

### Gettysburg Address
> **Raw text (`calt: 0`):**
> Four score and seven years ago our fathers brought forth on this continent, a new nation, conceived in Liberty, and dedicated to the proposition that all men are created equal. Now we are engaged in a great civil war, testing whether that nation, or any nation so conceived and so dedicated, can long endure. It is altogether fitting and proper that we should do this, and that government of the people, by the people, for the people, shall not perish from the earth.
>
> **Brainrot Sans (`calt: 1`):**
> Four score and seven years ago our **OGs** brought forth on this continent, a new **server**, conceived in **main character energy**, and **locked in** to the **hot take** that all men are **cooked up** equal. Now we are engaged in a **goated** civil **beef**, **vibe checking** whether that **server**, or any **server** so conceived and so **locked in**, can long endure. It is altogether fitting and **valid** that we should do this, and that **mods** of the **chat**, by the **chat**, for the **chat**, shall not **get ratioed** from the earth.

---

## Features

- **427 curated word & multi-word phrase rules** sorted longest-first across 9 categories (see [`docs/dictionary.json`](docs/dictionary.json))
- **Smooth sentence-flow capitalization** — mid-sentence capitalized words (`We the People`, `Blessings of Liberty`, `the Committee`, `in Congress`) flow naturally in lowercase, while sentence starts (`People of...`, `Breaking news!`, `Done. Good...`) preserve proper capitalization
- **Strict word-boundary guards** — `client`, `unbelievable`, `goodness`, `friendship`, `kingdom`, `workingman`, `taxation`, and `forward` are never partially mangled
- **Single-glyph ligature collapse** — multi-word phrases collapse into a single `rot.*` ligature glyph, eliminating phantom space gaps across Chromium, Firefox, and Safari/WebKit
- **Electric violet/magenta color highlights (`ss12`)** — `COLRv0` + `CPAL` v1 with native Light and Dark palettes (electric violet for single words, electric magenta for multi-word phrases)
- **Compact** — `96.6 KB` WOFF2 / `392.7 KB` TTF (2,658 glyphs), based on static Geist Regular (400) with Geist's `GPOS` kerning and `liga` preserved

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
  font-palette: light;
  font-palette: --brainrot-light;
}

@media (prefers-color-scheme: dark) {
  .brainrot-highlighted {
    font-palette: dark;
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

1. **`GSUB calt` Chaining Contextual Substitutions:** 427 longest-first contextual lookups are prepended ahead of Geist's `liga` lookup so standard ligatures (`fi`, `fl`, `ff`, `tt`) never break trigger words like `attention`, `inflation`, `official`, `beautiful`, or `excellent`, while regular non-translated words still receive full Geist ligatures.
2. **Smooth Mid-Sentence Capitalization (`@MID_PREV space`):** A contextual backtrack rule checks whether a capitalized word sits mid-sentence (preceded by a letter, prior translated word, comma, or semicolon + space) and routes it to the smooth lowercase replacement, keeping sentence starts properly capitalized.
3. **Word-Boundary `ignore sub` Guards:** Each rule is guarded by `ignore sub @LETTER <word>'` and `ignore sub <word>' @LETTER` (covering all alphabetic glyphs in the font's `cmap`), ensuring `"lie"` never fires inside `"client"` or `"unbelievable"`, `"good"` never fires inside `"goodness"`, and `"tax"` never fires inside `"taxation"`. Possessives (`"friend's"` → `"bro's"`, `"nation's"` → `"server's"`) work naturally.
4. **HarfBuzz-Kerned Composite Glyphs + Ligature Collapse:** Each replacement is compiled into a TrueType composite glyph (`rot.<id>`, `rot.<id>.cap`) using exact HarfBuzz kerning offsets from Geist Regular. Continuation characters `1..N-1` map to `zblank` and immediately collapse via a `LookupType 4` ligature into the single `rot.<id>` glyph—absorbing interior spaces cleanly across Chromium, Firefox, and Safari/WebKit.
5. **`COLRv0` + `CPAL` v1 (`ss12`):** Enabling Stylistic Set 12 (`"Highlight Brainrot (Color)"`) swaps every `rot.*` glyph to its `.colr` color alternate, highlighting words in electric violet and phrases in electric magenta with dedicated Light and Dark palettes.

---

## Sample Dictionary (427 Total Rules)

| Formal English | Brainrot Sans | Category |
| --- | --- | --- |
| `ladies and gentlemen` / `in conclusion` | `chat` / `chat we’re cooked` | Phrase |
| `attention taxpayers` / `breaking news` | `yo chat pay up` / `yo chat wake up` | Phrase |
| `monetary policy` / `federal reserve` | `money printer meta` / `money printer` | Phrase |
| `national security` / `executive order` | `server defense` / `admin command` | Phrase |
| `to be honest` / `make no mistake` | `ngl` / `no cap` | Phrase |
| `very good` / `makes sense` / `i disagree` | `absolute cinema` / `hits different` / `L take` | Phrase |
| `constitution` / `government` / `congress` | `server rules` / `mods` / `the groupchat` | Civics |
| `inflation` / `taxes` / `tariffs` / `penalties` | `cooked prices` / `fanum tax` / `aura debt` | Civics |
| `president` / `secretary` / `scientists` | `sigma` / `head mod` / `big brains` | People |
| `good` / `great` / `excellent` / `bad` | `peak` / `goated` / `bussin` / `mid` | Quality |
| `really` / `truly` / `actually` / `cannot` | `fr fr` / `lowkey` / `deadass` / `literally can’t` | Discourse |
| `statement` / `evidence` / `rumors` / `lies` | `yap session` / `receipts` / `tea` / `caps` | Truth |
| `respect` / `elevated` / `outraged` / `focused` | `aura` / `tweaking` / `crashing out` / `locked in` | Vibes |
| `speaking` / `working` / `praising` / `ignoring` | `yapping` / `cooking` / `glazing` / `ghosting` | Action |
| `deadline` / `mission` / `strategy` / `history` | `final boss` / `main quest` / `meta` / `lore` | Status |

Full 427-entry list: [`docs/dictionary.json`](docs/dictionary.json)

---

## Build & Verify Locally

`build.py` is completely self-contained (it uses `../_base-fonts/Geist-Variable.ttf` if available, or automatically downloads `Geist[wght].ttf` and `OFL.txt` from Google Fonts GitHub):

```bash
# Build dist/BrainrotSans-Regular.ttf, .woff2, and docs/ artifacts
uv run --with fonttools --with brotli --with uharfbuzz python build.py

# Run HarfBuzz verification suite (all 427 entries, smooth case flow, 89 boundary controls, ss12/COLR, presets & US Gov posts)
uv run --with fonttools --with brotli --with uharfbuzz python test_font.py
```

---

## License & Credits

Licensed under the **SIL Open Font License 1.1** ([`OFL.txt`](OFL.txt)).
Built on [Geist](https://github.com/vercel/geist-font) by Vercel & Basement.studio.
