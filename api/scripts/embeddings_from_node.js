// Day 2 MERN bridge: embeddings and cosine similarity in Node.
// Mock mode (default) uses the same teaching vocabulary as agent-service/app/embeddings.py.
// MODE=live calls a real embedding model through the OpenAI SDK.
// Run: npm run bridge:embeddings
const path = require('path');
const crypto = require('crypto');
require('dotenv').config({ path: path.resolve(__dirname, '../../.env') });

const CONCEPTS = {
  time_off: ['leave', 'leaves', 'holiday', 'holidays', 'vacation', 'off', 'pto', 'sick', 'casual'],
  amount: ['balance', 'remaining', 'left', 'many', 'much', 'count', 'days'],
  it_problem: ['printer', 'error', 'crash', 'crashes', 'broken', 'down', 'login', 'password'],
  money: ['invoice', 'payment', 'cost', 'price', 'bill', 'billed', 'amount', 'fee'],
  policy: ['policy', 'rule', 'rules', 'allowed', 'eligible', 'entitled'],
  contract: ['contract', 'clause', 'agreement', 'renewal', 'penalty'],
};

function mockEmbed(text) {
  const names = Object.keys(CONCEPTS);
  const EXTRA_DIMS = 16;                    // unknown words are hashed into these, as in the Python version
  const vec = new Array(names.length + EXTRA_DIMS).fill(0);
  for (const raw of text.split(/\s+/)) {
    const w = raw.replace(/[?,.!:;"'()]/g, '').toLowerCase();
    if (!w) continue;
    let hit = false;
    names.forEach((n, i) => { if (CONCEPTS[n].includes(w)) { vec[i] += 1; hit = true; } });
    if (!hit && w.length > 2) {
      const h = parseInt(crypto.createHash('md5').update(w).digest('hex').slice(-1), 16);
      vec[names.length + h] += 0.3;
    }
  }
  const norm = Math.hypot(...vec) || 1;
  return vec.map((v) => v / norm);
}

function cosine(a, b) {
  const dot = a.reduce((s, x, i) => s + x * b[i], 0);
  return dot / ((Math.hypot(...a) || 1) * (Math.hypot(...b) || 1));
}

async function embed(texts) {
  if ((process.env.MODE || 'mock') === 'mock') return texts.map(mockEmbed);
  const OpenAI = require('openai');
  const client = new OpenAI({ baseURL: process.env.LLM_BASE_URL, apiKey: process.env.LLM_API_KEY });
  const res = await client.embeddings.create({ model: process.env.EMBED_MODEL || 'text-embedding-3-small', input: texts });
  return res.data.map((d) => d.embedding);
}

async function main() {
  const sentences = [                       // CHANGE: try your own project's phrases
    'How many leave days do I have left?',
    'What is my remaining holiday balance?',
    'The printer on floor 4 shows an error',
  ];
  const v = await embed(sentences);
  console.log(`${cosine(v[0], v[1]).toFixed(2)}  leave days left  vs  remaining holiday balance`);
  console.log(`${cosine(v[0], v[2]).toFixed(2)}  leave days left  vs  printer error`);
}

main().catch((err) => { console.error(err.message); process.exit(1); });
