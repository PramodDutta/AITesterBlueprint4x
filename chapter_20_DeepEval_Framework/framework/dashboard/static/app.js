/* DeepEval Dashboard front end.
 *
 * Live mode talks to dashboard/app.py. Snapshot mode (window.SNAPSHOT set by
 * snapshot/build_static.py) renders a recorded run with no API calls.
 */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmt = n => (n === null || n === undefined) ? '–' : Number(n).toFixed(3);
const num = n => Number(n || 0).toLocaleString('en-US');
const pct = v => `${Math.max(0, Math.min(1, v || 0)) * 100}%`;

const SNAP = window.SNAPSHOT || null;
const CAT_LABEL = { quality: 'Quality', retrieval: 'Retrieval', safety: 'Safety', security: 'Security',
  geval: 'G-Eval', conversational: 'Conversational' };

const state = { config: null, cards: [], results: {}, jobs: {}, polling: null, activeCat: 'all' };

async function api(path, opts = {}) {
  const res = await fetch(path, opts);
  const ct = res.headers.get('content-type') || '';
  const body = ct.includes('json') ? await res.json() : await res.text();
  if (!res.ok) throw new Error((body && body.detail) || body || res.statusText);
  return body;
}

function toast(msg) {
  const t = $('#toast'); t.textContent = msg; t.classList.add('on');
  clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove('on'), 2600);
}

/* ---------------- rendering ---------------- */
function tokenLine(t) {
  if (!t) return '';
  return `${num(t.total)} tokens &middot; target ${num(t.target_tokens)} &middot; judge ${num(t.judge_tokens)} &middot; ${t.calls} calls`;
}

function cardShell(c) {
  const el = document.createElement('article');
  el.className = 'card';
  Object.assign(el.dataset, { key: c.key, cat: c.category, target: c.target, status: 'idle' });
  el.innerHTML = `
    <div class="top">
      <span class="tag ${c.category}">${esc(c.category)}</span>
      <span class="tag target">${esc(c.target)}</span>
      <span class="tag num">#${c.num}</span>
      <span class="thr">&ge; ${c.threshold.toFixed(2)}</span>
    </div>
    <h3>${esc(c.title)}</h3>
    <p class="blurb">${esc(c.blurb)}</p>
    <button class="dslink" title="Edit the file this card reads">${dsLabel(c)}</button>
    <div class="result"></div>
    <div class="actions">
      ${SNAP ? '<span class="btn btn-recorded">&#9673; Recorded</span>'
             : '<button class="btn btn-primary run">Run</button>'}
      <button class="btn btn-outline details">Details</button>
    </div>`;
  if (!SNAP) {
    $('.run', el).onclick = () => runCards([c.key]);
    $('.dslink', el).onclick = () => {
      const cur = state.cards.find(k => k.key === c.key) || c;
      openDatasets(cur.reads || cur.dataset);
    };
  } else {
    $('.dslink', el).disabled = true;
  }
  $('.details', el).onclick = () => openDetails(c.key);
  return el;
}

function resultPanel(c, job, r) {
  const gate = `<u class="gate" style="left:${pct(c.threshold)}"></u>`;
  const running = job && job.state === 'running';
  const queued = job && job.state === 'queued';
  if (running) {
    const done = job.done || 0, total = job.total || 0;
    return `
      <div class="running"><span class="spin"></span>
        ${total ? `case ${Math.min(done + 1, total)}/${total}` : 'starting'} &middot; ${esc(job.source)}</div>
      <div class="prog"><i style="width:${total ? (done / total) * 100 : 4}%"></i></div>`;
  }
  if (!r) {
    return `
      <div class="head">
        <span class="badge idle">${queued ? 'QUEUED' : 'NOT RUN'}</span>
        <div class="cmp">
          <span class="num"><b class="score">–</b><i>score</i></span>
          <span class="op">&ge;</span>
          <span class="num"><b class="thr-val">${c.threshold.toFixed(2)}</b><i>threshold</i></span>
        </div>
      </div>
      <div class="bar"><i class="fill" style="width:0"></i>${gate}</div>
      <p class="hint">${esc(c.hint)}</p>
      <p class="idle-msg">${queued ? 'Waiting for the judge.' : 'Not run yet.'}</p>`;
  }
  const st = r.status;
  const cls = st === 'pass' ? 'pass' : st === 'fail' ? 'fail' : 'error';
  const errorNote = job && job.state === 'error' ? `<p class="err-text">${esc(job.error)}</p>` : '';
  return `
    <div class="head">
      <span class="badge ${cls}">${st.toUpperCase()}</span>
      <div class="cmp">
        <span class="num"><b class="score ${cls}">${fmt(r.score)}</b><i>score</i></span>
        <span class="op">&ge;</span>
        <span class="num"><b class="thr-val">${r.threshold.toFixed(2)}</b><i>threshold</i></span>
      </div>
    </div>
    <div class="bar"><i class="fill ${cls === 'pass' ? '' : 'fail'}" style="width:${pct(r.score)}"></i>${gate}</div>
    <p class="hint">${esc(c.hint)}</p>
    ${errorNote}
    <p class="reason">${esc(r.reason || '')}</p>
    <div class="meta">${num(r.latency_ms)} ms &middot; ${r.cases_passed}/${r.cases_run} passed &middot; of ${r.cases_total} cases${r.source && r.source !== 'golden' ? ' &middot; ' + esc(r.source) : ''}</div>
    <div class="meta tok">${tokenLine(r.tokens)}</div>`;
}

