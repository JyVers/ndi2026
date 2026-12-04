# EPOCH project structure

A framework-free static frontend with an optional, separate P2P signaling service.
No frontend build step or runtime dependencies.

```text
index.html                  Page markup and reusable card template
styles/
  base.css                  Shared layout, typography, and controls
  wheel.css                 Wheel presentation
  booster.css               Pack artwork and opening animation
  cards.css                 Card layout, dragging, flips, and effects
  accessibility.css         Reduced-motion overrides (loaded last)
src/
  main.js                   Application entry point and screen transitions
  config.js                 Supported years and pack size
  components/
    wheel.js                Canvas drawing and animated year selection
    booster.js              Pack opening, card dealing, and reveal progress
    card.js                 One card's rendering, reveal, drag, and tilt
    chat.js                 Two-person chat interface
  services/
    card-catalog.js         Loading, validation, caching, and asset URLs
    peer-chat.js            WebRTC data channel and WebSocket signaling
server/
  index.js                  Signaling service entry point
  signaling.js              In-memory, two-person rooms (one ws dependency)
  Dockerfile                Separate Node.js image; frontend stays on BusyBox
assets/
  card-pack.png             Pack artwork
  cards_metadata.json       Card catalog
  cards/                    Card images
tests/
  signaling.test.js          Pairing, capacity, forwarding, and cleanup tests
```

## Run locally

### Docker (BusyBox)

```sh
docker compose up --build -d
```

Open `http://localhost:67`. The frontend image includes only BusyBox and static files.
The smaller, statically linked `busybox:1.37-musl` variant serves the site using
its built-in `httpd`. The Node.js service is the single public entry point: it
handles WebSocket signaling at `/api` and forwards other requests to BusyBox.
Port 8081 is internal only; Compose publishes the site on TCP port 67.
After changing website files, run the same command to rebuild.

Stop with:

```sh
docker compose down
```

### Without Docker

Serve the project root using an HTTP server, for example:

```sh
python3 -m http.server 8000
```

Open `http://localhost:8000`. Opening `index.html` directly as a `file://` URL
does not support the application's module imports and metadata requests.

For chat, also start signaling in another terminal:

```sh
npm ci --prefix server
npm start --prefix server
```

Visit `http://localhost:8081` for the combined development site and `/api` endpoint.
The gateway forwards page requests to the Python server on port 8000.

### P2P chat

1. Open **CHAT P2P** and choose **CRÉER / REJOINDRE**.
2. Share the generated link with one other person.
3. They open it and choose **REJOINDRE LE SALON**.

Use two browser windows to test locally. For users on different devices, share a
reachable hostname rather than `localhost`. Remote use requires HTTPS.

The client uses the same host and port as the page, at `/api`, automatically
choosing `ws://` or `wss://`. For production, terminate TLS at your hosting proxy
and forward HTTP requests and WebSocket upgrades to the signaling container.
The `signaling-url` meta tag can optionally override the default endpoint.

Chat text travels only over the encrypted WebRTC data channel. Signaling forwards
offers, answers, and ICE candidates, not chat messages. Rooms and up to 100 displayed
messages live in memory; no accounts, database, or persistent history are provided.
Invitation links act as access tokens: anyone with the link may join an available slot.

Google's public STUN service is used to discover direct routes. There is deliberately
**no TURN relay**, so some NAT/firewall combinations cannot connect. Failures are
shown after a timeout; use another network or retry. Direct peers may learn each
other's public IP addresses. Rooms support exactly two participants and close when
either leaves; use the same link and reconnect to start again.

## Tests

With a recent Node.js version (22 or later):

```sh
npm ci --prefix server
npm test
```

The signaling tests use the server's single dependency, `ws`.

## Responsibilities

- `main.js` connects the components and owns transitions between the wheel and
  booster screens. It retains the `epoch:yearSelected` document event, whose
  `detail.year` contains the selected year.
- The wheel returns the selected year. It does not fetch cards or change screens.
- The catalog service validates all forty years and caches successful loads.
  Failed loads can be retried. The existing metadata spelling `rarety` is retained.
- The booster owns its cards and reveal count. Each card owns its pointer and
  flip state. Components communicate through callbacks rather than global state.
- Card markup lives in the HTML `<template>`; JavaScript fills in metadata and
  attaches behavior. CSS owns presentation and animations.

Keep shadows on the card faces: a CSS filter on `.card-inner` flattens its
preserved 3D context and prevents the revealed face from displaying correctly.
