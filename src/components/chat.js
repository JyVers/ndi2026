import { connectPeer } from '../services/peer-chat.js';

export function initChat() {
  const get = id => document.getElementById(`chat-${id}`);
  const connect = get('connect'), leave = get('leave'), link = get('link');
  const text = get('text'), submit = get('submit'), messages = get('messages');
  const setStatus = message => { get('status').textContent = message; };
  let session;

  function append(sender, message) {
    const item = document.createElement('li');
    item.textContent = `${sender} : ${message}`;
    messages.append(item);
    if (messages.children.length > 100) messages.firstElementChild.remove();
    messages.scrollTop = messages.scrollHeight;
  }

  // The fragment is not sent to the static HTTP server.
  const invitedRoom = new URLSearchParams(location.hash.slice(1)).get('room');
  if (/^[a-f0-9]{32}$/.test(invitedRoom)) {
    document.getElementById('chat').open = true;
    connect.textContent = 'REJOINDRE LE SALON';
  }

  get('room').addEventListener('submit', event => {
    event.preventDefault();
    if (session) return;
    if (!window.RTCPeerConnection || !crypto.randomUUID) {
      setStatus('Navigateur compatible et HTTPS (ou localhost) nécessaires.');
      return;
    }
    const hashRoom = new URLSearchParams(location.hash.slice(1)).get('room');
    const room = /^[a-f0-9]{32}$/.test(hashRoom) ? hashRoom : crypto.randomUUID().replaceAll('-', '');
    const invitation = new URL(location.href);
    invitation.hash = `room=${room}`;
    history.replaceState(null, '', invitation);
    link.value = invitation.href;
    messages.replaceChildren();
    connect.disabled = true;
    leave.hidden = false;
    setStatus('Connexion au salon…');
    const endpoint = new URL(location.href);
    endpoint.protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    endpoint.port = '8081';
    endpoint.pathname = '/';
    endpoint.search = endpoint.hash = '';
    try {
      session = connectPeer({
        url: document.querySelector('meta[name="signaling-url"]').content || endpoint.href,
        room,
        onStatus: setStatus,
        onMessage: message => append('Correspondant', message),
        onOpen() { text.disabled = submit.disabled = false; text.focus(); },
        onClose(message) {
          session = null;
          text.disabled = submit.disabled = true;
          connect.disabled = false;
          connect.textContent = 'REJOINDRE À NOUVEAU';
          leave.hidden = true;
          setStatus(message);
        },
      });
    } catch {
      connect.disabled = false;
      leave.hidden = true;
      setStatus('Impossible de démarrer le chat. Vérifiez la configuration.');
    }
  });

  leave.addEventListener('click', () => session?.close());
  link.addEventListener('click', () => link.select());
  get('send').addEventListener('submit', event => {
    event.preventDefault();
    const message = text.value.trim();
    if (!message) return;
    if (session?.send(message)) {
      append('Vous', message);
      text.value = '';
    } else setStatus('Message non envoyé : connexion indisponible ou occupée.');
  });
  window.addEventListener('pagehide', () => session?.close());
}
