const workspace = document.querySelector('#workspace');
const names = {
  vector: 'Vanilla Vector RAG',
  temporal_vector: 'Temporal Vector RAG',
  graph: 'SelfGraph ablation',
  temporal_graph: 'Full SelfGraph',
  temporal_graph_v2: 'Revised SelfGraph',
  temporal_vector_v2: 'Matched temporal vector',
  direct: 'Direct event ordering',
  timeline: 'Evidence-first timeline',
  pairwise: 'Pairwise event ordering',
  pairwise_binary: 'Binary pairwise ordering',
  anchored: 'Source-anchored event ordering',
  pairwise_local: 'Independent pair comparisons',
};
const state = { status: {}, cases: [], investigation: null, inspected: null, runs: [], run: null, filter: 'all' };
const example = 'Which earlier notification does S.R.O. 128-AIN/2017 repeal, and what customs duty concession does it introduce?';
const escape = (value = '') => String(value).replace(/[&<>"']/g, char =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
const format = (value, digits = 0) => value == null ? '—' : new Intl.NumberFormat('en', { maximumFractionDigits: digits }).format(value);
const percent = value => value == null ? '—' : `${(100 * value).toFixed(1)}%`;
const taskName = value => (value || '').replaceAll('_', ' ');
const hero = (title, text) => `<section class="hero"><h1>${title}</h1><p>${text}</p></section>`;
const notice = text => `<p class="notice">${escape(text)}</p>`;
const options = (items, selected) => items.map(([id, name]) =>
  `<option value="${escape(id)}"${selected === id ? ' selected' : ''}>${escape(name)}</option>`).join('');

async function api(path, body) {
  const response = await fetch(path, body ? {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  } : undefined);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request could not be completed');
  return data;
}

function sourceDetails(item) {
  const s = item.source;
  const dates = [
    ['Effective', s.effective_date], ['Issued', s.issuance_date], ['Published', s.publication_date],
    ['Archive date', s.archive_date], ['OCR date', s.ocr_identifier_date],
  ].filter(([, value]) => value).map(([label, value]) => `${label} ${value}`).join(' · ');
  const safeUrl = typeof s.source_url === 'string' && s.source_url.startsWith('https://github.com/icsetepa44/TIDE/')
    ? s.source_url : '';
  return `<details>
    <summary>${escape(s.title || s.instrument || s.document)} <span class="meta"> · ${escape(item.applicability)}</span></summary>
    <p class="meta">${escape(s.id)} · ${escape(item.retrieval_path)}</p>
    <p class="meta">${escape(dates)}</p>
    <p class="source-text">${escape(item.text)}</p>
    <p class="meta">Excerpt characters ${escape(item.text_offsets.join('–'))} · rank ${item.rank}</p>
    ${safeUrl ? `<a class="small-link" target="_blank" rel="noopener" href="${escape(safeUrl)}">Original OCR record ↗</a>` : ''}
  </details>`;
}

function questionInputs(q) {
  return `${q.scenario ? notice(q.scenario) : ''}
    ${q.statement ? notice(q.statement) : ''}
    ${q.misaligned_context ? `<details><summary>Supplied context</summary><p>${escape(q.misaligned_context)}</p></details>` : ''}
    ${q.options ? `<ol>${q.options.map(item => `<li>${escape(item)}</li>`).join('')}</ol>` : ''}
    ${q.events_shuffled ? `<ol>${q.events_shuffled.map(item => `<li>${escape(item)}</li>`).join('')}</ol>` : ''}`;
}

function resultPanel(result, showEvidence = true) {
  const trace = result.trace;
  const answer = result.answer;
  if (!trace) return `<section class="panel"><h2>${escape(names[result.system])}</h2>${notice(result.status || 'Unavailable')}</section>`;
  const accuracy = result.score == null ? '' : ` · scored ${percent(result.score)}`;
  const date = trace.as_of ? ` · as of ${escape(trace.as_of)}` : '';
  let displayAnswer = answer;
  try {
    const parsed = JSON.parse(answer);
    if (parsed?.choice_index != null) displayAnswer = `Option ${parsed.choice_index + 1}${parsed.reasoning ? '\n' + parsed.reasoning : ''}`;
    if (parsed?.ordered_indices) displayAnswer = `Event order ${parsed.ordered_indices.map(i => i + 1).join(' → ')}`;
    if (parsed?.verdict) displayAnswer = `${parsed.verdict}${parsed.reasoning ? '\n' + parsed.reasoning : ''}`;
  } catch { /* Free-form answers are already readable. */ }
  return `<section class="panel">
    <h2>${escape(names[result.system] || result.system)}</h2>
    <p class="meta">${format(trace.latency_ms)} ms retrieval · ${format(trace.context_tokens)} tokens${date}${accuracy}
      ${result.generation_ms != null ? ` · ${format(result.generation_ms)} ms answer` : ''}</p>
    <p class="answer">${escape(displayAnswer || (result.status === 'unscored' ? 'Answer scoring unavailable.' : trace.answerability))}</p>
    ${showEvidence ? `<h3>Source evidence · ${trace.evidence.length}</h3>
    <div class="source-stack">${trace.evidence.map(sourceDetails).join('')}</div>` : ''}
  </section>`;
}

function relationships(result) {
  if (!result?.trace) return notice('Run an investigation or open a case in Benchmark Arena.');
  const trace = result.trace;
  return `<h2 class="section-title">Retrieved relationships</h2>
    ${trace.relationships.length ? `<div class="table-wrap"><table>
      <thead><tr><th>Relationship</th><th>Target</th><th>Date and scope</th><th>Source evidence</th></tr></thead>
      <tbody>${trace.relationships.map(edge => `<tr><td class="accent">${escape(edge.type)}</td>
        <td>${escape(edge.target || edge.to)}${edge.target_in_corpus === false ? '<br><span class="meta">Target unresolved in corpus</span>' : ''}</td>
        <td>${escape(edge.event_time || 'Date unresolved')}<br><span class="meta">${escape(edge.scope || '')}</span></td>
        <td><details><summary>${escape(edge.source_id)}</summary><blockquote>${escape(edge.quote || '')}</blockquote>
        <p class="meta">${escape(edge.from)} → ${escape(edge.to)}</p></details></td></tr>`).join('')}</tbody>
    </table></div>` : notice('This evidence set contains no retrieved change relationships.')}
    ${trace.excluded.length ? `<h2 class="section-title">Excluded evidence</h2>
      <div class="panel">${trace.excluded.map(item => `<p class="meta">${escape(item.source_id)} · ${escape(item.reason)}</p>`).join('')}</div>` : ''}
  `;
}

function investigation() {
  workspace.innerHTML = hero('Investigation Room', 'The right regulation. At the right time. With proof.') + `
    <form id="investigation-form">
      <div class="field"><label for="question">Regulatory question</label>
        <textarea id="question" name="question" maxlength="3000" placeholder="Ask about a Bangladesh customs regulation" required>${escape(state.investigation?.input || example)}</textarea></div>
      <div class="fields">
        <div class="field"><label for="case">TIDE development case</label><select id="case" name="case_id">
          <option value="">Custom question</option>${options(state.cases.map(item => [item.id, taskName(item.task) + ' · ' + item.question.slice(0, 95)]), state.investigation?.case_id)}
        </select></div>
        <div class="field"><label for="investigation-date">Historical date</label><input type="date" id="investigation-date" name="date" value="${escape(state.investigation?.date || '')}"></div>
      </div>
      <div class="actions"><label class="checkbox"><input type="checkbox" name="generate"${state.status.generation_configured ? ' checked' : ' disabled'}>Generate answers</label>
        <button class="primary" type="submit">Compare retrieval →</button></div>
    </form>
    <p id="status-line" role="status"></p><div id="investigation-results"></div>`;
  const form = document.querySelector('#investigation-form');
  form.case_id.addEventListener('change', () => {
    const selected = state.cases.find(item => item.id === form.case_id.value);
    if (selected) form.question.value = selected.question;
  });
  form.question.addEventListener('input', () => { form.case_id.value = ''; });
  const output = document.querySelector('#investigation-results');
  const render = data => {
    const result = data.results.find(item => item.system === 'temporal_graph_v2');
    output.innerHTML = `${questionInputs(data.question)}
      <div class="grid">${data.results.map(item => resultPanel(item)).join('')}</div>
      <div class="actions section-title"><a class="button" href="#evidence">Inspect relationships →</a>
      <span class="meta">${escape(result?.trace.date_resolution || '')}</span></div>`;
  };
  if (state.investigation?.data) render(state.investigation.data);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const button = form.querySelector('button');
    const status = document.querySelector('#status-line');
    button.disabled = true;
    status.textContent = 'Retrieving source evidence…';
    const input = form.question.value;
    const date = form.date.value || null;
    const case_id = form.case_id.value || null;
    try {
      const data = await api('/api/investigate', { question: input, date, case_id, generate: form.generate.checked });
      state.investigation = { input, date, case_id, data };
      state.inspected = data.results.find(item => item.system === 'temporal_graph_v2');
      render(data);
      status.textContent = 'Comparison complete.';
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
}

function timeMachine() {
  workspace.innerHTML = hero('Regulatory Time Machine', 'Trace an instrument’s source evidence and supported changes as of a historical date.') + `
    <form id="timeline-form"><div class="fields">
      <div class="field"><label for="instrument">Instrument or subject</label><input id="instrument" name="question" value="When does SRO 182-AIN/2010 take effect under the baggage rules?" required></div>
      <div class="field"><label for="snapshot">Historical date</label><input id="snapshot" name="date" type="date" value="2010-06-30" required></div>
    </div><div class="actions"><button class="primary">Retrieve snapshot →</button></div></form>
    <p id="status-line" role="status"></p><div id="timeline-results"></div>`;
  const form = document.querySelector('#timeline-form');
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const button = form.querySelector('button');
    const status = document.querySelector('#status-line');
    button.disabled = true;
    status.textContent = 'Retrieving graph evidence…';
    try {
      const data = await api('/api/investigate', {
        question: form.question.value, date: form.date.value, systems: ['temporal_graph_v2'], generate: false,
      });
      const result = data.results[0];
      const { trace } = result;
      state.inspected = result;
      const events = trace.evidence.flatMap(item => [
        ['Explicit commencement', item.source.effective_date, item.source.title || item.source.id],
        ['Dated instrument header', item.source.issuance_date, item.source.document],
      ]).filter(item => item[1]);
      for (const edge of trace.relationships) {
        if (edge.event_time) events.push([taskName(edge.type), edge.event_time, edge.target || edge.source_id]);
      }
      const distinct = [...new Map(events.map(item => [item.join('|'), item])).values()].sort((l, r) => l[1].localeCompare(r[1]));
      document.querySelector('#timeline-results').innerHTML = `<h2 class="section-title">Snapshot · ${escape(trace.as_of)}</h2>
        ${distinct.length ? `<div class="timeline">${distinct.map(([kind, date, text]) => `
          <div class="event"><p class="meta accent">${escape(date)} · ${escape(kind)}</p><h3>${escape(text)}</h3></div>`).join('')}</div>`
          : notice('The retrieved evidence does not establish a dated legal event.')}
        <div class="grid">${resultPanel(result)}</div>${relationships(result)}`;
      status.textContent = 'Historical retrieval complete.';
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  form.date.addEventListener('change', () => { if (!form.querySelector('button').disabled) form.requestSubmit(); });
}

function inspect() {
  workspace.innerHTML = hero('Evidence Inspector', 'Read the original passages and trace the relationships returned by SelfGraph.') +
    (state.inspected ? `<div class="grid">${resultPanel(state.inspected)}</div>` : '') + relationships(state.inspected);
}

function matchFilter(caseItem, graphSystem, baselineSystem) {
  const a = caseItem.scores[baselineSystem]?.score;
  const b = caseItem.scores[graphSystem]?.score;
  if (state.filter === 'all') return true;
  if (a == null || b == null) return state.filter === 'unavailable';
  if (state.filter === 'wins') return b === 1 && a !== 1;
  if (state.filter === 'losses') return a === 1 && b !== 1;
  if (state.filter === 'correct') return a === 1 && b === 1;
  return state.filter === 'incorrect' && a !== 1 && b !== 1;
}

function arenaContent() {
  const output = document.querySelector('#arena-results');
  const run = state.run;
  if (!run) { output.innerHTML = notice('No experiment has reported metrics yet.'); return; }
  const { manifest, metrics } = run;
  const recallMode = !manifest.model;
  const systems = manifest.systems;
  const baselineSystem = manifest.retrieval_system ? 'direct' : 'vector';
  const graphSystem = manifest.retrieval_system ? systems.find(system => system !== 'direct')
    : systems.includes('temporal_graph_v2') ? 'temporal_graph_v2' : 'temporal_graph';
  const primary = metrics?.paired.find(item => item.system === graphSystem && item.reference === baselineSystem &&
    item.metric === (recallMode ? 'evidence_recall' : 'answer_accuracy'));
  const cases = run.cases.filter(caseItem => matchFilter(caseItem, graphSystem, baselineSystem));
  output.innerHTML = `
    <p class="notice">${escape(manifest.split)} · ${format(metrics?.processed ?? 0)}/${format(metrics?.planned ?? (systems.length * manifest.case_ids.length))} system–case pairs
      · ${escape(metrics?.status || 'incomplete')} · ${escape(manifest.answer_scoring)}
      ${primary ? ` · ${escape(names[graphSystem])} vs. ${escape(names[baselineSystem])} ${primary.absolute_pp >= 0 ? '+' : ''}${format(primary.absolute_pp, 2)} pp` : ''}</p>
    <div class="grid arena">${systems.map(system => {
      const item = metrics?.systems[system];
      const value = recallMode ? item?.macro_evidence_recall : item?.macro_accuracy;
      return `<section class="panel"><h3>${escape(names[system])}</h3>
        <p class="score">${percent(value)}</p><p class="meta">${recallMode ? 'Macro evidence recall' : 'Macro answer score'}</p>
        ${value != null ? `<div class="track" aria-hidden="true"><span style="width:${Math.min(100, 100 * value)}%"></span></div>` : ''}
        <p class="meta">${recallMode ? `${format(item?.evidence_cases)} provenance cases` : `${format(item?.evaluated)}/${format(item?.processed)} scored`}</p>
        ${manifest.retrieval_system ? `<p class="meta">${percent(item?.mean_event_pairwise_accuracy)} mean pairwise accuracy</p>` : ''}
        <p class="meta">p50 ${format(item?.retrieval_ms?.p50)} ms · p95 ${format(item?.retrieval_ms?.p95)} ms</p>
        <p class="meta">API spend est. $${format((item?.answer_estimated_usd || 0) + (item?.judge_estimated_usd || 0), 4)}</p></section>`;
    }).join('')}</div>
    <h2 class="section-title">Task performance</h2>
    <div class="table-wrap"><table><thead><tr><th>Task</th>${systems.map(system => `<th>${escape(names[system])}</th>`).join('')}</tr></thead>
      <tbody>${manifest.tasks.map(task => `<tr><td>${escape(taskName(task))}</td>${systems.map(system => {
        const item = metrics?.systems[system]?.tasks?.[task];
        return `<td>${percent(recallMode ? item?.evidence_recall : item?.answer_accuracy)} <span class="meta">(${format(recallMode ? item?.evidence_cases : item?.evaluated)})</span></td>`;
      }).join('')}</tr>`).join('')}</tbody></table></div>
    <h2 class="section-title">Experiment configuration</h2>
    <p class="meta">${escape(manifest.model || 'Evidence retrieval only')} · top ${manifest.top_k} · ${format(manifest.max_evidence_tokens)} evidence tokens · corpus ${escape(manifest.corpus.corpus_sha256.slice(0, 12))} · ${manifest.case_ids.length} selected questions</p>
    <h2 class="section-title">Case evidence</h2>
    <label for="outcome">Outcome filter</label><select id="outcome">${options([
      ['all', 'All cases'], ['correct', 'Both systems correct'], ['wins', 'Comparison correct, baseline incorrect'],
      ['losses', 'Baseline correct, comparison incorrect'], ['incorrect', 'Both systems incorrect'], ['unavailable', 'Evaluation unavailable'],
    ], state.filter)}</select>
    <div class="table-wrap"><table>
      <thead><tr><th>Case</th><th>Task</th><th>${escape(names[baselineSystem])}</th><th>${escape(names[graphSystem])}</th></tr></thead>
      <tbody>${cases.map(item => `<tr><td><button data-case="${escape(item.id)}">${escape(item.question)}</button></td>
        <td class="meta">${escape(taskName(item.task))}</td><td>${percent(item.scores[baselineSystem]?.score)}</td><td>${percent(item.scores[graphSystem]?.score)}</td></tr>`).join('')}</tbody>
    </table></div>${cases.length ? '' : notice('No cases match this filter.')}<div id="saved-case"></div>`;
  output.querySelector('#outcome').addEventListener('change', event => {
    state.filter = event.target.value;
    arenaContent();
    document.querySelector('#outcome').focus();
  });
  output.querySelectorAll('[data-case]').forEach(button => button.addEventListener('click', async () => {
    const target = document.querySelector('#saved-case');
    target.innerHTML = notice('Loading the saved evidence…');
    try {
      const data = await api(`/api/runs/${encodeURIComponent(manifest.name)}/case/${encodeURIComponent(button.dataset.case)}`);
      state.inspected = data.results.find(item => item.system === graphSystem) || data.results[0];
      target.innerHTML = `<h2 class="section-title">${escape(data.id)} · ${escape(taskName(data.task))}</h2>
        <p>${escape(data.question.question)}</p>${questionInputs(data.question)}
        <div class="grid">${data.results.map(item => resultPanel(item)).join('')}</div>
        <a class="button section-title" href="#evidence">Inspect graph relationships →</a>`;
      target.scrollIntoView({ block: 'start' });
    } catch (error) { target.innerHTML = notice(error.message); }
  }));
}

async function arena() {
  workspace.innerHTML = hero('Benchmark Arena', 'Compare matched experiments on the public TIDE benchmark.') +
    '<label for="run">Experiment run</label><select id="run" aria-label="Experiment run"></select><div id="arena-results"></div>';
  try {
    state.runs = await api('/api/runs');
    const dropdown = document.querySelector('#run');
    if (!dropdown) return;
    const first = state.runs.find(run => run.split === 'heldout' && run.model && run.status === 'complete')
      || state.runs.find(run => run.status === 'complete') || state.runs[0];
    const selected = state.run?.manifest.name || first?.name;
    dropdown.innerHTML = options(state.runs.map(run => [run.name, `${run.name} · ${run.split} · ${run.status}`]), selected);
    const load = async name => {
      if (name) state.run = await api(`/api/runs/${encodeURIComponent(name)}`);
      if (document.querySelector('#arena-results')) arenaContent();
    };
    dropdown.addEventListener('change', () => {
      state.filter = 'all';
      load(dropdown.value).catch(error => { document.querySelector('#arena-results').innerHTML = notice(error.message); });
    });
    await load(selected);
  } catch (error) {
    const output = document.querySelector('#arena-results');
    if (output) output.innerHTML = notice(error.message);
  }
}

function route() {
  const path = location.hash.slice(1) || 'investigation';
  for (const a of document.querySelectorAll('nav a')) {
    if (a.hash === '#' + path) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  }
  if (path === 'benchmark') arena();
  else if (path === 'evidence') inspect();
  else if (path === 'time-machine') timeMachine();
  else investigation();
}
window.addEventListener('hashchange', route);
route();

Promise.all([api('/api/status'), api('/api/questions')]).then(([status, cases]) => {
  state.status = status;
  state.cases = cases;
  document.querySelector('#download').hidden = !status.download_available;
  document.querySelector('#corpus-status').textContent = status.corpus
    ? `TIDE · ${format(status.corpus.documents)} sources · ${status.graph_backend} (${status.graph_scope})`
    : 'TIDE corpus unavailable';
  if (document.querySelector('#case')) {
    const generate = document.querySelector('#investigation-form').generate;
    generate.disabled = !status.generation_configured;
    generate.checked = status.generation_configured;
    document.querySelector('#case').insertAdjacentHTML('beforeend', options(cases.map(item =>
      [item.id, taskName(item.task) + ' · ' + item.question.slice(0, 95)])));
  }
}).catch(error => { document.querySelector('#corpus-status').textContent = error.message; });
