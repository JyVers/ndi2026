FROM node:24-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY index.js signaling.js ./
USER node
EXPOSE 8081
CMD ["node", "index.js"]
