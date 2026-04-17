// ── State ──────────────────────────────────────────────────────────
let incidents = [];
let activeIncidentId = null;
let activeSocket = null;
let pollInterval = null;

// ── Boot ───────────────────────────────────────────────────────────
async function boot() {
  await refreshIncidentList();
  setInterval(refreshIncidentList, 10000);  // background poll

  document.getElementById('btn-new-incident').addEventListener('click', openNewIncidentModal);
  document.getElementById('btn-cancel').addEventListener('click', closeNewIncidentModal);
  document.getElementById('modal-overlay').addEventListener('click', e => {
    if (e.target === document.getElementById('modal-overlay')) closeNewIncidentModal();
  });
  document.getElementById('incident-form').addEventListener('submit', handleCreateIncident);
}

// ── Incident list ──────────────────────────────────────────────────
async function refreshIncidentList() {
  incidents = await api.listIncidents();
  renderIncidentList(incidents, activeIncidentId, selectIncident);
}

async function selectIncident(id) {
  activeIncidentId = id;
  renderIncidentList(incidents, activeIncidentId, selectIncident);

  // Disconnect previous socket
  activeSocket?.close();
  activeSocket = null;
  clearInterval(pollInterval);

  const incident = await api.getIncident(id);
  const steps = await api.getSteps(id);

  document.getElementById('empty-state').classList.add('hidden');
  document.getElementById('incident-detail').classList.remove('hidden');

  renderIncidentHeader(incident);
  renderAllSteps(steps);
  renderActionBar(incident);

  // If still active, connect websocket and show spinner
  const activeStates = ['investigating', 'executing'];
  if (activeStates.includes(incident.state)) {
    appendSpinner();
    connectSocket(id);
  }

  // If awaiting approval, load actions and show modal
  if (incident.state === 'awaiting_approval') {
    const actions = await api.getActions(id);
    if (actions.length && actions.some(a => a.approved === null)) {
      showApprovalModal(id, actions.filter(a => a.approved === null), incident.root_cause, async (decision) => {
        updateStateBadge(decision === 'approved' ? 'executing' : 'escalated');
        renderActionBar(await api.getIncident(id));
        if (decision === 'approved') {
          appendSpinner();
          connectSocket(id);
        }
      });
    }
  }
}

function connectSocket(incidentId) {
  activeSocket = new IncidentSocket(incidentId, {
    step: (data) => appendStep(data),
    state_change: async (data) => {
      updateStateBadge(data.state);
      await refreshIncidentList();
      if (data.state === 'awaiting_approval') {
        removeSpinner();
        const actions = await api.getActions(incidentId);
        const incident = await api.getIncident(incidentId);
        const pending = actions.filter(a => a.approved === null);
        if (pending.length) {
          showApprovalModal(incidentId, pending, incident.root_cause, async (decision) => {
            updateStateBadge(decision === 'approved' ? 'executing' : 'escalated');
            renderActionBar(await api.getIncident(incidentId));
            if (decision === 'approved') {
              appendSpinner();
            }
          });
        }
      }
    },
    done: async (data) => {
      removeSpinner();
      updateStateBadge(data.state);
      await refreshIncidentList();
      renderActionBar(await api.getIncident(incidentId));
      activeSocket?.close();
    },
  });
  activeSocket.connect();

  // Keep-alive ping
  const ping = setInterval(() => activeSocket?.ping(), 25000);
  const origClose = activeSocket.close.bind(activeSocket);
  activeSocket.close = () => { clearInterval(ping); origClose(); };
}

function renderActionBar(incident) {
  const bar = document.getElementById('action-bar');
  bar.innerHTML = '';
  if (incident.state === 'investigating') {
    const b = document.createElement('button');
    b.className = 'btn';
    b.textContent = 'Pause Agent';
    b.onclick = async () => { await api.pauseAgent(incident.id); updateStateBadge('paused'); };
    bar.appendChild(b);
  }
}

// ── New Incident Form ──────────────────────────────────────────────
function openNewIncidentModal() {
  document.getElementById('modal-overlay').classList.remove('hidden');
  document.getElementById('incident-form').reset();
}

function closeNewIncidentModal() {
  document.getElementById('modal-overlay').classList.add('hidden');
}

async function handleCreateIncident(e) {
  e.preventDefault();
  const form = e.target;
  const data = {
    title: form.title.value.trim(),
    service: form.service.value.trim(),
    severity: form.severity.value,
    description: form.description.value.trim(),
  };
  closeNewIncidentModal();
  const incident = await api.createIncident(data);
  await refreshIncidentList();
  selectIncident(incident.id);
}

boot();
