# Brainrot Sans

**A font that draws formal English as brainrot. No JavaScript, and the text underneath never changes.**

![A framed document split by a brass curtain rod. Left: We the People of the United States do establish this Constitution. Right: We the chat of the United States do establish this server rules.](docs/og-image.png)

**[Visit the exhibition →](https://edeyow.github.io/brainrot-sans/)**

Set any text in Brainrot Sans and 427 words and phrases change on screen. Copy it, search it or send it, and the original comes out.

| You type | They read |
| --- | --- |
| We the People of the United States | We the **chat** of the United States |
| Ladies and gentlemen, | **Chat**, |
| The Committee is strongly committed to returning inflation to its 2 percent objective. | The **groupchat** is **100% locked in** to returning **cooked prices** to its 2 percent **win condition**. |
| Remember, ignoring your obligations can result in serious penalties. | Remember, **ghosting** your **side quests** can result in serious **aura debt**. |
| conceived in Liberty, and dedicated to the proposition that all men are created equal | conceived in **main character energy**, and **locked in** to the **hot take** that all men are **cooked up** equal |

All 427 rules are in [`docs/dictionary.json`](docs/dictionary.json).

- **It checks the neighbors.** "lie" becomes "cap", but "client" and "unbelievable" stay as they are.
- **Capitals follow the sentence.** "We the People" gives a lowercase "chat". At the start of a sentence it's "Chat".
- **`ss12` highlights the swaps** in violet and magenta, with a light and a dark palette.

## Use it

[`BrainrotSans-Regular.woff2`](dist/BrainrotSans-Regular.woff2) for the web (97 KB) · [`BrainrotSans-Regular.ttf`](dist/BrainrotSans-Regular.ttf) for everything else

```css
@font-face {
  font-family: "Brainrot Sans";
  src: url("BrainrotSans-Regular.woff2") format("woff2");
}

.brainrot {
  font-family: "Brainrot Sans", sans-serif;
  font-feature-settings: "calt" 1;        /* add "ss12" 1 to highlight the swaps */
  font-palette: dark;                     /* highlight colors for a dark page, leave out on a light one */
  letter-spacing: 0;                      /* a swapped phrase is a single glyph, so spacing would skip it */
}

.formal {
  font-feature-settings: "calt" 0;        /* back to proper English */
}
```

In Chrome and Safari, a line break in the middle of a phrase turns it formal again.

## How it works

Each rule is an OpenType `calt` lookup, longest phrase first. It checks the letters around the word, swaps the first letter for one glyph that draws the whole replacement with proper kerning, and folds the remaining letters into it. The rules run before Geist's own ligatures, so the `ffi` in "official" can't hide a word.

## Build

You need [uv](https://docs.astral.sh/uv/). `build.py` downloads Geist if it isn't there.

```bash
uv run --with fonttools --with brotli --with uharfbuzz python build.py
uv run --with fonttools --with brotli --with uharfbuzz python test_font.py
```

To add a word, add a line to `RAW_DICTIONARY` in [`build.py`](build.py).

## License

[SIL Open Font License 1.1](OFL.txt). Based on [Geist](https://github.com/vercel/geist-font) by Vercel and basement.studio. A parody: no agency, senator or founding father was consulted.
