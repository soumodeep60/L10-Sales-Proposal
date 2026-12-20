const express = require('express');
const jwt = require('jsonwebtoken');
const { z } = require('zod');
const { jwtSecret, jwtExpiresIn } = require('../config');
const { findUser } = require('../users');
const { audit } = require('../audit');

const router = express.Router();
const LoginBody = z.object({ username: z.string().min(1), password: z.string().min(1) });

router.post('/login', (req, res) => {
  const parsed = LoginBody.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: 'username and password are required' });
  const user = findUser(parsed.data.username, parsed.data.password);
  if (!user) return res.status(401).json({ error: 'Wrong username or password' });
  const token = jwt.sign({ sub: user.id, role: user.role, name: user.name }, jwtSecret, { expiresIn: jwtExpiresIn });
  audit('login', user);
  return res.json({ token, user: { id: user.id, role: user.role, name: user.name } });
});

module.exports = router;
