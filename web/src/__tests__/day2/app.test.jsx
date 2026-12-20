// Day 2 React smoke tests.
import React from 'react';
import { render, screen } from '@testing-library/react';
import App from '../../App.jsx';
import Ask from '../../pages/Ask.jsx';

describe('Day 2 React', () => {
  beforeEach(() => sessionStorage.clear());

  it('shows the login form when logged out', () => {
    render(<App />);
    expect(screen.getByRole('button', { name: 'Log in' })).toBeInTheDocument();
  });

  it('shows the project labels on the Ask page', () => {
    render(<Ask project={{ labels: ['invoice_check', 'contract_question', 'other'] }} />);
    expect(screen.getByText(/invoice_check, contract_question, other/)).toBeInTheDocument();
  });
});

vi.mock('../../api.js', async (orig) => {
  const real = await orig();
  return {
    ...real,
    api: { ...real.api, ask: vi.fn().mockResolvedValue({
      run_id: 'run_x', answer: 'Mock answer', model: 'mock-phi', tokens: 90, latency_ms: 210, cost_usd: 0.00002,
      simulated: true, route: { model_used: 'slm', label: 'invoice_check', reason: 'SLM confidence 0.90 >= threshold 0.75' } }) },
    streamRun: vi.fn(),
  };
});

import { fireEvent } from '@testing-library/react';

describe('Day 2 React model display', () => {
  it('shows which model answered, tokens and latency', async () => {
    render(<Ask project={{ labels: ['invoice_check'] }} />);
    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'Check invoice INV-1' } });
    fireEvent.click(screen.getByRole('button', { name: 'Ask' }));
    expect(await screen.findByText(/Answered by SLM/)).toBeInTheDocument();
    expect(screen.getByText('90 tokens')).toBeInTheDocument();
    expect(screen.getByText('210 ms')).toBeInTheDocument();
  });
});
