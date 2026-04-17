function renderIncidentList(incidents, activeId, onSelect) {
  const ul = document.getElementById('incident-list');
  ul.innerHTML = '';
  incidents.forEach(inc => {
    const li = document.createElement('li');
    li.className = 'incident-item' + (inc.id === activeId ? ' active' : '');
    li.innerHTML = `
      <div class="title">${esc(inc.title)}</div>
      <div class="meta">
        <span class="badge badge-${inc.severity}">${inc.severity.toUpperCase()}</span>
        <span class="badge badge-${inc.state}">${inc.state.replace('_', ' ')}</span>
        <span>${inc.service}</span>
      </div>`;
    li.addEventListener('click', () => onSelect(inc.id));
    ul.appendChild(li);
  });
}

function esc(str) {
  return str.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
