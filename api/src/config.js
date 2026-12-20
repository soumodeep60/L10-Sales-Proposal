// All settings come from the repo-root .env (copy .env.example to .env).
const path = require('path');
require('dotenv').config({ path: path.resolve(__dirname, '../../.env') });

module.exports = {
  port: Number(process.env.API_PORT || 4000),
  agentUrl: process.env.AGENT_URL || 'http://localhost:8001',   // the Python agent service
  jwtSecret: process.env.JWT_SECRET || 'change-me-in-env',       // CHANGE in .env
  jwtExpiresIn: '8h',
  progressFile: path.resolve(__dirname, '../../progress/status.json'),
};
