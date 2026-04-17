let _pendingActions = [];
let _currentIncidentId = null;
let _onDecision = null;

function showApprovalModal(incidentId, actions, rootCause, onDecision) {
  _pendingActions = actions;
  _currentIncidentId = incidentId;
  _onDecision = onDecision;

  document.getElementById('root-cause-box').innerHTML =
    `<strong>Root Cause:</strong> ${esc(rootCause || 'See agent steps above')}`;

  const ul = document.getElementById('action-list');
  ul.innerHTML = '';
  actions.forEach(a => {
    const li = document.createElement('li');
    li.className = 'action-item';
    li.innerHTML = `
      <div class="action-type">${esc(a.action_type)}</div>
      <div class="action-target">Target: <strong>${esc(a.target)}</strong></div>
      ${a.parameters && Object.keys(a.parameters).length ? `<div class="action-target">Params: ${esc(JSON.stringify(a.parameters))}</div>` : ''}
      <div class="action-rationale">${esc(a.rationale)}</div>`;
    ul.appendChild(li);
  });

  document.getElementById('approval-overlay').classList.remove('hidden');
}

function hideApprovalModal() {
  document.getElementById('approval-overlay').classList.add('hidden');
}

document.getElementById('btn-approve').addEventListener('click', async () => {
  hideApprovalModal();
  const ids = _pendingActions.map(a => a.id);
  await api.approve(_currentIncidentId, ids, true);
  if (_onDecision) _onDecision('approved');
});

document.getElementById('btn-reject').addEventListener('click', async () => {
  const reason = prompt('Optional: reason for rejection') || '';
  hideApprovalModal();
  const ids = _pendingActions.map(a => a.id);
  await api.approve(_currentIncidentId, ids, false, reason);
  if (_onDecision) _onDecision('rejected');
});

function esc(str) {
  if (str == null) return '';
  return String(str).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