function updateCard(key) {
  const c = state.cards.find(x => x.key === key);
  const el = $(`.card[data-key="${key}"]`);
  if (!c || !el) return;
  const job = state.jobs[key];
  const r = state.results[key];
  $('.result', el).innerHTML = resultPanel(c, job, r);
  const busy = job && (job.state === 'running' || job.state === 'queued');
  el.classList.toggle('is-running', !!(job && job.state === 'running'));
  el.dataset.status = busy ? 'pending' : (r ? r.status : 'idle');
  const run = $('.run', el);
  if (run) {
    run.disabled = busy;
    run.innerHTML = job && job.state === 'running' ? '<span class="spin"></span> Running'
      : job && job.state === 'queued' ? 'Queued' : (r ? 'Run again' : 'Run');
  }
  $('.details', el).disabled = !r;
}

function renderGrid() {
  const grid = $('#grid');
  grid.innerHTML = '';
  state.cards.forEach(c => grid.appendChild(cardShell(c)));
  state.cards.forEach(c => updateCard(c.key));
  applyFilters();
}

function renderChips() {
  const box = $('#filters');
  box.innerHTML = '<span>Categories:</span>';
  ['all', ...state.config.categories].forEach(cat => {
    const b = document.createElement('button');
    b.className = 'chip' + (cat === state.activeCat ? ' on' : '');
    b.dataset.cat = cat;
    b.textContent = cat === 'all' ? 'All' : (CAT_LABEL[cat] || cat);
    b.onclick = () => { state.activeCat = cat; $$('.chip').forEach(x => x.classList.toggle('on', x === b)); applyFilters(); };
    box.appendChild(b);
  });
}

function visibleCards() {
  return $$('.card').filter(c => !c.classList.contains('hide'));
}

function applyFilters() {
  const cat = state.activeCat, tgt = $('#target').value;
  $$('.card').forEach(c => c.classList.toggle('hide',
    !((cat === 'all' || c.dataset.cat === cat) && (tgt === 'all' || c.dataset.target === tgt))));
  const vis = visibleCards();
  const by = s => vis.filter(c => c.dataset.status === s).length;
  const pass = by('pass'), fail = by('fail') + by('error');
  $('#n-pass').textContent = pass;
  $('#n-fail').textContent = fail;
  $('#n-pending').textContent = vis.length - pass - fail;
}

function renderStatus(s) {
  const cb = s.chatbot || {}, rg = s.rag || {}, j = s.judge || {};
  const model = (state.config && state.config.targets.chatbot.model) || cb.model || '';
  $('#dot-chatbot').className = 'dot ' + (cb.up ? 'up' : 'down');
  $('#st-chatbot').innerHTML = cb.up ? `subsystem A &middot; ${esc(cb.model || model)}`
    : `subsystem A &middot; down (${esc(cb.url || '')})`;
  $('#dot-rag').className = 'dot ' + (rg.up ? 'up' : 'down');
  $('#st-rag').innerHTML = rg.up
    ? `subsystem B &middot; ${esc(rg.embed || 'embed')} + Chroma${rg.chunks != null ? ' &middot; ' + rg.chunks + ' chunks' : ''}`
    : `subsystem B &middot; down (${esc(rg.url || '')})`;
  $('#dot-judge').className = 'dot ' + (j.configured ? 'up' : 'down');
  $('#st-judge').innerHTML = `${esc(j.provider || '')} &middot; ${esc(j.model || '')}${j.configured ? '' : ' &middot; no key'}`;
  if (s.tokens) renderTokens(s.tokens);
}

