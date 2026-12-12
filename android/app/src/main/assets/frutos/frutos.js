'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const all = (selector, base = document) => [...base.querySelectorAll(selector)];
  const chapters = all('#reading > .chapter');
  const sections = all('#reading > section');
  const rows = all('.sinoptic-row');
  const chapterLinks = all('.chapter-nav a');
  const dialogs = all('dialog');
  const normalize = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const storage = {
    get(key, fallback) { try { return localStorage.getItem('frutos.' + key) ?? fallback; } catch { return fallback; } },
    set(key, value) { try { localStorage.setItem('frutos.' + key, String(value)); } catch { /* La lectura funciona sin almacenamiento. */ } }
  };
  let activeSection, activeRows = [], activeRow, currentFigure, currentFacs = [];
  let preferredWitness = 'A', frameRequested = false, annotationHistory = [];
  let searchTimer, searchQuery = '', zoom = 1, fitWidth = 0;
  const dialogTriggers = new WeakMap();

  document.body.classList.add('js');
  document.body.dataset.theme = storage.get('theme', 'paper');
  $('theme').value = document.body.dataset.theme;
  const size = Math.max(17, Math.min(28, Number(storage.get('fontSize', '20')) || 20));
  document.documentElement.style.setProperty('--reader-size', size + 'px');
  $('fontSize').value = size;

  function closeMenu() {
    document.body.classList.remove('nav-open');
    $('menuToggle').setAttribute('aria-expanded', 'false');
    $('navShade').hidden = true;
  }
  $('menuToggle').addEventListener('click', () => {
    const open = document.body.classList.toggle('nav-open');
    $('menuToggle').setAttribute('aria-expanded', String(open));
    $('navShade').hidden = !open;
    if (open) $('chapterFilter').focus();
  });
  $('navShade').addEventListener('click', closeMenu);
  $('chapterFilter').addEventListener('input', e => {
    const q = normalize(e.target.value.trim());
    let count = 0;
    chapterLinks.forEach(link => {
      const match = normalize(link.textContent).includes(q);
      link.parentElement.hidden = !match;
      count += Number(match);
    });
    $('chapterEmpty').hidden = count > 0;
  });

  function setView(compare) {
    document.body.classList.toggle('reading-only', !compare);
    $('viewReading').setAttribute('aria-pressed', String(!compare));
    $('viewCompare').setAttribute('aria-pressed', String(compare));
    storage.set('compare', compare ? '1' : '0');
  }
  setView(storage.get('compare', '1') === '1');
  function setXmlView(on) {
    document.body.classList.toggle('xml-view', on);
    $('viewXml').setAttribute('aria-pressed', String(on));
    const compare = storage.get('compare', '1') === '1';
    $('viewReading').setAttribute('aria-pressed', String(!on && !compare));
    $('viewCompare').setAttribute('aria-pressed', String(!on && compare));
    if (on) { document.body.classList.add('reading-only'); renderXmlReader(); window.scrollTo(0, 0); }
    else document.body.classList.toggle('reading-only', !compare);
  }
  $('viewReading').addEventListener('click', () => { setXmlView(false); setView(false); });
  $('viewXml').addEventListener('click', () => { if (!activeSection?.classList.contains('chapter')) location.hash = storage.get('place', 'chap_1'); setXmlView(true); });
  $('viewCompare').addEventListener('click', () => {
    setXmlView(false);
    setView(true);
    if (!activeSection?.classList.contains('chapter')) location.hash = storage.get('place', 'chap_1');
  });
  function togglePreference(buttonId, className, key) {
    const btn = $(buttonId);
    const set = on => {
      btn.setAttribute('aria-pressed', String(on));
      document.body.classList.toggle(className, !on);
    };
    set(storage.get(key, '1') === '1');
    btn.addEventListener('click', () => {
      const on = btn.getAttribute('aria-pressed') !== 'true';
      set(on); storage.set(key, on ? '1' : '0');
    });
  }
  togglePreference('toggleNotes', 'notes-hidden', 'notes');
  togglePreference('toggleVariants', 'variants-hidden', 'variants');
  $('fontSize').addEventListener('input', e => {
    document.documentElement.style.setProperty('--reader-size', e.target.value + 'px');
    storage.set('fontSize', e.target.value);
  });
  $('theme').addEventListener('change', e => {
    document.body.dataset.theme = e.target.value;
    storage.set('theme', e.target.value);
  });
  $('printPage').addEventListener('click', () => { all('.settings').forEach(d => d.open = false); window.print(); });
  document.addEventListener('click', e => {
    if (!e.target.closest('.settings')) all('.settings').forEach(d => d.open = false);
  });

  // Resolve editorial return links from actual source relationships, without changing the TEI.
  const criticalReturns = new Map(all('.chapter .crit-app').map(a => [a.dataset.target, a]));
  const noteReturns = new Map(all('.chapter .note').map(a => [a.getAttribute('href'), a]));
  const glossaryIds = new Map(all('#glossary > p[id]').map(p => [p.id.toLowerCase(), p.id]));
  all('.gloss').forEach(a => {
    const original = a.getAttribute('href').slice(1);
    const found = glossaryIds.get(original.toLowerCase());
    if (!$(original) && found) a.setAttribute('href', '#' + found);
  });
  all('#apparatus > p[id]').forEach(entry => {
    const anchor = criticalReturns.get('#' + entry.id);
    const link = entry.querySelector('a');
    if (link && anchor) link.setAttribute('href', '#' + anchor.id);
    else if (link) { link.removeAttribute('href'); link.dataset.tip = 'Sin llamada en el texto fuente'; }
  });
  all('#notes > p[id]').forEach(entry => {
    const call = noteReturns.get('#' + entry.id);
    const link = entry.querySelector('a');
    if (link && call) link.setAttribute('href', '#' + call.id);
    else if (link) { link.removeAttribute('href'); link.dataset.tip = 'Sin llamada en el texto fuente'; }
  });

  function reveal(id, move = true) {
    if (id === 'reading') { $('reading').focus(); $('reading').scrollIntoView({ block: 'start' }); return true; }
    let target = $(id);
    if (!target) {
      $('liveStatus').textContent = 'No se encontró ese destino en la edición.';
      return false;
    }
    const section = target.closest('#reading > section');
    if (!section) return false;
    let disclosure = target.closest('details');
    while (disclosure) { disclosure.open = true; disclosure = disclosure.parentElement.closest('details'); }
    const changed = section !== activeSection;
    activeSection = section;
    sections.forEach(s => s.hidden = s !== section);
    const chapter = section.classList.contains('chapter');
    document.body.classList.toggle('resource-view', !chapter);
    all('#sidebar nav a').forEach(a => {
      if (a.getAttribute('href') === '#' + section.id) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    $('viewReading').disabled = !chapter;
    $('viewXml').disabled = !chapter;
    activeRows = all('.sinoptic-row', section);
    const idx = chapters.indexOf(section);
    const pagination = document.querySelector('.chapter-pagination');
    pagination.hidden = !chapter;
    if (chapter) {
      $('previousChapter').href = '#' + chapters[Math.max(0, idx - 1)].id;
      $('nextChapter').href = '#' + chapters[Math.min(chapters.length - 1, idx + 1)].id;
      $('previousChapter').setAttribute('aria-disabled', String(idx === 0));
      $('nextChapter').setAttribute('aria-disabled', String(idx === chapters.length - 1));
      $('chapterPosition').textContent = (idx + 1) + ' de ' + chapters.length;
      document.title = section.querySelector('h2').textContent.trim() + ' · Frutos de mi tierra';
      const row = target.closest('.sinoptic-row') || activeRows[0];
      if (row) updateViewer(row);
      const figure = target.closest('.facs-figure');
      if (figure && currentFacs.includes(figure)) selectFigure(figure);
      storage.set('place', row?.id || section.id);
    } else {
      document.title = (section.querySelector('h2')?.textContent || 'Edición') + ' · Frutos de mi tierra';
    }
    closeMenu();
    if (move) {
      if (target.closest('.sinoptic-facs')) target = target.closest('.sinoptic-row');
      requestAnimationFrame(() => {
        target.scrollIntoView({ behavior: 'instant', block: 'start' });
        target.classList.remove('target-flash');
        if (target !== section) { void target.offsetWidth; target.classList.add('target-flash'); }
      });
    }
    if (changed) $('liveStatus').textContent = section.querySelector('h2')?.textContent || '';
    if (document.body.classList.contains('xml-view')) renderXmlReader();
    return true;
  }
  function go(id) {
    if (location.hash.slice(1) === id) reveal(id);
    else location.hash = id;
  }
  window.addEventListener('hashchange', () => {
    dialogs.forEach(d => { if (d.open) d.close(); });
    reveal(decodeURIComponent(location.hash.slice(1)));
  });

  function outerHeight(el) {
    const cs = getComputedStyle(el);
    return el.offsetHeight + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
  }
  function fitFacsimile() {
    const sticky = document.querySelector('.viewer-sticky');
    const docImage = document.querySelector('.document-image');
    const img = $('currentFacsimile');
    if (!sticky || !docImage || !img || !sticky.offsetParent) return;
    const stickyTop = parseFloat(getComputedStyle(sticky).top) || 0;
    let overhead = 0;
    [...sticky.children].forEach(child => {
      if (child === docImage) {
        const cs = getComputedStyle(docImage);
        overhead += ['paddingTop', 'paddingBottom', 'borderTopWidth', 'borderBottomWidth', 'marginTop', 'marginBottom']
          .reduce((sum, prop) => sum + parseFloat(cs[prop]), 0);
      } else {
        overhead += outerHeight(child);
      }
    });
    const available = window.innerHeight - stickyTop - overhead - 24;
    img.style.maxHeight = Math.max(160, available) + 'px';
  }
  function selectFigure(figure, remember = true) {
    currentFigure = figure;
    const img = figure.querySelector('img');
    const caption = figure.querySelector('figcaption').textContent.trim().replace(/\s+/g, ' ');
    const witness = figure.classList.contains('facs-ms') ? 'M' : 'A';
    if (remember) preferredWitness = witness;
    $('currentFacsimile').src = img.getAttribute('src');
    $('currentFacsimile').alt = img.alt;
    $('facsimileCaption').textContent = caption;
    $('imageOriginal').href = img.getAttribute('src');
    $('viewerTitle').textContent = witness === 'M' ? 'Manuscrito autógrafo' : 'Edición de 1896';
    $('imageError').hidden = true;
    all('#witnessTabs button').forEach((btn, idx) => btn.setAttribute('aria-pressed', String(currentFacs[idx] === figure)));
    fitFacsimile();
  }
  function updateViewer(row) {
    if (row === activeRow) return;
    activeRow = row;
    currentFacs = all('.sinoptic-facs .facs-figure', row).sort((a, b) => Number(a.classList.contains('facs-ms')) - Number(b.classList.contains('facs-ms')));
    $('witnessTabs').replaceChildren();
    currentFacs.forEach(figure => {
      const button = document.createElement('button');
      button.textContent = figure.classList.contains('facs-ms') ? 'M · ' + figure.id.replace('pb_M_', '') : 'A · Impreso';
      button.addEventListener('click', () => selectFigure(figure));
      $('witnessTabs').append(button);
    });
    const selected = currentFacs.find(f => f.classList.contains('facs-ms') === (preferredWitness === 'M')) || currentFacs[0];
    if (selected) selectFigure(selected, false);
    const page = row.id.replace('pb_', '');
    $('pageIndicator').textContent = 'PÁG. ' + page;
    $('pageJump').value = page;
    $('pageJump').max = Math.max(...rows.map(r => Number(r.id.slice(3)) || 0));
    const idx = rows.indexOf(row);
    $('previousPage').disabled = idx <= 0;
    $('nextPage').disabled = idx >= rows.length - 1;
  }
  $('currentFacsimile').addEventListener('error', () => $('imageError').hidden = false);
  $('currentFacsimile').addEventListener('load', () => $('imageError').hidden = true);
  $('previousPage').addEventListener('click', () => { const row = rows[rows.indexOf(activeRow) - 1]; if (row) go(row.id); });
  $('nextPage').addEventListener('click', () => { const row = rows[rows.indexOf(activeRow) + 1]; if (row) go(row.id); });
  function jumpPage() {
    const id = 'pb_' + Number($('pageJump').value);
    if ($(id)) { $('pageJump').setCustomValidity(''); go(id); }
    else { $('pageJump').setCustomValidity('Esta página no está registrada en la edición.'); $('pageJump').reportValidity(); }
  }
  $('goPage').addEventListener('click', jumpPage);
  $('pageJump').addEventListener('input', () => $('pageJump').setCustomValidity(''));
  $('pageJump').addEventListener('keydown', e => { if (e.key === 'Enter') jumpPage(); });
  function trackReading() {
    frameRequested = false;
    if (!activeSection?.classList.contains('chapter')) { $('readingProgress').style.width = '0%'; return; }
    const threshold = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--top')) + 125;
    let row = activeRows[0];
    for (const candidate of activeRows) {
      if (candidate.getBoundingClientRect().top <= threshold) row = candidate;
      else break;
    }
    if (row) { updateViewer(row); storage.set('place', row.id); }
    const rect = activeSection.getBoundingClientRect();
    const range = Math.max(1, rect.height - window.innerHeight + threshold);
    const percentage = Math.max(0, Math.min(100, (threshold - rect.top) / range * 100));
    $('readingProgress').style.width = percentage + '%';
  }
  window.addEventListener('scroll', () => {
    if (!frameRequested) { frameRequested = true; requestAnimationFrame(trackReading); }
  }, { passive: true });

  function showDialog(dialog, trigger = document.activeElement) {
    if (!dialog.open) { dialogTriggers.set(dialog, trigger); dialog.showModal(); }
  }
  dialogs.forEach(dialog => {
    dialog.addEventListener('click', e => {
      if (e.target === dialog) {
        const r = dialog.getBoundingClientRect();
        if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
      }
    });
    dialog.addEventListener('close', () => {
      const lastTrigger = dialogTriggers.get(dialog);
      if (lastTrigger?.isConnected && !lastTrigger.closest('[hidden]')) lastTrigger.focus({ preventScroll: true });
    });
  });
  all('[data-close]').forEach(btn => btn.addEventListener('click', () => $(btn.dataset.close).close()));
  function annotation(id, push = true) {
    if (push) annotationHistory.push(id);
    const target = $(id);
    $('annotationType').textContent = id.startsWith('note') ? 'NOTA EXPLICATIVA' : id.startsWith('app') ? 'APARATO CRÍTICO · TESTIMONIOS A–I' : 'GLOSARIO';
    $('annotationContent').replaceChildren();
    if (target) {
      const copy = target.cloneNode(true);
      copy.removeAttribute('id');
      all('[id]', copy).forEach(e => e.removeAttribute('id'));
      $('annotationContent').append(copy);
      $('annotationSource').hidden = false;
      $('annotationSource').href = '#' + id;
    } else {
      const p = document.createElement('p');
      p.textContent = 'Esta referencia no tiene una entrada en el XML de origen (' + id + '). Se conserva la llamada para su revisión editorial.';
      $('annotationContent').append(p);
      $('annotationSource').hidden = true;
    }
    const xmlable = /^(app|note)\d+$/.test(id) && !!target;
    $('annotationXml').hidden = !xmlable;
    $('annotationXml').dataset.xmlId = xmlable ? id : '';
    $('annotationBack').hidden = annotationHistory.length < 2;
    $('annotationContent').scrollTop = 0;
    showDialog($('annotationDialog'));
  }
  $('annotationBack').addEventListener('click', () => {
    annotationHistory.pop(); annotation(annotationHistory.at(-1), false);
  });
  $('annotationSource').addEventListener('click', () => $('annotationDialog').close());


  // Visor del XML-TEI de origen: muestra la propuesta del <back> (aparato externo enlazado con el texto).
  const XML_NS = 'http://www.w3.org/XML/1998/namespace';
  const TEI_NS = 'http://www.tei-c.org/ns/1.0';
  let xmlDoc = null;
  async function loadXml() {
    if (xmlDoc) return xmlDoc;
    const res = await fetch('FrutosDigital_facs_M.xml');
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const doc = new DOMParser().parseFromString(await res.text(), 'application/xml');
    if (doc.querySelector('parsererror')) throw new Error('XML no válido');
    return (xmlDoc = doc);
  }
  const xmlById = (doc, id) => /^[\w.-]+$/.test(id)
    ? doc.evaluate('//*[@xml:id="' + id + '"]', doc, p => p === 'xml' ? XML_NS : null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue
    : null;
  function xmlSource(node) {
    let text = new XMLSerializer().serializeToString(node).replace(/ xmlns="[^"]*"/g, '');
    const lines = text.split('\n');
    if (lines.length > 1) {
      const indents = lines.slice(1).filter(l => l.trim()).map(l => l.match(/^ */)[0].length);
      const cut = indents.length ? Math.min(...indents) : 0;
      text = [lines[0], ...lines.slice(1).map(l => l.slice(Math.min(cut, l.match(/^ */)[0].length)))].join('\n');
    }
    return text.trim();
  }
  function xmlSkeleton(el, indent = '') {
    const attrs = [...el.attributes].filter(a => !a.name.startsWith('xmlns')).map(a => ' ' + a.name + '="' + a.value + '"').join('');
    const tag = el.localName, kids = [...el.children];
    if (!kids.length) {
      const t = el.textContent.replace(/\s+/g, ' ').trim();
      const short = t.length > 64 ? t.slice(0, 64) + '…' : t;
      return indent + (t ? '<' + tag + attrs + '>' + short + '</' + tag + '>' : '<' + tag + attrs + '/>') + '\n';
    }
    let out = indent + '<' + tag + attrs + '>\n';
    const seen = {}, total = {};
    kids.forEach(k => { total[k.localName] = (total[k.localName] || 0) + 1; });
    kids.forEach(k => {
      seen[k.localName] = (seen[k.localName] || 0) + 1;
      if (seen[k.localName] <= 2) out += xmlSkeleton(k, indent + '    ');
      else if (seen[k.localName] === 3) out += indent + '    <!-- … ' + (total[k.localName] - 2) + ' <' + k.localName + '> más -->\n';
    });
    return out + indent + '</' + tag + '>\n';
  }
  function xmlPath(node) {
    const parts = [];
    for (let n = node.parentNode; n && n.nodeType === 1; n = n.parentNode) {
      const id = n.getAttributeNS(XML_NS, 'id');
      parts.unshift(n.localName + (id ? '#' + id : ''));
    }
    return parts.join(' › ');
  }
  function highlightXml(code) {
    const esc = code.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    return esc.replace(/(&lt;!--[\s\S]*?--&gt;)|(&lt;\/?[\w:.-]+(?:\s+[\w:.-]+="[^"]*")*\s*\/?&gt;)/g, (m, comment, tag) => {
      if (comment) return '<span class="xc">' + comment + '</span>';
      const parts = tag.match(/^(&lt;\/?)([\w:.-]+)([\s\S]*?)(\/?&gt;)$/);
      const attrs = parts[3].replace(/([\w:.-]+)="([^"]*)"/g, (all, name, value) => {
        const link = value.match(/^#((?:app|note)\d+)$/);
        const shown = link ? '"#<span class="xlink" role="button" tabindex="0" data-xml-id="' + link[1] + '">' + link[1] + '</span>"' : '"' + value + '"';
        return '<span class="xa">' + name + '</span>=<span class="xv">' + shown + '</span>';
      });
      return '<span class="xt">' + parts[1] + parts[2] + '</span>' + attrs + '<span class="xt">' + parts[4] + '</span>';
    });
  }
  function xmlBlock(title, path, code) {
    const block = document.createElement('section');
    block.className = 'xml-block';
    const h = document.createElement('h3'); h.textContent = title; block.append(h);
    if (path) { const p = document.createElement('p'); p.className = 'xml-path'; p.textContent = path; block.append(p); }
    const pre = document.createElement('pre'), c = document.createElement('code');
    c.innerHTML = highlightXml(code); pre.append(c); block.append(pre);
    return block;
  }
  function xmlIntro(text) {
    const p = document.createElement('p'); p.className = 'xml-intro'; p.textContent = text; return p;
  }
  function xmlPair(doc, backNode) {
    const linkId = (backNode.getAttribute('corresp') || backNode.getAttribute('target') || '').replace(/^#/, '');
    const bodyNode = linkId ? xmlById(doc, linkId) : null;
    const blocks = [];
    if (bodyNode) blocks.push(xmlBlock('En <body>: el pasaje marcado', xmlPath(bodyNode), xmlSource(bodyNode)));
    blocks.push(xmlBlock('En <back>: la entrada del aparato', xmlPath(backNode), xmlSource(backNode)));
    return blocks;
  }
  async function showXml(kind, id) {
    $('xmlContent').replaceChildren(xmlIntro('Cargando el XML…'));
    $('xmlCopy').hidden = true;
    showDialog($('xmlDialog'));
    try {
      const doc = await loadXml();
      const out = [];
      if (kind === 'back') {
        $('xmlEyebrow').textContent = 'XML-TEI · LA PROPUESTA DEL <BACK>';
        out.push(xmlIntro('Método híbrido: el aparato crítico es externo, en <back>, y cada pasaje se marca en <body> con <seg type="app" xml:id="…">. El atributo @corresp enlaza en ambos sentidos el <seg> con su <app> en <listApp>. Debajo, la estructura de <back> (se muestran dos entradas por tipo) y un ejemplo enlazado.'));
        const back = doc.getElementsByTagNameNS(TEI_NS, 'back')[0];
        if (back) out.push(xmlBlock('Estructura de <back>', 'TEI › text › back', xmlSkeleton(back).trim()));
        const sample = xmlById(doc, 'app2');
        if (sample) { out.push(xmlIntro('Ejemplo del enlace bidireccional (app2):')); out.push(...xmlPair(doc, sample)); }
      } else {
        const node = xmlById(doc, id);
        $('xmlEyebrow').textContent = 'XML-TEI · ' + id.toUpperCase();
        if (!node) out.push(xmlIntro('No se encontró esta entrada en el XML de origen.'));
        else {
          out.push(xmlIntro('Así está codificada esta entrada en el XML de origen. El @corresp (o @target) del elemento de <back> apunta al pasaje de <body>, y viceversa.'));
          out.push(...xmlPair(doc, node));
        }
      }
      $('xmlContent').replaceChildren(...out);
      $('xmlCopy').hidden = false;
      $('xmlContent').scrollTop = 0;
    } catch (err) {
      const p = xmlIntro('No se pudo cargar el XML (' + err.message + '). Se puede consultar al abrir la edición desde un servidor; también puedes descargarlo completo.');
      $('xmlContent').replaceChildren(p);
    }
  }

  async function renderXmlReader() {
    const section = activeSection;
    if (!section?.classList.contains('chapter')) return;
    const code = $('xmlReaderCode').firstElementChild;
    $('xmlReaderTitle').textContent = 'XML de ' + (section.querySelector('h2')?.textContent.trim() || section.id);
    code.textContent = 'Cargando el XML…';
    try {
      const doc = await loadXml();
      if (section !== activeSection || !document.body.classList.contains('xml-view')) return;
      const node = xmlById(doc, section.id);
      code.innerHTML = node ? highlightXml(xmlSource(node)) : '';
      if (!node) code.textContent = 'No se encontró este capítulo en el XML de origen.';
    } catch (err) {
      code.textContent = 'No se pudo cargar el XML (' + err.message + '). Se puede consultar al abrir la edición desde un servidor; también puedes descargarlo completo.';
    }
  }
  document.addEventListener('click', e => {
    const link = e.target.closest('.xlink');
    if (!link) return;
    e.preventDefault();
    showXml('entry', link.dataset.xmlId);
  });
  document.addEventListener('keydown', e => {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches?.('.xlink')) { e.preventDefault(); showXml('entry', e.target.dataset.xmlId); }
  });
  $('annotationXml').addEventListener('click', () => showXml('entry', $('annotationXml').dataset.xmlId));
  all('.xml-open').forEach(btn => btn.addEventListener('click', () => showXml('back')));
  $('xmlCopy').addEventListener('click', async () => {
    const text = all('#xmlContent pre').map(pre => pre.textContent).join('\n\n');
    try { await navigator.clipboard.writeText(text); $('xmlCopy').textContent = 'Copiado'; }
    catch { $('xmlCopy').textContent = 'No se pudo copiar'; }
    setTimeout(() => { $('xmlCopy').textContent = 'Copiar XML'; }, 1600);
  });

  function openImage(src, alt, caption) {
    const img = $('zoomImage');
    img.onload = () => fitImage();
    img.src = src; img.alt = alt;
    $('zoomCaption').textContent = caption;
    zoom = 1;
    showDialog($('imageDialog'));
    if (img.complete && img.naturalWidth) requestAnimationFrame(fitImage);
  }
  function fitImage() {
    const img = $('zoomImage'), stage = $('zoomStage');
    const ratio = img.naturalWidth / (img.naturalHeight || 1);
    fitWidth = Math.max(100, Math.min(stage.clientWidth - 40, (stage.clientHeight - 40) * ratio));
    zoom = 1; applyZoom();
    stage.scrollTo(0, 0);
  }
  function applyZoom() { $('zoomImage').style.width = fitWidth * zoom + 'px'; $('zoomLevel').textContent = Math.round(zoom * 100) + '%'; }
  $('zoomOpen').addEventListener('click', () => {
    const img = $('currentFacsimile');
    if (img.getAttribute('src')) openImage(img.src, img.alt, $('facsimileCaption').textContent);
  });
  $('zoomIn').addEventListener('click', () => { zoom = Math.min(5, zoom + .5); applyZoom(); });
  $('zoomOut').addEventListener('click', () => { zoom = Math.max(.5, zoom - .5); applyZoom(); });
  $('zoomReset').addEventListener('click', fitImage);
  window.addEventListener('resize', () => { if ($('imageDialog').open) fitImage(); fitFacsimile(); });
  let drag;
  $('zoomStage').addEventListener('pointerdown', e => {
    if (e.pointerType !== 'mouse' || zoom <= 1) return;
    e.preventDefault();
    drag = { x: e.clientX, y: e.clientY, left: e.currentTarget.scrollLeft, top: e.currentTarget.scrollTop };
    e.currentTarget.classList.add('dragging'); e.currentTarget.setPointerCapture(e.pointerId);
  });
  $('zoomStage').addEventListener('pointermove', e => {
    if (!drag) return;
    e.currentTarget.scrollLeft = drag.left + drag.x - e.clientX;
    e.currentTarget.scrollTop = drag.top + drag.y - e.clientY;
  });
  ['pointerup', 'pointercancel'].forEach(event => $('zoomStage').addEventListener(event, e => { drag = null; e.currentTarget.classList.remove('dragging'); }));

  // The complete edition is local: no request, service or external index is needed.
  const searchIndex = all('.sinoptic-text > p, .chapter > .section > p, .chapter > p:not(.eyebrow), .resource-section > p, .editorial-criteria p').map((node, index) => {
    if (!node.id) node.id = 'texto_' + index;
    const section = node.closest('#reading > section');
    const text = node.textContent.trim().replace(/\s+/g, ' ');
    const label = section?.querySelector('h2')?.textContent.trim() || 'Edición';
    return { id: node.id, text, normalized: normalize(text), label };
  });
  function highlighted(text, query) {
    const frag = document.createDocumentFragment();
    const norm = normalize(text);
    let from = 0, found = norm.indexOf(query);
    while (found !== -1) {
      frag.append(document.createTextNode(text.slice(from, found)));
      const mark = document.createElement('mark'); mark.textContent = text.slice(found, found + query.length); frag.append(mark);
      from = found + query.length; found = norm.indexOf(query, from);
    }
    frag.append(document.createTextNode(text.slice(from)));
    return frag;
  }
  function runSearch() {
    searchQuery = normalize($('editionSearch').value.trim());
    $('searchResults').replaceChildren();
    if (searchQuery.length < 2) { $('searchStatus').textContent = 'Escribe al menos dos letras. Puedes buscar sin tildes.'; return; }
    const matches = searchIndex.filter(item => item.normalized.includes(searchQuery));
    $('searchStatus').textContent = matches.length ? matches.length + ' pasajes encontrados.' + (matches.length > 80 ? ' Se muestran los primeros 80; precisa la búsqueda para ver otros.' : '') : 'No se encontraron coincidencias. Prueba otra palabra o una expresión más corta.';
    const frag = document.createDocumentFragment();
    matches.slice(0, 80).forEach(item => {
      const pos = item.normalized.indexOf(searchQuery), start = Math.max(0, pos - 75), end = Math.min(item.text.length, pos + searchQuery.length + 140);
      const snippet = (start ? '…' : '') + item.text.slice(start, end) + (end < item.text.length ? '…' : '');
      const a = document.createElement('a'); a.href = '#' + item.id; a.className = 'search-result';
      const small = document.createElement('small'); small.textContent = item.label;
      const p = document.createElement('p'); p.append(highlighted(snippet, searchQuery)); a.append(small, p);
      a.addEventListener('click', () => $('searchDialog').close()); frag.append(a);
    });
    $('searchResults').append(frag);
  }
  function openSearch() { showDialog($('searchDialog')); $('editionSearch').focus(); }
  $('searchOpen').addEventListener('click', openSearch);
  $('editionSearch').addEventListener('input', () => { clearTimeout(searchTimer); searchTimer = setTimeout(runSearch, 140); });
  $('editionSearch').addEventListener('keydown', e => { if (e.key === 'Enter') { clearTimeout(searchTimer); runSearch(); } });

  all('.pb-marca').forEach(mark => {
    mark.tabIndex = 0; mark.setAttribute('role', 'button');
    mark.setAttribute('aria-label', 'Ver documento de la página ' + mark.closest('.sinoptic-row').id.slice(3));
    const activate = () => {
      updateViewer(mark.closest('.sinoptic-row'));
      if (window.innerWidth <= 700) $('zoomOpen').click();
      else { setView(true); $('zoomOpen').focus({ preventScroll: true }); }
    };
    mark.addEventListener('click', activate);
    mark.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); activate(); } });
  });
  document.addEventListener('click', e => {
    const link = e.target.closest('.annotation-link, a');
    if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || link.hasAttribute('download')) return;
    if (link.getAttribute('aria-disabled') === 'true') { e.preventDefault(); return; }
    const href = link.dataset.target || link.getAttribute('href');
    if (!href) return;
    const img = link.querySelector('img');
    if (img && link.closest('.sinoptic-facs, .loose-leaves')) {
      e.preventDefault();
      openImage(img.src, img.alt, link.closest('figure').querySelector('figcaption')?.textContent || img.alt);
      return;
    }
    if (!href.startsWith('#')) return;
    const id = decodeURIComponent(href.slice(1));
    if (link.classList.contains('annotation-link') || (link.closest('#annotationContent') && $(id)?.closest('.resource-section'))) {
      e.preventDefault();
      if (!link.closest('#annotationContent')) annotationHistory = [];
      annotation(id); return;
    }
    e.preventDefault();
    if (link.closest('.facs-indice')) setView(true);
    if (!$(id)) { annotationHistory = []; annotation(id); return; }
    dialogs.forEach(d => { if (d.open) d.close(); });
    go(id);
  });
  document.addEventListener('keydown', e => {
    if (e.target.matches('.crit-app') && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault(); annotationHistory = []; annotation(e.target.dataset.target.slice(1));
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearch(); }
    if (e.key === 'Escape') closeMenu();
    if ($('imageDialog').open && !e.ctrlKey && !e.metaKey) {
      if (e.key === '+' || e.key === '=') $('zoomIn').click();
      if (e.key === '-') $('zoomOut').click();
    }
  });
  const initial = decodeURIComponent(location.hash.slice(1)) || storage.get('place', 'chap_1');
  if (!reveal(initial, false)) reveal('chap_1', false);
  if (initial !== 'chap_1' && $(initial)) requestAnimationFrame(() => reveal(initial));
  else window.scrollTo(0, 0);

  // Descarga, a pedido del lector, los facsímiles, el XML y la 1.0 (ver sw.js).
  // En la carcasa de Android todo está ya en el dispositivo y el botón no se muestra.
  const saveOffline = $('saveOffline');
  if (saveOffline && 'serviceWorker' in navigator && location.hostname !== 'appassets.androidplatform.net') {
    const status = $('saveOfflineStatus');
    saveOffline.hidden = false;
    navigator.serviceWorker.addEventListener('message', e => {
      if (e.data === 'precache-full-done') status.textContent = 'La edición completa quedó guardada en este dispositivo.';
      else if (e.data === 'precache-full-error') status.textContent = 'No se pudo guardar todo. Vuelve a intentarlo con conexión.';
      else return;
      saveOffline.disabled = false;
    });
    saveOffline.addEventListener('click', () => {
      saveOffline.disabled = true;
      status.textContent = 'Guardando facsímiles, XML y la 1.0 (unos 40 MB)…';
      navigator.serviceWorker.ready.then(reg => reg.active.postMessage('precache-full'));
    });
  }
})();
