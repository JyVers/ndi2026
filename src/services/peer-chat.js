// Only connection metadata goes through signaling; chat text uses the data channel.
export function connectPeer({ url, room, onStatus, onMessage, onOpen, onClose }) {
  const peer = new RTCPeerConnection({
    iceServers: [{ urls: 'stun:stun.l.google.com:19302' }],
  });
  const endpoint = new URL(url);
  endpoint.searchParams.set('room', room);
  const socket = new WebSocket(endpoint);
  let channel, closed = false, pending = [], queue = Promise.resolve();
  let timer = setTimeout(() => close('Serveur de connexion indisponible. Réessayez.'), 10000);
  const signal = message => {
    if (socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message));
  };

  function close(reason = 'Déconnecté. Vous pouvez rejoindre à nouveau le salon.') {
    if (closed) return;
    closed = true;
    clearTimeout(timer);
    channel?.close();
    peer.close();
    socket.close();
    onClose(reason);
  }

  function bindChannel(dataChannel) {
    channel = dataChannel;
    channel.onopen = () => {
      clearTimeout(timer);
      onStatus('Connecté · messages directs et chiffrés.');
      onOpen();
    };
    channel.onmessage = ({ data }) => {
      if (typeof data === 'string' && data.length <= 2000) onMessage(data);
    };
    channel.onclose = () => close('Votre correspondant est déconnecté.');
    channel.onerror = () => close('Erreur de connexion. Réessayez.');
  }

  peer.ondatachannel = event => bindChannel(event.channel);
  peer.onicecandidate = ({ candidate }) => {
    if (candidate) signal({ type: 'candidate', candidate });
  };
  peer.onconnectionstatechange = () => {
    if (peer.connectionState === 'failed') close('Connexion directe impossible sur ce réseau (sans TURN).');
  };

  socket.onopen = () => {
    clearTimeout(timer);
    onStatus('En attente de votre correspondant… Partagez le lien.');
  };
  socket.onerror = () => close('Serveur de connexion inaccessible. Réessayez.');
  socket.onclose = event => close(event.code === 4001 ? 'Ce salon est complet (2 personnes).' : 'Connexion au salon fermée. Réessayez.');
  socket.onmessage = ({ data }) => {
    // Serialize negotiation and buffer candidates that arrive before the description.
    queue = queue.then(async () => {
      if (closed) return;
      const message = JSON.parse(data);
      if (message.type === 'ready') {
        onStatus('Établissement de la connexion directe…');
        timer = setTimeout(() => close('Connexion directe impossible sur ce réseau (sans TURN).'), 25000);
        if (message.initiator) {
          bindChannel(peer.createDataChannel('chat'));
          await peer.setLocalDescription(await peer.createOffer());
          signal({ type: 'description', description: peer.localDescription });
        }
      } else if (message.type === 'description') {
        await peer.setRemoteDescription(message.description);
        for (const candidate of pending) await peer.addIceCandidate(candidate);
        pending = [];
        if (message.description.type === 'offer') {
          await peer.setLocalDescription(await peer.createAnswer());
          signal({ type: 'description', description: peer.localDescription });
        }
      } else if (message.type === 'candidate') {
        if (peer.remoteDescription) await peer.addIceCandidate(message.candidate);
        else pending.push(message.candidate);
      } else if (message.type === 'left') {
        close('Votre correspondant a quitté le salon.');
      }
    }).catch(() => close('Connexion impossible. Réessayez ou changez de réseau.'));
  };

  return {
    close,
    send(text) {
      if (closed || channel?.readyState !== 'open' || text.length > 2000 || channel.bufferedAmount > 65536) return false;
      try { channel.send(text); return true; }
      catch { return false; }
    },
  };
}
