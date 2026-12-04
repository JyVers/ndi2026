import { createSignalingServer } from './signaling.js';

createSignalingServer({
  port: Number(process.env.PORT || 8081),
  staticOrigin: process.env.STATIC_ORIGIN || 'http://127.0.0.1:8000',
});
