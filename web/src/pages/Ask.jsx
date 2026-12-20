import React, { useRef, useState } from 'react';
import { api, streamRun } from '../api.js';

export default function Ask({ project }) {
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      text: 'Hello! I can draft proposals, find comparable past wins, validate pricing, or prepare a proposal for Sales Director approval.',
    },
  ]);
  const [steps, setSteps] = useState([]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const composerRef = useRef(null);
  const examples = [
    { title: 'Draft a proposal', prompt: 'Draft a cloud migration proposal for Acme Bank', icon: 'D' },
    { title: 'Build a quote', prompt: 'Give me a quote for 3 developers for 6 months', icon: 'Q' },
    { title: 'Check pricing', prompt: 'Offer Acme 18 percent discount for a 24-month contract', icon: '%' },
    { title: 'Find past wins', prompt: 'Which past pitch is closest to a banking cloud migration RFP?', icon: 'W' },
  ];

  const submit = async (event) => {
    event?.preventDefault();
    const prompt = question.trim();
    if (prompt.length < 3 || busy) return;

    setError('');
    setSteps([]);
    setBusy(true);
    setMessages((previous) => [...previous, { id: `user-${Date.now()}`, role: 'user', text: prompt }]);
    setQuestion('');

    try {
      const result = await api.ask(prompt);
      setMessages((previous) => [...previous, {
        id: result.run_id,
        role: 'assistant',
        text: result.answer,
        result,
      }]);
      streamRun(
        result.run_id,
        (step) => setSteps((previous) => [...previous, step]),
        () => setBusy(false),
      );
    } catch (err) {
      setError(err.message);
      setMessages((previous) => [...previous, {
        id: `error-${Date.now()}`,
        role: 'assistant',
        text: 'I could not complete the request.',
        error: err.message,
      }]);
      setBusy(false);
    }
  };

  const useExample = (prompt) => {
    setQuestion(prompt);
    composerRef.current?.focus();
  };

  return (
    <section className="chat-shell">
      <div className="chat-main">
        <div className="chat-heading">
          <div>
            <p className="eyebrow">Proposal assistant</p>
            <h1>{project?.name || 'Sales Proposal Builder'}</h1>
          </div>
          <span className="mock-status"><span /> Mock workspace</span>
        </div>

        {messages.length === 1 && (
          <div className="prompt-grid" aria-label="Example prompts">
            {examples.map((example) => (
              <button type="button" className="prompt-card" key={example.title} onClick={() => useExample(example.prompt)}>
                <span className="prompt-icon">{example.icon}</span>
                <span>
                  <strong>{example.title}</strong>
                  <small>{example.prompt}</small>
                </span>
              </button>
            ))}
          </div>
        )}

        <div className="chat-thread" aria-live="polite">
          {messages.map((message) => (
            <div className={`message-row ${message.role}`} key={message.id}>
              {message.role === 'assistant' && <div className="avatar">AI</div>}
              <div className="message-content">
                {message.role === 'assistant' && <span className="message-author">ProposalIQ</span>}
                <div className={`message-bubble ${message.error ? 'error-bubble' : ''}`}>
                  <p>{message.text}</p>

                  {message.result?.status === 'awaiting_approval' && (
                    <div className="approval-notice">
                      <span className="approval-icon">!</span>
                      <div>
                        <strong>Sales Director approval required</strong>
                        <p>The agent wants to run <b>{message.result.pending?.action}</b>. Nothing has been sent.</p>
                      </div>
                    </div>
                  )}

                  {message.result && (
                    <div className="message-meta">
                      <span className={`model-pill ${message.result.route?.model_used}`}>
                        Answered by {message.result.route?.model_used?.toUpperCase() || 'AGENT'} · {message.result.model}
                      </span>
                      <span>{message.result.tokens ?? 0} tokens</span>
                      <span>{message.result.latency_ms ?? 0} ms</span>
                      <span>{message.result.simulated ? 'Simulated cost' : `$${message.result.cost_usd}`}</span>
                      {message.result.route?.label && <span>Label: {message.result.route.label}</span>}
                    </div>
                  )}

                  {message.error && <span className="message-error">{message.error}</span>}
                </div>
              </div>
            </div>
          ))}

          {busy && (
            <div className="message-row assistant">
              <div className="avatar">AI</div>
              <div className="typing" aria-label="ProposalIQ is working">
                <span /><span /><span />
              </div>
            </div>
          )}
        </div>

        {error && <p className="error chat-error" role="alert">{error}</p>}

        <form className="composer" onSubmit={submit}>
          <textarea
            ref={composerRef}
            rows={2}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) submit(event);
            }}
            placeholder="Ask about proposals, pricing, past wins, or approval..."
            aria-label="Ask the agent"
          />
          <button type="submit" className="send-button" disabled={busy || question.trim().length < 3} aria-label="Ask">
            <span>↑</span>
          </button>
        </form>
        <p className="composer-hint">ProposalIQ can make mistakes. Review commercial terms before approval.</p>

        {project?.labels && (
          <p className="sr-only">{project.labels.join(', ')}</p>
        )}
      </div>

      {steps.length > 0 && (
        <aside className="activity-panel">
          <div className="activity-heading">
            <div>
              <p className="eyebrow">Run activity</p>
              <h2>Agent steps</h2>
            </div>
            <span className="live-dot">Live</span>
          </div>
          <div className="activity-list">
            {steps.map((step, index) => (
              <div className="activity-item" key={`${step.name}-${index}`}>
                <span className="activity-number">{index + 1}</span>
                <div>
                  <strong>{step.name}</strong>
                  <p>{step.tool_calls?.length ? step.tool_calls.map((call) => call.name).join(', ') : 'Agent processing'}</p>
                  <small>{step.tokens || 0} tokens · {step.latency_ms || 0} ms</small>
                </div>
              </div>
            ))}
          </div>
        </aside>
      )}
    </section>
  );
}