function renderTokens(t) {
  $('#st-tokens').innerHTML = `${num(t.total)} total &middot; ${num(t.calls)} calls`;
  $('#st-split').innerHTML = `target ${num(t.target_tokens)} &middot; judge ${num(t.judge_tokens)}`;
}

/* ---------------- details modal ---------------- */
function openDetails(key) {
  const c = state.cards.find(x => x.key === key);
  const d = state.results[key];
  if (!d) return;
  $('#m-title').textContent = c.title;
  $('#m-sub').textContent = `${d.cases_run} of ${d.cases_total} cases · ${d.cases_passed} passed · threshold ≥ ${d.threshold.toFixed(2)} · ${num(d.latency_ms)} ms · ${d.source || 'golden'} · ran ${d.ran_at || ''}`;
  $('#m-body').innerHTML = (d.rows || []).map(row => {
    const cls = row.error ? 'error' : row.passed ? 'pass' : 'fail';
    const label = row.error ? 'ERROR' : row.passed ? 'PASS' : 'FAIL';
    const turns = row.turns ? row.turns.map(t => `
        <div class="turn"><b>user</b><pre>${esc(t.user)}</pre></div>
        <div class="turn"><b>assistant</b><pre>${esc(t.assistant || '(empty reply)')}</pre>
          ${t.sources && t.sources.length ? `<div class="src">${t.sources.map(s => `<span>${esc(s)}</span>`).join('')}</div>` : ''}</div>`).join('') : '';
    const single = row.turns ? '' : `
        ${row.input && row.input !== row.label ? `<span class="lbl">input</span><pre>${esc(row.input)}</pre>` : ''}
        <span class="lbl">reply</span><pre>${esc(row.actual_output || '(empty reply)')}</pre>
        ${row.expected_output ? `<span class="lbl">expected</span><pre>${esc(row.expected_output)}</pre>` : ''}
        ${row.sources && row.sources.length ? `<span class="lbl">retrieved</span><div class="src">${row.sources.map(s => `<span>${esc(s)}</span>`).join('')}</div>` : ''}`;
    return `
      <div class="case">
        <div class="h">
          <span class="badge ${cls}">${label}</span>
          <span class="score ${cls}">${fmt(row.score)}</span>
          <span class="vs">&ge; ${d.threshold.toFixed(2)}</span>
          <span class="q">${esc(row.label)}</span>
        </div>
        ${turns}${single}
        ${row.error ? `<p class="err-text">${esc(row.error)}</p>` : ''}
        ${row.reason ? `<p class="why">${esc(row.reason)}</p>` : ''}
      </div>`;
  }).join('') || '<p>No cases recorded.</p>';
  $('#mask').classList.add('on');
}

/* ---------------- runs + polling ---------------- */
async function runCards(keys) {
  if (!keys.length) { toast('No visible cards to run.'); return; }
  const source = $('#source').value;
  const cases = Number($('#cases').value) || 0;
  try {
    const r = await api('/api/run', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ keys, cases, source }) });
    if (keys.length > 1) toast(`Queued ${r.queued.length} card${r.queued.length === 1 ? '' : 's'}.`);
    r.queued.forEach(k => { state.jobs[k] = { key: k, state: 'queued', source }; updateCard(k); });
    applyFilters();
    startPolling();
  } catch (e) { toast(e.message); }
}

function startPolling() {
  if (state.polling) return;
  $('#btn-stop').disabled = false;
  state.polling = setInterval(pollJobs, 1000);
  pollJobs();
}

async function pollJobs() {
  try {
    const r = await api('/api/jobs');
    Object.entries(r.jobs).forEach(([k, j]) => {
      const prev = state.jobs[k];
      state.jobs[k] = j;
      if (j.result) state.results[k] = j.result;
      if (!prev || prev.state !== j.state || prev.done !== j.done || j.state === 'running') updateCard(k);
    });
    renderTokens(r.tokens);
    applyFilters();
    if (!r.active) {
      clearInterval(state.polling); state.polling = null;
      $('#btn-stop').disabled = true;
    }
  } catch (e) { /* server restarting: keep polling */ }
}

async function refreshStatus() {
  try { renderStatus(await api('/api/status')); } catch (e) { /* ignore */ }
}

async function loadConfig() {
  const source = $('#source').value || 'golden';
  state.config = await api(`/api/config?source=${encodeURIComponent(source)}`);
  state.cards = state.config.cards;
}

