// Demo users for the lab. Same two roles in every capstone (see projects/<id>/project.yaml).
// CHANGE: on Day 3 these move to MongoDB. Never use these passwords outside the lab.
const users = [
  { id: 'u-analyst', username: 'analyst', password: 'analyst123', role: 'analyst', name: 'Aditya' },
  { id: 'u-manager', username: 'manager', password: 'manager123', role: 'manager', name: 'Manoj Manager' },
];

function findUser(username, password) {
  return users.find((u) => u.username === username && u.password === password) || null;
}

module.exports = { users, findUser };
