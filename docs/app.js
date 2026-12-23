/* Controls only. The font does every translation, and nothing here edits a word.
   Two things about displayed text can change: the kind of space inside a phrase,
   and where the lines break inside a frame. */
(() => {
  'use strict';

  const root = document.documentElement;
  const $ = (id) => document.getElementById(id);
  const all = (selector, from = document) => [...from.querySelectorAll(selector)];
  const clamp = (n, low, high) => Math.min(high, Math.max(low, n));
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const NBSP = '\u00a0';

  const editor = $('editor');
  const specimen = $('specimen');
  const toast = $('toast');

  /* The collection. `open` is set large, and the curtain rests before its last word. */
  const WORKS = {
    constitution: {
      open: 'We the People',
      plaque: 'The US Constitution, 1787',
      text: 'We the People of the United States, in Order to form a more perfect Union, establish Justice, insure domestic Tranquility, provide for the common defence, promote the general Welfare, and secure the Blessings of Liberty to ourselves and our Posterity, do ordain and establish this Constitution for the United States of America.',
    },
    gettysburg: {
      open: 'Four score and seven years ago our fathers',
      plaque: 'The Gettysburg Address, 1863',
      text: 'Four score and seven years ago our fathers brought forth on this continent, a new nation, conceived in Liberty, and dedicated to the proposition that all men are created equal. Now we are engaged in a great civil war, testing whether that nation, or any nation so conceived and so dedicated, can long endure. It is altogether fitting and proper that we should do this, and that government of the people, by the people, for the people, shall not perish from the earth.',
    },
    hamlet: {
      open: 'To be, or not to be,',
      plaque: 'Hamlet, act 3, scene 1',
      text: "To be, or not to be, that is the question: Whether 'tis nobler in the mind to suffer the slings and arrows of outrageous fortune, or to take arms against a sea of troubles, and by opposing end them. To die, to sleep, no more. Thus conscience does make cowards of us all, and enterprises of great pitch and moment lose the name of action.",
    },
    keynote: {
      plaque: 'After a Steve Jobs keynote, 2007',
      text: 'Ladies and gentlemen, good morning! Every once in a while, a revolutionary product comes along that changes everything. Today, Apple is going to reinvent the phone. This is truly amazing, really incredible, and obviously the most impressive thing we have ever created. Pay attention, because this makes sense: it is beautiful, smart, and very good. Thank you!',
    },
    resignation: {
      plaque: 'Resignation email, unsent',
      text: 'Hello colleagues, to be honest, I have been working very hard for this company, and I have immense respect for my friends here. However, there is a serious problem with our current strategy, and regarding the terrible decisions being made, I disagree. For example, praising mediocre work while calling honest feedback a weird mistake is crazy. In conclusion, I cannot continue in this boring environment. Best regards, and goodbye.',
    },
    abstract: {
      plaque: 'Academic abstract, unpublished',
      text: 'In this paper, we examine whether artificial intelligence is actually intelligent or merely mediocre. For example, our history shows that many people believe obvious lies, creating a major crisis for citizens and leaders alike. Our results are very impressive, clearly proving that focused teams achieve victory while lazy opponents face a serious error. In conclusion, this work is truly excellent.',
    },
  };

  // The dispatches are written once, in Room II, and read from there.
  const DISPATCHES = {
    whitehouse: { open: 'Today, the President', handle: '@WhiteHouse', after: 'the White House' },
    fed: { open: 'Recent indicators suggest that economic', handle: '@federalreserve', after: 'the Federal Reserve' },
    nasa: { open: 'Breaking news! Our scientists', handle: '@NASA', after: 'NASA' },
    irs: { open: 'Attention taxpayers: the federal tax', handle: '@IRSnews', after: 'the IRS' },
    state: { open: 'Earlier today, the Secretary', handle: '@StateDept', after: 'the State Department' },
    nps: { open: 'Public statement for all visitors:', handle: '@NatlParkService', after: 'the National Park Service' },
  };
  for (const [id, item] of Object.entries(DISPATCHES)) {
    WORKS[id] = {
      ...item,
      gov: true,
      plaque: `Sample dispatch, after ${item.after}`,
      text: $(`post-${id}`).textContent.replace(/\s+/g, ' ').trim(),
    };
  }

  const isOn = (feature) => root.dataset[feature] !== 'off';
  const plain = (text) => text.replaceAll(NBSP, ' ');

  /* Spaces */

  // A line break inside "very good" would undo the swap, and "People" at a line start
  // would look like a new sentence to the font. No-break spaces prevent both.
  let entries = [];
  let phrases = [];
  let triggers = null;

  function join(line) {
    let text = plain(line);
    if (!triggers) return text;
    text = text.replace(triggers, (m) => (/^ \p{Lu}/u.test(m) ? NBSP + m.slice(1) : m));
    return phrases.reduce((t, re) => t.replace(re, (m) => m.replaceAll(' ', NBSP)), text);
  }

  // Firefox shapes across a no-break space only when the line has an ordinary space too.
  const hold = (text) => text.split('\n').map((line) => {
    const joined = join(line);
    return joined.includes(' ') ? joined : plain(line);
  }).join('\n');
  const cell = (text) => {
    const joined = join(text);
    return joined.includes(NBSP) ? `${joined} ` : joined;
  };

  /* Typesetting inside a frame */

  const probe = document.createElement('span');
  probe.setAttribute('aria-hidden', 'true');
  probe.style.cssText = 'position:fixed;top:0;left:0;visibility:hidden;white-space:nowrap;font-size:100px';
  document.body.append(probe);

  // Width of each word in both voices, in em.
  function measure(line) {
    const words = line.split(' ');
    const widths = ['plain', 'rot'].map((voice) => {
      probe.className = voice;
      probe.textContent = `${line} `;
      const range = document.createRange();
      let at = 0;
      return words.map((word) => {
        range.setStart(probe.firstChild, at);
        range.setEnd(probe.firstChild, at + word.length);
        at += word.length + 1;
        return range.getBoundingClientRect().width / 100;
      });
    });
    probe.textContent = '';
    return words.map((text, i) => ({ text, plain: widths[0][i], rot: widths[1][i] }));
  }

  const SPACE = 0.25;

  // Breaks lines where both voices fit, so line 3 holds the same words in each layer.
  // Picks the fewest lines, then the most even right edge.
  function breakLines(words, width) {
    const best = Array(words.length + 1).fill(null);
    best[words.length] = { cost: 0 };
    for (let i = words.length - 1; i >= 0; i -= 1) {
      let formal = -SPACE;
      let rotted = -SPACE;
      for (let j = i; j < words.length; j += 1) {
        formal += words[j].plain + SPACE;
        rotted += words[j].rot + SPACE;
        if (Math.max(formal, rotted) > width) break;
        const rest = best[j + 1];
        if (!rest) continue;
        const slack = j === words.length - 1 ? 0 : ((width - formal) ** 2 + (width - rotted) ** 2) / width ** 2;
        const cost = rest.cost + slack + 1000;
        if (!best[i] || cost < best[i].cost) best[i] = { cost, end: j + 1 };
      }
    }
    if (!best[0]) return null;
    const lines = [];
    for (let i = 0; i < words.length; i = best[i].end) lines.push(words.slice(i, best[i].end));
    return lines;
  }

  // The opening words go as large as they can in `rows` lines.
  function setOpening(words, width, limit, rows) {
    const total = words.reduce((sum, w) => sum + Math.max(w.plain, w.rot) + SPACE, 0);
    for (let size = Math.min(limit, (width * rows) / total); size > 12; size *= 0.98) {
      const lines = breakLines(words, width / size);
      if (lines && lines.length <= rows) return { size, lines };
    }
    return null;
  }

  class Sheet {
    constructor(el) {
      this.el = el;
      this.layer = el.querySelector('.layer');
      this.voices = all('.layer p', el);
      this.rod = el.querySelector('.rod');
      this.rest = 46;
      this.value = 46;
      this.moved = false;
      this.listen();
      // Refitting changes the size being observed, so it waits for the next frame.
      new ResizeObserver(() => requestAnimationFrame(() => {
        if (el.clientWidth === this.width && el.clientHeight === this.height) return;
        const follow = !this.moved && this.value === this.rest;
        this.fit();
        if (follow) this.cut(this.rest);
      })).observe(el);
    }

    get split() { return !this.el.classList.contains('sheet--single'); }

    set(text, open = '') {
      const paragraphs = hold(text).split('\n').map((line) => (line.trim() ? measure(line.trim()) : null));
      const count = open ? join(open).split(' ').length : 0;
      this.opening = count ? paragraphs[0].splice(0, count) : null;
      this.paragraphs = paragraphs;
      this.fit();
    }

    fit() {
      if (!this.paragraphs) return;
      const { el } = this;
      this.width = el.clientWidth;
      this.height = el.clientHeight;
      const style = getComputedStyle(this.layer);
      const left = parseFloat(style.paddingLeft);
      const inCard = el.id === 'card-sheet';
      const width = (this.width - left * 2) * 0.985;
      const height = (inCard ? this.height : parseFloat(getComputedStyle(el).minHeight) - 10) - parseFloat(style.paddingTop) * 2;
      const leading = inCard ? 1.36 : 1.42;
      const max = inCard ? this.width * 0.105 : clamp(13 + this.width * 0.038, 18, 48);
      const min = inCard ? Math.max(8, this.width * 0.0165) : 16.5;
      const short = this.opening && this.opening.reduce((sum, w) => sum + w.plain, 0) < 11;
      const rows = short ? 1 : this.width < 620 ? 3 : 2;

      const layOut = (size) => {
        const opening = this.opening && setOpening(this.opening, width, size * (short ? 4.2 : 2.3), rows);
        if (this.opening && !opening) return null;
        let used = opening ? opening.lines.length * opening.size * 1.04 + size * 0.5 : 0;
        const body = [];
        for (const words of this.paragraphs) {
          const lines = words ? breakLines(words, width / size) : [];
          if (!lines) return null;
          used += words ? lines.length * size * leading : size * 0.7;
          body.push(lines);
        }
        return { size, opening, body, used };
      };

      let low = min;
      let high = max;
      let layout = layOut(low);
      while (high - low > 0.25) {
        const size = (low + high) / 2;
        const attempt = layOut(size);
        if (attempt && attempt.used <= height) { layout = attempt; low = size; } else high = size;
      }
      this.cropped = false;
      if (!layout) {
        // One word is wider than the frame even at the smallest size. Let the browser wrap it.
        this.voices.forEach((p) => {
          p.style.fontSize = `${min}px`;
          p.style.overflowWrap = 'anywhere';
          p.textContent = [this.opening, ...this.paragraphs].map((words) => (words || []).map((w) => w.text).join(' ')).join(' ');
        });
        this.cropped = inCard && this.voices[0].offsetHeight > height;
        return;
      }
      if (inCard && layout.used > height) this.crop(layout, Math.floor(height / (layout.size * leading)));
      this.paint(layout, leading);
      this.rest = this.findRest(layout, left);
    }

    crop(layout, rows) {
      this.cropped = true;
      const kept = [];
      let room = rows;
      for (const lines of layout.body) {
        kept.push(lines.slice(0, room));
        room -= Math.max(lines.length, 1);
        if (room <= 0) break;
      }
      while (kept.length > 1 && !kept.at(-1).length) kept.pop();
      const last = kept.at(-1).at(-1);
      if (last) last[last.length - 1] = { ...last.at(-1), text: `${last.at(-1).text.replace(/[\s.,;:!?]+$/, '')}…` };
      layout.body = kept;
    }

    paint({ size, opening, body }, leading) {
      const line = (words) => {
        const span = document.createElement('span');
        span.className = 'line';
        // The trailing space never shows. It is the ordinary space Firefox needs.
        span.textContent = `${words.map((w) => w.text).join(' ')} `;
        return span;
      };
      for (const p of this.voices) {
        p.style.cssText = `font-size:${size}px;line-height:${leading}`;
        const parts = [];
        if (opening) {
          const span = document.createElement('span');
          span.className = 'open';
          span.style.cssText = `font-size:${opening.size}px;margin-bottom:${size * 0.5}px`;
          span.append(...opening.lines.map(line));
          parts.push(span);
        }
        for (const lines of body) {
          if (lines.length) parts.push(...lines.map(line));
          else {
            const gap = document.createElement('span');
            gap.style.cssText = `display:block;height:${size * 0.7}px`;
            parts.push(gap);
          }
        }
        p.replaceChildren(...parts);
      }
      this.el.classList.add('is-set');
    }

    // Just before the last opening word, if the font changes it: "We the | chat".
    findRest({ opening }, left) {
      if (!opening) return 46;
      const words = opening.lines.at(-1);
      const last = words.at(-1);
      if (Math.abs(last.plain - last.rot) < 0.02) return 46;
      const line = words.map((w) => w.text).join(' ');
      probe.className = 'plain';
      probe.textContent = `${line} `;
      const range = document.createRange();
      range.setStart(probe.firstChild, 0);
      range.setEnd(probe.firstChild, line.length - last.text.split(NBSP).at(-1).length);
      const before = range.getBoundingClientRect().width / 100;
      probe.textContent = '';
      return clamp(((left + (before - SPACE / 2) * opening.size) / this.width) * 100, 6, 94);
    }

    cut(value, glide) {
      this.value = clamp(value, 0, 100);
      const { el, rod } = this;
      if (glide && !calm.matches) el.dataset.glide = glide;
      else delete el.dataset.glide;
      el.style.setProperty('--cut', `${this.value}%`);
      const formal = Math.round(this.value);
      rod.setAttribute('aria-valuenow', formal);
      rod.setAttribute('aria-valuetext', `${formal}% formal, ${100 - formal}% brainrot`);
    }

    // The visitor moved it. That outranks the opening, but a press or a scroll does not.
    take(value, glide) {
      this.moved = true;
      endIntro();
      this.cut(value, glide);
    }

    listen() {
      const { el, rod } = this;
      let drag = null;
      const at = (e) => {
        const box = el.getBoundingClientRect();
        return ((e.clientX - drag.offset - box.left - el.clientLeft) / el.clientWidth) * 100;
      };

      el.addEventListener('pointerdown', (e) => {
        if (e.button || !this.split) return;
        const box = rod.getBoundingClientRect();
        const onRod = rod.contains(e.target);
        drag = { id: e.pointerId, x: e.clientX, offset: onRod ? e.clientX - box.left - box.width / 2 : 0, moved: false, tap: !onRod };
        el.setPointerCapture(e.pointerId);
        rod.focus({ preventScroll: true });
        // A finger may be starting a scroll, so touch waits for a sideways move or a tap.
        if (drag.tap && e.pointerType !== 'touch') this.take(at(e), 'quick');
      });
      el.addEventListener('pointermove', (e) => {
        if (!drag || e.pointerId !== drag.id) return;
        if (!drag.moved && Math.abs(e.clientX - drag.x) < 3) return;
        drag.moved = true;
        this.take(at(e));
      });
      el.addEventListener('pointerup', (e) => {
        if (drag?.tap && !drag.moved && e.pointerType === 'touch') this.take(at(e), 'quick');
        drag = null;
      });
      el.addEventListener('pointercancel', () => { drag = null; });

      rod.addEventListener('keydown', (e) => {
        const steps = { ArrowLeft: -2, ArrowDown: -2, ArrowRight: 2, ArrowUp: 2, PageDown: -10, PageUp: 10, Home: -100, End: 100 };
        if (!(e.key in steps) || e.altKey || e.ctrlKey || e.metaKey) return;
        e.preventDefault();
        this.take(this.value + steps[e.key], 'quick');
      });
    }
  }

  /* The opening */

  // The room is formal for a moment, then the curtain draws itself back once.
  let introTimer;
  function endIntro() {
    clearTimeout(introTimer);
    delete root.dataset.intro;
  }
  function stepIntro(n) {
    if (n > 4) return endIntro();
    root.dataset.intro = n;
    introTimer = setTimeout(stepIntro, 260, n + 1);
  }

  /* Room I */

  const hero = new Sheet($('hero-sheet'));

  function hang(id) {
    const work = WORKS[id];
    endIntro();
    hero.set(work.text, work.open);
    hero.moved = false;
    hero.cut(isOn('calt') ? hero.rest : 100, 'slow');

    all('#works button').forEach((b) => {
      b.setAttribute('aria-pressed', String('gov' in b.dataset ? Boolean(work.gov) : b.dataset.work === id));
    });
    all('#accounts button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.work === id)));
    $('accounts').hidden = !work.gov;
    if (work.gov) $('label-handle').textContent = work.handle;
    all('[data-label]').forEach((label) => { label.hidden = label.dataset.label !== (work.gov ? 'gov' : id); });
  }

  for (const list of ['works', 'accounts']) {
    $(list).addEventListener('click', (e) => {
      const button = e.target.closest('[data-work]');
      if (button) hang(button.dataset.work);
    });
  }

  /* Switches */

  function setFeature(feature, on, source) {
    // Translated text has a different length, so hold the line being read in place.
    const rail = document.querySelector('.rail');
    const local = source && !rail.contains(source);
    const anchor = local
      ? source
      : window.scrollY > 40 && document.elementFromPoint(innerWidth / 2, rail.offsetHeight + 24);
    const before = anchor ? anchor.getBoundingClientRect().top : 0;

    root.dataset[feature] = on ? 'on' : 'off';
    all(`[data-toggle="${feature}"]`).forEach((b) => b.setAttribute('aria-pressed', String(on)));
    if (feature === 'calt') {
      endIntro();
      hero.moved = false;
      hero.cut(on ? hero.rest : 100, 'slow');
      delete root.dataset.spin;
      void root.offsetWidth;
      root.dataset.spin = '';
    }
    holdEditor();
    updateCount();

    if (anchor) {
      const delta = anchor.getBoundingClientRect().top - before;
      if (delta) window.scrollBy({ top: delta, behavior: 'instant' });
    }
  }

  all('[data-toggle]').forEach((button) => {
    button.addEventListener('click', () => {
      const feature = button.dataset.toggle;
      setFeature(feature, !isOn(feature), button);
    });
  });

  const nocturne = $('nocturne');
  const systemDark = matchMedia('(prefers-color-scheme: dark)');

  function setTheme(theme) {
    root.dataset.theme = theme;
    nocturne.setAttribute('aria-pressed', String(theme === 'dark'));
    document.querySelector('meta[name="theme-color"]').content = theme === 'dark' ? '#11100E' : '#F6F3EC';
  }
  function savedTheme() {
    try { return localStorage.getItem('brainrot-theme'); } catch { return null; }
  }

  setTheme(root.dataset.theme || (systemDark.matches ? 'dark' : 'light'));
  nocturne.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('brainrot-theme', next); } catch { /* private mode */ }
    if (!document.startViewTransition || calm.matches) {
      setTheme(next);
      return;
    }
    // Fades the room as one picture. A second click skips the first fade, which is fine.
    document.startViewTransition(() => setTheme(next)).ready.catch(() => {});
  });
  systemDark.addEventListener('change', (e) => {
    if (!savedTheme()) setTheme(e.matches ? 'dark' : 'light');
  });

  /* Floor plan */

  const plan = $('plan');
  const rooms = all('a', plan).map((link) => ({ link, room: $(link.hash.slice(1)) }));
  let here = null;

  function locate() {
    const eye = innerHeight * 0.42;
    const tops = rooms.map(({ room }) => room.getBoundingClientRect().top);
    let i = tops.findLastIndex((top) => top <= eye);
    if (i < 0) i = 0;
    const end = tops[i + 1] ?? root.getBoundingClientRect().bottom;
    const through = clamp((eye - tops[i]) / (end - tops[i]), 0.08, 0.96);
    const { link } = rooms[i];
    const box = link.parentElement;
    plan.style.setProperty('--here', `${box.offsetLeft + box.offsetWidth * through}px`);
    if (link !== here) {
      here?.removeAttribute('aria-current');
      link.setAttribute('aria-current', 'true');
      here = link;
    }
  }

  let queued = false;
  function queueLocate() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; locate(); });
  }
  addEventListener('scroll', queueLocate, { passive: true });
  addEventListener('resize', queueLocate);

  /* Toast and clipboard */

  let toastTimer;
  function say(message, { quote, link } = {}) {
    toast.replaceChildren(message);
    if (quote) {
      const q = document.createElement('q');
      q.textContent = quote;
      toast.append(q);
    }
    if (link) {
      const a = document.createElement('a');
      a.href = link.href;
      a.textContent = link.text;
      toast.append(a);
    }
    toast.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('is-on'), 4400);
  }

  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // The async clipboard is missing on plain http and file pages.
      const active = document.activeElement;
      const box = document.createElement('textarea');
      box.value = text;
      box.style.cssText = 'position:fixed;top:0;opacity:0';
      document.body.append(box);
      box.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch { /* reported by the caller */ }
      box.remove();
      active?.focus({ preventScroll: true });
      return ok;
    }
  }

  function flash(el) {
    el.classList.remove('is-hit');
    void el.offsetWidth;
    el.classList.add('is-hit');
  }

  /* Gallery Desk */

  // Same length in and out, so the caret stays where it was.
  function holdEditor() {
    const now = editor.value;
    const want = isOn('calt') ? hold(now) : plain(now);
    if (want === now) return;
    if (document.activeElement !== editor) {
      editor.value = want;
      return;
    }
    const { selectionStart, selectionEnd, selectionDirection } = editor;
    let from = 0;
    let to = now.length;
    while (want[from] === now[from]) from += 1;
    while (want[to - 1] === now[to - 1]) to -= 1;
    editor.setSelectionRange(from, to);
    // insertText keeps the undo history, which setting .value would clear.
    if (!document.execCommand('insertText', false, want.slice(from, to))) editor.value = want;
    editor.setSelectionRange(selectionStart, selectionEnd, selectionDirection);
  }

  // Counts the rules the font will apply, in the font's own order, on a throwaway copy.
  function countSwaps(text) {
    let n = 0;
    let rest = text;
    let lower = text.toLowerCase();
    for (const { source, re } of entries) {
      if (!lower.includes(source)) continue;
      const next = rest.replace(re, () => { n += 1; return '\u0000'; });
      if (next !== rest) { rest = next; lower = rest.toLowerCase(); }
    }
    return n;
  }

  const plural = (n, word) => `${n.toLocaleString('en-US')} ${word}${n === 1 ? '' : 's'}`;

  function updateCount() {
    const text = plain(editor.value);
    const words = (text.match(/\S+/g) || []).length;
    const parts = [plural(words, 'word'), plural(text.length, 'character')];
    if (entries.length) parts.push(plural(isOn('calt') ? countSwaps(text) : 0, 'swap'));
    $('count').textContent = parts.join(', ');
  }

  const onDesk = () => Object.values(WORKS).find((work) => work.text === plain(editor.value).trim());
  const untitled = `Untitled, ${new Date().getFullYear()}`;

  function onEdit() {
    updateCount();
    const work = onDesk();
    all('[data-preset]').forEach((b) => b.setAttribute('aria-pressed', String(WORKS[b.dataset.preset] === work)));
    $('plaque-text').placeholder = work ? work.plaque : untitled;
  }

  function place(text) {
    editor.value = isOn('calt') ? hold(text) : text;
    editor.scrollTop = 0;
    onEdit();
  }

  let lastText = '';
  editor.addEventListener('input', (e) => {
    const history = /^history(Undo|Redo)$/.exec(e.inputType);
    if (history) {
      // Changing a space is an undo step of its own. Skip it, so one press undoes one edit.
      if (plain(editor.value) === lastText) setTimeout(() => document.execCommand(history[1].toLowerCase()));
    } else if (!e.isComposing) holdEditor();
    lastText = plain(editor.value);
    onEdit();
  });
  editor.addEventListener('blur', holdEditor);

  // The clipboard always gets ordinary spaces.
  for (const type of ['copy', 'cut']) {
    editor.addEventListener(type, (e) => {
      const { selectionStart, selectionEnd } = editor;
      if (selectionStart === selectionEnd) return;
      e.preventDefault();
      e.clipboardData.setData('text/plain', plain(editor.value.slice(selectionStart, selectionEnd)));
      if (type === 'cut') document.execCommand('delete');
    });
  }

  $('presets').addEventListener('click', (e) => {
    const button = e.target.closest('[data-preset]');
    if (button) place(WORKS[button.dataset.preset].text);
  });

  all('[data-open]').forEach((button) => {
    button.addEventListener('click', () => {
      place(WORKS[button.dataset.open].text);
      flash(specimen);
      specimen.focus({ preventScroll: true });
      specimen.scrollIntoView({ block: 'center' });
    });
  });

  const size = $('size');
  function setSize() {
    editor.style.setProperty('--size', `${size.value}px`);
    $('size-out').textContent = `${size.value}px`;
    size.setAttribute('aria-valuetext', `${size.value} pixels`);
  }
  if (innerWidth <= 720) size.value = 24;
  size.addEventListener('input', setSize);

  $('clear').addEventListener('click', () => {
    place('');
    editor.focus();
  });

  $('copy-raw').addEventListener('click', async () => {
    const text = plain(editor.value);
    if (!text.trim()) {
      say('The desk is empty. Type or paste something serious first.');
      return;
    }
    if (await copy(text)) {
      say('Copied the raw text. Zero brainrot on your clipboard.', { quote: text.length > 60 ? `${text.slice(0, 60).trimEnd()}…` : text });
    } else {
      editor.focus();
      editor.select();
      say('The browser blocked copying. The text is selected, so press Ctrl or Cmd + C.');
    }
  });

  $('copy-css').addEventListener('click', async () => {
    say(await copy($('css-code').textContent)
      ? 'Copied the CSS.'
      : 'The browser blocked copying. Select the code and copy it by hand.');
  });

  /* Screenshot Frame */

  const studio = $('studio');
  const studioCurtain = $('studio-curtain');
  const card = new Sheet($('card-sheet'));

  function hangCard() {
    const curtain = studioCurtain.getAttribute('aria-pressed') === 'true';
    card.el.classList.toggle('sheet--single', !curtain);
    card.voices[0].className = curtain ? 'plain' : 'bs';
    // The smallest type fits about 2,000 characters, so more would never be drawn.
    card.set(plain(editor.value).trim().slice(0, 4000));
    if (!card.moved) card.cut(50);
    const narrow = innerWidth < 600 && innerHeight > innerWidth;
    $('studio-note').textContent = card.cropped
      ? 'This text is too long for one frame, so the end is missing. Shorten it to show it all.'
      : narrow ? 'Turn your phone sideways for a larger frame.' : 'Ready for a screenshot. Everything outside the frame is just wall.';
  }

  $('open-studio').addEventListener('click', () => {
    if (!editor.value.trim()) {
      say('The desk is empty. Type or paste something serious first.');
      editor.focus();
      return;
    }
    const work = onDesk();
    $('card-plaque').textContent = $('plaque-text').value.trim() || (work ? work.plaque : untitled);
    $('card-credit').textContent = work?.gov
      ? 'Sample text, not issued by any agency. Set in Brainrot Sans'
      : 'Formal English, set in Brainrot Sans';
    studio.showModal();
    hangCard();
    $('studio-exit').focus();
  });
  studioCurtain.addEventListener('click', () => {
    studioCurtain.setAttribute('aria-pressed', String(studioCurtain.getAttribute('aria-pressed') !== 'true'));
    hangCard();
  });
  $('studio-exit').addEventListener('click', () => studio.close());
  studio.addEventListener('close', () => $('open-studio').focus({ preventScroll: true }));

  /* Room III */

  const PAGE = innerWidth <= 720 ? 18 : 48;
  const list = $('entries');
  const note = $('dict-note');
  const more = $('dict-more');
  const search = $('search');
  let category = 'all';
  let expanded = false;

  function row(entry) {
    const li = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'entry';
    button.dataset.source = entry.source;
    button.setAttribute('aria-label', `Rule ${entry.no}: ${entry.source}, drawn as ${entry.target}. Place on the desk.`);
    const number = document.createElement('span');
    number.className = 'entry-no';
    number.textContent = entry.no;
    button.append(number);
    // Both cells get the same string. Only the class differs.
    const text = cell(entry.source);
    for (const voice of ['plain', 'rot']) {
      const span = document.createElement('span');
      span.className = voice;
      span.textContent = text;
      button.append(span);
    }
    li.append(button);
    return li;
  }

  function renderList() {
    const query = search.value.trim().toLowerCase().replaceAll("'", '’');
    const found = entries.filter((e) =>
      (category === 'all' || e.category === category) &&
      (!query || e.source.includes(query) || e.target.toLowerCase().includes(query)));
    const shown = expanded ? found : found.slice(0, PAGE);

    list.replaceChildren(...shown.map(row));
    $('dict-count').textContent = `${found.length} of ${entries.length} rules`;
    more.hidden = shown.length === found.length;
    more.textContent = `Show all ${found.length} rules`;
    note.hidden = found.length > 0;
    if (!found.length) note.textContent = `No rule matches “${search.value.trim()}” in this drawer. Try a formal word such as reputation, or a result such as aura.`;
  }

  search.addEventListener('input', () => {
    expanded = false;
    if (entries.length) renderList();
  });

  $('filters').addEventListener('click', (e) => {
    const button = e.target.closest('[data-cat]');
    if (!button) return;
    category = button.dataset.cat;
    expanded = false;
    all('[data-cat]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
    if (entries.length) renderList();
  });

  more.addEventListener('click', () => {
    expanded = true;
    renderList();
    list.children[PAGE]?.firstElementChild.focus({ preventScroll: true });
  });

  list.addEventListener('click', (e) => {
    const button = e.target.closest('.entry');
    if (!button) return;
    const word = button.dataset.source;
    const now = plain(editor.value);
    place(now && !/\s$/.test(now) ? `${now} ${word}` : now + word);
    editor.scrollTop = editor.scrollHeight;
    flash(button);
    flash(specimen);
    say(`Placed “${word}” on the desk.`, { link: { href: '#specimen', text: 'See it there' } });
  });

  /* Room IV */

  const rule = $('rule');
  function turnTo(no) {
    const entry = entries[no - 1];
    if (!entry) return;
    $('rule-no').textContent = `Rule ${no}`;
    $('rule-plain').textContent = cell(entry.source);
    $('rule-rot').textContent = cell(entry.source);
    rule.setAttribute('aria-valuetext', `Rule ${no}: ${entry.source}, drawn as ${entry.target}`);
    $('comb-svg').lastElementChild?.setAttribute('d', `M${no - 0.5} 60V0`);
  }
  rule.addEventListener('input', () => turnTo(Number(rule.value)));

  // One tick per rule. Height is the length of the trigger.
  function drawComb() {
    const longest = entries[0].source.length;
    const ticks = entries.map((e, i) => `M${i + 0.5} 60V${(60 - (e.source.length / longest) * 58).toFixed(1)}`).join('');
    const ns = 'http://www.w3.org/2000/svg';
    const [comb, mark] = [document.createElementNS(ns, 'path'), document.createElementNS(ns, 'path')];
    comb.setAttribute('d', ticks);
    mark.setAttribute('class', 'comb-on');
    $('comb-svg').replaceChildren(comb, mark);
    rule.max = entries.length;
    rule.value = entries.findIndex((e) => e.source === 'very good') + 1;
    turnTo(Number(rule.value));
  }

  const guard = $('guard');
  const guardButton = $('guard-btn');
  const guardLabel = () => {
    $('guard-raw').textContent = guard.value;
    guardButton.textContent = /ship$/i.test(guard.value) ? 'Remove “ship”' : 'Add “ship”';
  };
  guardButton.addEventListener('click', () => {
    guard.value = /ship$/i.test(guard.value) ? guard.value.replace(/ship$/i, '') : `${guard.value.trimEnd()}ship`;
    guardLabel();
  });
  guard.addEventListener('input', guardLabel);

  /* Start */

  async function loadDictionary() {
    $('dict-count').textContent = 'Fetching the index…';
    note.hidden = true;
    try {
      const response = await fetch('./dictionary.json');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = (await response.json()).entries;
      if (!Array.isArray(data) || !data.length) throw new Error('No entries');
      // The file is already in the order the font tries the rules.
      entries = data.map((e, i) => ({ ...e, no: i + 1, re: new RegExp(`(?<!\\p{L})${e.source}(?!\\p{L})`, 'giu') }));
      phrases = entries.filter((e) => e.source.includes(' ')).map((e) => e.re);
      triggers = new RegExp(`(?<=[\\p{L},;]) (?:${entries.map((e) => e.source).join('|')})(?!\\p{L})`, 'giu');
      renderList();
      drawComb();
      holdEditor();
      updateCount();
    } catch {
      entries = [];
      $('dict-count').textContent = 'Index unavailable';
      const link = document.createElement('a');
      link.href = './dictionary.json';
      link.textContent = 'dictionary.json';
      const retry = document.createElement('button');
      retry.type = 'button';
      retry.className = 'btn';
      retry.textContent = 'Fetch the index again';
      retry.addEventListener('click', loadDictionary);
      note.replaceChildren('The index did not load. The font still works everywhere on this page. If you opened the file directly, serve the folder over http, or read ', link, '.', retry);
      note.hidden = false;
    }
  }

  setSize();
  onEdit();
  guardLabel();
  locate();

  Promise.all([
    document.fonts.load('16px "Brainrot Sans"').catch(() => {}),
    loadDictionary(),
  ]).then(() => {
    const { text, open } = WORKS.constitution;
    hero.set(text, open);
    if (!('intro' in root.dataset)) {
      hero.cut(isOn('calt') ? hero.rest : 100);
      return;
    }
    hero.cut(100);
    introTimer = setTimeout(() => {
      hero.cut(hero.rest, 'slow');
      introTimer = setTimeout(stepIntro, 420, 1);
    }, 1100);
  });
})();