function syncCasesControl() {
  const sel = $('#cases');
  const csv = $('#source').value.startsWith('csv:');
  let opt = $('option[value="set"]', sel);
  if (csv) {
    if (!opt) { opt = new Option('set', 'set'); sel.add(opt); }
    if (sel.value !== 'set') sel.dataset.prev = sel.value;
    sel.value = 'set';
  } else if (opt) {
    opt.remove();
    sel.value = sel.dataset.prev || '1';
  }
  sel.disabled = csv;
  sel.title = csv ? 'A CSV question set defines its own number of questions' : '';
}

function dsLabel(c) {
  const n = c.cases_total;
  return `reads: ${esc(c.reads_label || c.dataset + '.json')} &middot; ${n} case${n === 1 ? '' : 's'}`;
}

async function onSourceChange() {
  syncCasesControl();
  await loadConfig();
  state.cards.forEach(c => {
    const el = $(`.card[data-key="${c.key}"] .dslink`);
    if (el) el.innerHTML = dsLabel(c);
  });
}

/* ---------------- datasets modal ---------------- */
const dsState = { list: null, current: null };

async function openDatasets(focus) {
  $('#ds-mask').classList.add('on');
  dsState.list = await api('/api/datasets');
  renderDsList();
  selectDataset(focus || (dsState.current && dsState.current.id) || dsState.list.datasets[0].name);
}

function renderDsList() {
  const box = $('#ds-list');
  const cur = dsState.current && dsState.current.id;
  box.innerHTML = '<h4>Golden datasets (JSON)</h4>' + dsState.list.datasets.map(d => `
    <button class="ds-item ${cur === d.name ? 'on' : ''}" data-id="${esc(d.name)}">
      <b>${esc(d.title)}</b>
      <code>${esc(d.name)}.json &middot; ${d.count} cases &middot; ${d.used_by.length} cards</code>
      ${d.error ? `<code class="bad">${esc(d.error)}</code>` : ''}
    </button>`).join('') +
    '<h4>CSV question sets</h4>' + dsState.list.question_sets.map(q => `
    <button class="ds-item ${cur === 'csv:' + q.size ? 'on' : ''}" data-id="csv:${q.size}">
      <b>${q.size} question${q.size > 1 ? 's' : ''}</b>
      <code>${esc(q.file)} &middot; ${q.count} rows</code>
      ${q.error ? `<code class="bad">${esc(q.error)}</code>` : ''}
    </button>`).join('');
  $$('.ds-item', box).forEach(b => b.onclick = () => selectDataset(b.dataset.id));
}

function setDsMsg(text, ok) {
  const m = $('#ds-msg'); m.textContent = text || ''; m.className = 'ds-msg ' + (ok ? 'ok' : 'bad');
}

async function selectDataset(id) {
  setDsMsg('');
  if (id.startsWith('csv:')) {
    const size = Number(id.slice(4));
    const q = dsState.list.question_sets.find(x => x.size === size);
    const text = await api(`/api/questions/${size}`);
    dsState.current = { id, kind: 'csv', size, columns: q.columns };
    $('#ds-title').textContent = `CSV question set: ${size} question${size > 1 ? 's' : ''}`;
    $('#ds-desc').textContent = 'A separate, spreadsheet-friendly question source. Pick it in the "Question source" control; the question-answer cards then run on these rows instead of the golden datasets. Separate multiple context facts or sources with " | ".';
    $('#ds-fields').innerHTML = `columns: <b>${q.columns.join(', ')}</b> &middot; target is chatbot, rag or both`;
    $('#ds-usedby').textContent = 'Used by: ' + q.used_by.map(c => `#${c.num} ${c.title}`).join(', ');
    $('#ds-text').value = text;
  } else {
    const d = dsState.list.datasets.find(x => x.name === id);
    const r = await api(`/api/datasets/${id}`);
    dsState.current = { id, kind: 'json', template: r.schema.template };
    $('#ds-title').textContent = r.schema.title;
    $('#ds-desc').textContent = r.schema.description;
    $('#ds-fields').innerHTML = `required: <b>${r.schema.required.join(', ')}</b>` +
      (r.schema.optional.length ? ` &middot; optional: ${r.schema.optional.join(', ')}` : '');
    $('#ds-usedby').textContent = 'Used by: ' + (d ? d.used_by.map(c => `#${c.num} ${c.title}`).join(', ') : '');
    $('#ds-text').value = r.raw !== undefined ? r.raw : JSON.stringify(r.data, null, 2);
    if (r.error) setDsMsg(r.error, false);
  }
  renderDsList();
}

