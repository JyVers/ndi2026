import { WebSocketServer, WebSocket } from 'ws';

export function createSignalingServer({ port = 8081 } = {}) {
  const rooms = new Map();
  const server = new WebSocketServer({ port, maxPayload: 16384 });
  const send = (socket, message) => {
    if (socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message));
  };

  server.on('connection', (socket, request) => {
    socket.on('error', () => {});
    let room;
    try { room = new URL(request.url, 'http://localhost').searchParams.get('room'); }
    catch { return socket.close(4000, 'Invalid room'); }
    if (!/^[a-f0-9]{32}$/.test(room)) return socket.close(4000, 'Invalid room');
    const peers = rooms.get(room) || new Set();
    if (peers.size === 2) return socket.close(4001, 'Room full');
    rooms.set(room, peers);
    peers.add(socket);
    socket.alive = true;
    socket.on('pong', () => { socket.alive = true; });
    if (peers.size === 2) {
      [...peers].forEach((peer, index) => send(peer, { type: 'ready', initiator: index === 0 }));
    }

    let count = 0, windowStart = Date.now();
    socket.on('message', (data, binary) => {
      if (Date.now() - windowStart > 1000) { count = 0; windowStart = Date.now(); }
      if (binary || ++count > 100) return socket.close(1008, 'Rate limit');
      try {
        const message = JSON.parse(data);
        if (!['description', 'candidate'].includes(message.type)) throw new Error();
        for (const peer of peers) {
          if (peer === socket) continue;
          if (peer.bufferedAmount > 65536) peer.terminate();
          else send(peer, message);
        }
      } catch {
        socket.close(1008, 'Invalid signal');
      }
    });
    socket.on('close', () => {
      peers.delete(socket);
      for (const peer of peers) {
        send(peer, { type: 'left' });
        peer.close(1000, 'Peer left');
      }
      if (rooms.get(room) === peers) rooms.delete(room);
    });
  });

  const heartbeat = setInterval(() => {
    for (const socket of server.clients) {
      if (socket.alive === false) socket.terminate();
      else { socket.alive = false; socket.ping(); }
    }
  }, 30000);
  server.on('close', () => clearInterval(heartbeat));
  return server;
}
