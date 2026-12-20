// Day 2 MERN bridge: call the same self-hosted model (vLLM or Ollama) from Node.
// Only baseURL and model change; it is the same OpenAI SDK you would use for GPT-4o.
// Run: npm run bridge:vllm   (needs SLM_BASE_URL and SLM_MODEL in .env, and the model server running)
const path = require('path');
require('dotenv').config({ path: path.resolve(__dirname, '../../.env') });
const OpenAI = require('openai');

const client = new OpenAI({
  baseURL: process.env.SLM_BASE_URL || 'http://localhost:8000/v1',   // CHANGE: Ollama is http://localhost:11434/v1
  apiKey: process.env.SLM_API_KEY || 'not-needed',
});

async function main() {
  const started = Date.now();
  const res = await client.chat.completions.create({
    model: process.env.SLM_MODEL || 'microsoft/Phi-3-mini-4k-instruct',
    messages: [{ role: 'user', content: 'In one line, what is an SLM?' }],
    temperature: 0,
    max_tokens: 60,
  });
  console.log(res.choices[0].message.content);
  console.log(`tokens: ${res.usage?.total_tokens ?? 'n/a'}  latency: ${Date.now() - started} ms`);
}

main().catch((err) => {
  console.error(`Could not reach the model server at ${client.baseURL}: ${err.message}`);
  process.exit(1);
});
