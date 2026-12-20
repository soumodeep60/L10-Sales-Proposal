FROM node:22-slim
WORKDIR /repo/api
COPY api/package*.json ./
RUN npm ci --omit=dev
COPY api/src ./src
COPY api/scripts ./scripts
EXPOSE 4000
CMD ["node", "src/server.js"]
