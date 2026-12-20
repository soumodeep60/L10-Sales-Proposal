// Day 3 React test: the Manager queue shows what the agent wants to do.
import React from 'react';
import { render, screen } from '@testing-library/react';
import ManagerQueue from '../../pages/ManagerQueue.jsx';

vi.mock('../../api.js', async (orig) => {
  const real = await orig();
  return {
    ...real,
    api: { ...real.api, approvals: vi.fn().mockResolvedValue({ runs: [{
      run_id: 'run_d3', action: 'create_exception_ticket', requested_by: 'u-analyst', requested_at: '2026-12-17T10:00:00Z',
      args: { invoice_id: 'INV-2210', reason: 'rate above contract C-102' } }] }) },
  };
});

describe('Day 3 React', () => {
  it('shows the proposed action with approve and reject', async () => {
    render(<ManagerQueue />);
    expect(await screen.findByText('create_exception_ticket')).toBeInTheDocument();
    expect(screen.getByText('INV-2210')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Approve' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Reject' })).toBeInTheDocument();
  });
});
