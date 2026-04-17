function renderIncidentHeader(incident) {
  const el = document.getElementById('incident-header');
  el.innerHTML = `
    <h2>${esc(incident.title)}</h2>
    <div class="incident-meta-row">
      <span class="badge badge-${incident.severity}">${incident.severity.toUpperCase()}</span>
      <span class="badge badge-${incident.state}" id="state-badge">${incident.state.replace('_', ' ')}</span>
      <span style="color:var(--text-dim)">${esc(incident.service)}</span>
      <span style="color:var(--text-dim)">${new Date(incident.created_at).toLocaleString()}</span>
    </div>
    ${incident.root_cause ? `<p style="margin-top:.6rem;font-size:12px;color:var(--text-dim)">Root cause: ${esc(incident.root_cause)}</p>` : ''}
  `;
}

function updateStateBadge(state) {
  const el = document.getElementById('state-badge');
  if (el) {
    el.className = `badge badge-${state}`;
    el.textContent = state.replace('_', ' ');
  }
}

function appendStep(step) {
  const feed = document.getElementById('step-feed');

  // Remove spinner if present
  const spinner = feed.querySelector('.live-spinner');
  if (spinner) spinner.remove();

  const card = document.createElement('div');
  card.className = `step-card ${step.step_type}`;
  card.innerHTML = buildStepHTML(step);
  feed.appendChild(card);
  card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

  // Add new spinner if still active
  appendSpinner();
}

function appendSpinner() {
  const feed = document.getElementById('step-feed');
  const existing = feed.querySelector('.live-spinner');
  if (existing) return;
  const div = document.createElement('div');
  div.className = 'live-spinner';
  div.style.cssText = 'display:flex;align-items:center;gap:.5rem;color:var(--text-dim);font-size:12px;padding:.4rem .85rem';
  div.innerHTML = '<div class="spinner"></div> Agent thinking…';
  feed.appendChild(div);
  div.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function removeSpinner() {
  document.querySelector('.live-spinner')?.remove();
}

function buildStepHTML(step) {
  const ts = new Date(step.created_at).toLocaleTimeString();
  let body = '';

  if (step.step_type === 'think') {
    body = `<div class="step-body">${esc(step.thinking || '')}</div>`;
  } else if (step.step_type === 'tool_call') {
    const input = JSON.stringify(step.tool_input, null, 2);
    const output = JSON.stringify(step.tool_output, null, 2);
    body = `
      <div class="step-body">Called <strong>${esc(step.tool_name)}</strong></div>
      <div class="tool-io">
        <details><summary>Input</summary><pre>${esc(input)}</pre></details>
        <details open><summary>Output</summary><pre>${esc(output)}</pre></details>
      </div>`;
  } else {
    body = `<div class="step-body">${esc(step.thinking || '')}</div>`;
  }

  return `
    <div class="step-header">
      <span class="step-type">${step.step_type.replace('_', ' ')}</span>
      <span>#${step.step_number}</span>
      <span>${ts}</span>
    </div>
    ${body}`;
}

function renderAllSteps(steps) {
  const feed = document.getElementById('step-feed');
  feed.innerHTML = '';
  steps.forEach(s => {
    const card = document.createElement('div');
    card.className = `step-card ${s.step_type}`;
    card.innerHTML = buildStepHTML(s);
    feed.appendChild(card);
  });
}

function esc(str) {
  if (str == null) return '';
  return String(str).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
