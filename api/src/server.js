const app = require('./app');
const { port, agentUrl } = require('./config');

app.listen(port, () => {
  console.log(`API on http://localhost:${port}  ->  agent service at ${agentUrl}`);
});
