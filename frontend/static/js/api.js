const API_BASE = '/api';

const api = {
  async listIncidents() {
    const r = await fetch(`${API_BASE}/incidents`);
    return r.json();
  },

  async getIncident(id) {
    const r = await fetch(`${API_BASE}/incidents/${id}`);
    return r.json();
  },

  async createIncident(data) {
    const r = await fetch(`${API_BASE}/incidents`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return r.json();
  },

  async getSteps(id) {
    const r = await fetch(`${API_BASE}/incidents/${id}/steps`);
    return r.json();
  },

  async getActions(id) {
    const r = await fetch(`${API_BASE}/incidents/${id}/actions`);
    return r.json();
  },

  async approve(id, actionIds, approved, rejectionReason = null) {
    const r = await fetch(`${API_BASE}/incidents/${id}/approve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action_ids: actionIds, approved, rejection_reason: rejectionReason }),
    });
    return r.json();
  },

  async pauseAgent(id) {
    const r = await fetch(`${API_BASE}/incidents/${id}/pause`, { method: 'POST' });
    return r.json();
  },

  async resumeAgent(id) {
    const r = await fetch(`${API_BASE}/incidents/${id}/resume`, { method: 'POST' });
    return r.json();
  },
};
