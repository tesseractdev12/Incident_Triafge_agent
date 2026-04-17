const WS_BASE = `ws://${location.host}/ws`;

class IncidentSocket {
  constructor(incidentId, handlers) {
    this.id = incidentId;
    this.handlers = handlers;
    this._ws = null;
    this._reconnectDelay = 1000;
  }

  connect() {
    this._ws = new WebSocket(`${WS_BASE}/incidents/${this.id}`);

    this._ws.onmessage = (e) => {
      const event = JSON.parse(e.data);
      const handler = this.handlers[event.type];
      if (handler) handler(event.data);
    };

    this._ws.onclose = () => {
      // Reconnect with backoff unless explicitly closed
      if (!this._closed) {
        setTimeout(() => this.connect(), this._reconnectDelay);
        this._reconnectDelay = Math.min(this._reconnectDelay * 2, 10000);
      }
    };

    this._ws.onerror = () => this._ws.close();
  }

  close() {
    this._closed = true;
    this._ws?.close();
  }

  ping() {
    if (this._ws?.readyState === WebSocket.OPEN) {
      this._ws.send('ping');
    }
  }
}
