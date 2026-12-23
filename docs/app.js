/* This script runs the controls. It never edits the words you see translated:
   the switches only set attributes on <html>, and the font does the rest. */
(() => {
  'use strict';

  const root = document.documentElement;
  const $ = (id) => document.getElementById(id);

  const editor = $('editor');
  const frame = $('frame');
  const toast = $('toast');

  const PRESETS = {
    constitution: 'We the People of the United States, in Order to form a more perfect Union, establish Justice, insure domestic Tranquility, provide for the common defence, promote the general Welfare, and secure the Blessings of Liberty to ourselves and our Posterity, do ordain and establish this Constitution for the United States of America.',
    gettysburg: 'Four score and seven years ago our fathers brought forth on this continent, a new nation, conceived in Liberty, and dedicated to the proposition that all men are created equal. Now we are engaged in a great civil war, testing whether that nation, or any nation so conceived and so dedicated, can long endure. It is altogether fitting and proper that we should do this, and that government of the people, by the people, for the people, shall not perish from the earth.',
    hamlet: "To be, or not to be, that is the question: Whether 'tis nobler in the mind to suffer the slings and arrows of outrageous fortune, or to take arms against a sea of troubles, and by opposing end them. To die, to sleep, no more. Thus conscience does make cowards of us all, and enterprises of great pitch and moment lose the name of action.",
    keynote: 'Ladies and gentlemen, good morning! Every once in a while, a revolutionary product comes along that changes everything. Today, Apple is going to reinvent the phone. This is truly amazing, really incredible, and obviously the most impressive thing we have ever created. Pay attention, because this makes sense: it is beautiful, smart, and very good. Thank you!',
    resignation: 'Hello colleagues, to be honest, I have been working very hard for this company, and I have immense respect for my friends here. However, there is a serious problem with our current strategy, and regarding the terrible decisions being made, I disagree. For example, praising mediocre work while calling honest feedback a weird mistake is crazy. In conclusion, I cannot continue in this boring environment. Thank you, and goodbye.',
    abstract: 'In this paper, we examine whether artificial intelligence is actually intelligent or merely mediocre. For example, our history shows that many people believe obvious lies, creating a major crisis for citizens and leaders alike. Our results are very impressive, clearly proving that focused teams achieve victory while lazy opponents face a serious error. In conclusion, this work is truly excellent.',
  };

  let matchers = [];

  /* ---------- Toast and clipboard ---------- */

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
    toastTimer = setTimeout(() => toast.classList.remove('is-on'), 4200);
  }

  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // The async clipboard is unavailable on plain http and file pages.
      const active = document.activeElement;
      const box = document.createElement('textarea');
      box.value = text;
      box.style.cssText = 'position:fixed;top:0;opacity:0';
      document.body.append(box);
      box.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch { /* reported below */ }
      box.remove();
      active?.focus({ preventScroll: true });
      return ok;
    }
  }

  function replay(el) {
    el.classList.remove('is-hit');
    void el.offsetWidth;
    el.classList.add('is-hit');
  }

  /* ---------- Feature switches ---------- */

  let introTimer;
  function endIntro() {
    clearTimeout(introTimer);
    delete root.dataset.intro;
  }
  function stepIntro(n) {
    if (n > 4) return endIntro();
    root.dataset.intro = n;
    introTimer = setTimeout(stepIntro, n ? 220 : 1000, n + 1);
  }

  const isOn = (feature) => root.dataset[feature] !== 'off';

  function setFeature(feature, on, source) {
    // Translated text is shorter, so hold the line being read in place.
    const bar = document.querySelector('.bar');
    const local = source && !bar.contains(source);
    const anchor = local
      ? source
      : window.scrollY > 40 && document.elementFromPoint(innerWidth / 2, bar.offsetHeight + 24);
    const before = anchor ? anchor.getBoundingClientRect().top : 0;

    endIntro();
    root.dataset[feature] = on ? 'on' : 'off';
    document.querySelectorAll(`[data-toggle="${feature}"]`).forEach((b) => b.setAttribute('aria-pressed', String(on)));
    fitEditor();
    updateCount();

    if (anchor) {
      const delta = anchor.getBoundingClientRect().top - before;
      if (delta) window.scrollBy({ top: delta, behavior: 'instant' });
    }
  }

  document.querySelectorAll('[data-toggle]').forEach((button) => {
    button.addEventListener('click', () => {
      const feature = button.dataset.toggle;
      setFeature(feature, !isOn(feature), button);
    });
  });

  /* ---------- Theme ---------- */

  const themeButton = $('theme');
  const systemDark = matchMedia('(prefers-color-scheme: dark)');

  function setTheme(theme) {
    root.dataset.theme = theme;
    themeButton.setAttribute('aria-pressed', String(theme === 'dark'));
    document.querySelector('meta[name="theme-color"]').content = theme === 'dark' ? '#09090B' : '#FAFAFA';
  }
  function savedTheme() {
    try { return localStorage.getItem('brainrot-theme'); } catch { return null; }
  }

  setTheme(root.dataset.theme || (systemDark.matches ? 'dark' : 'light'));
  themeButton.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    setTheme(next);
    try { localStorage.setItem('brainrot-theme', next); } catch { /* private mode */ }
  });
  systemDark.addEventListener('change', (e) => {
    if (!savedTheme()) setTheme(e.matches ? 'dark' : 'light');
  });

  /* ---------- Playground ---------- */

  const nativeFit = CSS.supports('field-sizing', 'content');
  function fitEditor() {
    if (nativeFit) return;
    const y = window.scrollY;
    editor.style.height = 'auto';
    editor.style.height = `${editor.scrollHeight}px`;
    window.scrollTo({ top: y, behavior: 'instant' });
  }

  // Counts which rules the font will apply, on a throwaway copy of the text.
  function countSwaps(text) {
    let n = 0;
    let rest = text;
    for (const re of matchers) rest = rest.replace(re, () => { n += 1; return '\u0000'; });
    return n;
  }

  const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

  function updateCount() {
    const text = editor.value;
    const words = (text.match(/\S+/g) || []).length;
    const parts = [plural(text.length, 'character'), plural(words, 'word')];
    if (matchers.length) parts.push(plural(isOn('calt') ? countSwaps(text) : 0, 'swap'));
    $('count').textContent = parts.join(', ');
  }

  function setText(text) {
    editor.value = text;
    onEdit();
  }
  function onEdit() {
    fitEditor();
    updateCount();
    document.querySelectorAll('[data-preset]').forEach((b) => {
      b.setAttribute('aria-pressed', String(PRESETS[b.dataset.preset] === editor.value));
    });
  }

  editor.addEventListener('input', onEdit);

  $('presets').addEventListener('click', (e) => {
    const pill = e.target.closest('[data-preset]');
    if (!pill) return;
    setText(PRESETS[pill.dataset.preset]);
    pill.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  });

  const size = $('size');
  function setSize(px) {
    editor.style.setProperty('--size', `${px}px`);
    $('size-out').textContent = `${px}px`;
    size.setAttribute('aria-valuetext', `${px} pixels`);
    fitEditor();
  }
  if (innerWidth <= 720) size.value = 25;
  size.addEventListener('input', () => setSize(size.value));

  $('clear').addEventListener('click', () => {
    setText('');
    editor.focus();
  });

  $('copy-raw').addEventListener('click', async () => {
    const text = editor.value;
    if (!text) {
      say('Nothing to copy yet. Type something formal first.');
      return;
    }
    if (await copy(text)) {
      say('Copied raw formal text. Zero brainrot in clipboard!', { quote: text.length > 52 ? `${text.slice(0, 52).trimEnd()}…` : text });
    } else {
      editor.focus();
      editor.select();
      say('The browser blocked copying. The text is selected, so press Ctrl or Cmd + C.');
    }
  });

  $('copy-css').addEventListener('click', async () => {
    say(await copy($('css-code').textContent)
      ? 'Copied CSS.'
      : 'The browser blocked copying. Select the code and copy it by hand.');
  });

  /* ---------- Word-boundary demo ---------- */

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

  /* ---------- Dictionary ---------- */

  const PAGE = innerWidth <= 720 ? 24 : 60;
  const list = $('entries');
  const note = $('dict-note');
  const more = $('dict-more');
  const search = $('search');
  let entries = [];
  let category = 'all';
  let expanded = false;

  function row(entry) {
    const li = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'entry';
    button.dataset.source = entry.source;
    button.setAttribute('aria-label', `${entry.source}, drawn as ${entry.target}. Add to specimen.`);
    // Both cells receive the same string. Only their CSS class differs.
    for (const voice of ['plain', 'rot']) {
      const cell = document.createElement('span');
      cell.className = voice;
      cell.textContent = entry.source;
      button.append(cell);
    }
    li.append(button);
    return li;
  }

  function renderList() {
    const query = search.value.trim().toLowerCase().replace(/'/g, '’');
    const found = entries.filter((e) =>
      (category === 'all' || e.category === category) &&
      (!query || e.source.includes(query) || e.target.toLowerCase().includes(query)));
    const shown = expanded ? found : found.slice(0, PAGE);

    list.replaceChildren(...shown.map(row));
    $('dict-count').textContent = `${found.length} of ${entries.length} rules`;
    more.hidden = shown.length === found.length;
    more.textContent = `Show all ${found.length} rules`;
    note.hidden = found.length > 0;
    if (!found.length) note.textContent = `No rule matches “${search.value.trim()}”. Try a formal word such as reputation, or a result such as aura.`;
  }

  async function loadDictionary() {
    $('dict-count').textContent = 'Loading rules…';
    note.hidden = true;
    try {
      const response = await fetch('./dictionary.json');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      entries = (await response.json()).entries;
      if (!Array.isArray(entries) || !entries.length) throw new Error('No entries');
      matchers = [...entries]
        .sort((a, b) => b.source.length - a.source.length)
        .map((e) => new RegExp(`(?<!\\p{L})${e.source}(?!\\p{L})`, 'giu'));
      renderList();
      updateCount();
    } catch {
      entries = [];
      $('dict-count').textContent = 'Rules unavailable';
      const link = document.createElement('a');
      link.href = './dictionary.json';
      link.textContent = 'dictionary.json';
      const retry = document.createElement('button');
      retry.type = 'button';
      retry.className = 'btn';
      retry.textContent = 'Load rules again';
      retry.addEventListener('click', loadDictionary);
      note.replaceChildren('The rule list did not load. The font still works everywhere on this page. If you opened the file directly, serve the folder over http, or read ', link, '.', retry);
      note.hidden = false;
    }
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
    document.querySelectorAll('[data-cat]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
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
    setText(editor.value && !/\s$/.test(editor.value) ? `${editor.value} ${word}` : editor.value + word);
    replay(button);
    replay(frame);
    say(`Added “${word}” to the specimen.`, { link: { href: '#specimen', text: 'See it' } });
  });

  /* ---------- Start ---------- */

  setSize(size.value);
  onEdit();
  guardLabel();
  loadDictionary();
  addEventListener('resize', fitEditor);

  // Start the headline once the font is in, so the first line seen is formal.
  document.fonts.load('16px "Brainrot Sans"').catch(() => {}).then(() => {
    fitEditor();
    if (root.dataset.intro) stepIntro(0);
  });
})();
