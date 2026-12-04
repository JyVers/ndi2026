import assert from 'node:assert/strict';
import { once } from 'node:events';
import test from 'node:test';
import { createSignalingServer } from '../server/signaling.js';

const ROOM = 'a'.repeat(32);

async function setup(t) {
  const server = createSignalingServer({ port: 0 });
  await once(server, 'listening');
  t.after(() => {
    for (const socket of server.clients) socket.terminate();
    return new Promise(resolve => server.close(resolve));
  });
  return room => {
    const socket = new WebSocket(`ws://127.0.0.1:${server.address().port}/?room=${room}`);
    return socket;
  };
}

test('pairs two peers, rejects a third, and forwards only signaling', { timeout: 5000 }, async t => {
  const connect = await setup(t);
  const first = connect(ROOM);
  await once(first, 'open');
  const readyFirst = once(first, 'message');
  const second = connect(ROOM);
  const readySecond = once(second, 'message');
  assert.deepEqual(JSON.parse((await readyFirst)[0].data), { type: 'ready', initiator: true });
  assert.deepEqual(JSON.parse((await readySecond)[0].data), { type: 'ready', initiator: false });

  const third = connect(ROOM);
  assert.equal((await once(third, 'close'))[0].code, 4001);

  const received = once(second, 'message');
  const signal = { type: 'candidate', candidate: { candidate: 'test' } };
  first.send(JSON.stringify(signal));
  assert.deepEqual(JSON.parse((await received)[0].data), signal);

  const rejected = once(first, 'close');
  first.send(JSON.stringify({ type: 'chat', text: 'Not allowed over signaling' }));
  assert.equal((await rejected)[0].code, 1008);
});

test('leaving notifies the other peer and frees the room', { timeout: 5000 }, async t => {
  const connect = await setup(t);
  const first = connect(ROOM);
  await once(first, 'open');
  const second = connect(ROOM);
  await once(second, 'message');
  const left = once(second, 'message');
  const closed = once(second, 'close');
  first.close();
  assert.equal(JSON.parse((await left)[0].data).type, 'left');
  await closed;

  const replacement = connect(ROOM);
  await once(replacement, 'open');
  const ready = once(replacement, 'message');
  const partner = connect(ROOM);
  await once(partner, 'message');
  assert.equal(JSON.parse((await ready)[0].data).initiator, true);
});

test('rejects invalid rooms and oversized signals', { timeout: 5000 }, async t => {
  const connect = await setup(t);
  assert.equal((await once(connect('guessable'), 'close'))[0].code, 4000);
  const socket = connect(ROOM);
  await once(socket, 'open');
  const closed = once(socket, 'close');
  socket.send('x'.repeat(17000));
  assert.equal((await closed)[0].code, 1009);
});
