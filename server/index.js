import { createSignalingServer } from './signaling.js';

createSignalingServer({ port: Number(process.env.PORT || 8081) });
