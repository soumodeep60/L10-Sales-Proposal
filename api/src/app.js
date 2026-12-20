// Express app (exported for tests). Start it with: npm run dev
const express = require('express');
const cors = require('cors');

const app = express();
app.use(cors());
app.use(express.json({ limit: '1mb' }));

app.use('/api/auth', require('./routes/auth'));
app.use('/api/ask', require('./routes/ask'));
app.use('/api/runs', require('./routes/runs'));
app.use('/api/approvals', require('./routes/approvals'));   // Day 3: Manager queue
app.use('/api', require('./routes/meta'));

app.use((req, res) => res.status(404).json({ error: 'Not found' }));

module.exports = app;
