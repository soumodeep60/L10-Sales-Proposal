// Role-based access control. Example: router.post('/approve', requireRole('manager'), handler)
function requireRole(...roles) {
  return (req, res, next) => {
    if (!req.user) return res.status(401).json({ error: 'Login required' });
    if (!roles.includes(req.user.role)) {
      return res.status(403).json({ error: `Role '${req.user.role}' cannot do this. Needs: ${roles.join(', ')}` });
    }
    return next();
  };
}

module.exports = { requireRole };
