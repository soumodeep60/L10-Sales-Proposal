// GET /api/approvals - the Manager queue: runs paused before the risky action. Managers only.
const express = require('express');
const { requireAuth } = require('../middleware/auth');
const { requireRole } = require('../middleware/rbac');
const pending = require('../services/pending');

const router = express.Router();

router.get('/', requireAuth, requireRole('manager'), (req, res) => res.json({ runs: pending.list() }));

module.exports = router;