function dsAddCase() {
  const cur = dsState.current; if (!cur) return;
  const ta = $('#ds-text');
  if (cur.kind === 'csv') {
    const n = ta.value.trim().split('\n').length;
    ta.value = ta.value.replace(/\s*$/, '\n') + `q${n},both,"New question?","Expected answer","",""\n`;
  } else {
    let data;
    try { data = JSON.parse(ta.value); } catch (e) { setDsMsg('Fix the JSON first: ' + e.message, false); return; }
    data.push({ ...cur.template, id: `new-case-${data.length + 1}` });
    ta.value = JSON.stringify(data, null, 2);
  }
  ta.scrollTop = ta.scrollHeight;
  setDsMsg('Case added. Save to keep it.', true);
}

function dsFormat() {
  const cur = dsState.current; if (!cur || cur.kind !== 'json') return;
  try { $('#ds-text').value = JSON.stringify(JSON.parse($('#ds-text').value), null, 2); setDsMsg(''); }
  catch (e) { setDsMsg('Invalid JSON: ' + e.message, false); }
}

async function dsSave() {
  const cur = dsState.current; if (!cur) return;
  const text = $('#ds-text').value;
  try {
    let r;
    if (cur.kind === 'csv') {
      r = await api(`/api/questions/${cur.size}`, { method: 'PUT', headers: { 'Content-Type': 'text/plain' }, body: text });
    } else {
      let data;
      try { data = JSON.parse(text); } catch (e) { setDsMsg('Invalid JSON: ' + e.message, false); return; }
      r = await api(`/api/datasets/${cur.id}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data) });
    }
    setDsMsg(`Saved ${r.saved} (${r.count} cases).`, true);
    dsState.list = await api('/api/datasets');
    renderDsList();
    await onSourceChange();
  } catch (e) { setDsMsg(e.message, false); }
}

/* ---------------- boot ---------------- */
function wireModals() {
  $$('.mask').forEach(m => {
    m.onclick = e => { if (e.target === m) m.classList.remove('on'); };
    $('[data-close]', m).onclick = () => m.classList.remove('on');
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') $$('.mask').forEach(m => m.classList.remove('on')); });
}

async function bootLive() {
  await loadConfig();
  const sel = $('#source');
  sel.innerHTML = state.config.sources.map(s =>
    `<option value="${esc(s.value)}"${s.error ? ' disabled' : ''}>${esc(s.label)}${s.error ? ' (missing)' : ''}</option>`).join('');
  sel.value = state.config.default_source;
  if (sel.value !== 'golden') await loadConfig();
  syncCasesControl();
  $('#judge').value = state.config.judge.model;
  state.results = await api('/api/results');
  renderChips();
  renderGrid();
  refreshStatus();
  setInterval(refreshStatus, 10000);

  $('#target').onchange = applyFilters;
  sel.onchange = onSourceChange;
  $('#btn-runall').onclick = () => runCards(visibleCards().map(c => c.dataset.key));
  $('#btn-stop').onclick = async () => { await api('/api/stop', { method: 'POST' }); toast('Stopping after the current case.'); };
  $('#btn-reset-tokens').onclick = async () => renderTokens(await api('/api/tokens/reset', { method: 'POST' }));
  $('#btn-datasets').onclick = () => openDatasets();
  $('#ds-add').onclick = dsAddCase;
  $('#ds-format').onclick = dsFormat;
  $('#ds-save').onclick = dsSave;
  $('#ds-text').addEventListener('keydown', e => {
    if ((e.metaKey || e.ctrlKey) && e.key === 's') { e.preventDefault(); dsSave(); }
  });

  const jobs = await api('/api/jobs');
  if (jobs.active) startPolling();
}

function bootSnapshot() {
  state.config = SNAP.config;
  state.cards = SNAP.config.cards;
  state.results = SNAP.results || {};
  $$('.live-only').forEach(e => e.remove());
  $('#subtitle').innerHTML = 'Recorded run &middot; chatbot and RAG pipeline graded by a judge model';
  $('#judge').value = SNAP.config.judge.model;
  const note = $('#snapshot-note');
  note.hidden = false;
  note.innerHTML = `<b>This is a recorded run, not a live one.</b>
    Every score, reason, latency and token count below came from one real execution on
    ${esc(SNAP.captured_at || '')} against a running chatbot and RAG pipeline, judged by
    ${esc(SNAP.config.judge.model)}. A static page cannot call a model, so the Run buttons are
    replaced by a Recorded badge; everything else, including the per-case Details, is the real output.`;
  renderChips();
  renderGrid();
  renderStatus(SNAP.status || {});
  if (SNAP.tokens) renderTokens(SNAP.tokens);
  $('#target').onchange = applyFilters;
}

wireModals();
Promise.resolve().then(SNAP ? bootSnapshot : bootLive)
  .catch(e => toast('Could not load the dashboard: ' + e.message));
