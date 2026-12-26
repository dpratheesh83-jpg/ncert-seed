import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AccountPanel } from '../AccountPanel';
import { authenticate } from '../../api/client';

vi.mock('../../api/client', () => ({ authenticate: vi.fn() }));

describe('account panel', () => {
  beforeEach(() => vi.mocked(authenticate).mockReset());
  it('registers and returns the bearer token and user to the app', async () => {
    vi.mocked(authenticate).mockResolvedValue({ access_token: 'token-123', user: { id: 'u1', email: 'student@example.com', is_admin: false } });
    const onAuthenticated = vi.fn();
    render(<AccountPanel language="en" onAuthenticated={onAuthenticated} onClose={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Register' }));
    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'student@example.com' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'a-long-secure-password' } });
    fireEvent.click(screen.getByRole('button', { name: 'Create account' }));
    await waitFor(() => expect(onAuthenticated).toHaveBeenCalledWith('token-123', { id: 'u1', email: 'student@example.com', is_admin: false }));
    expect(authenticate).toHaveBeenCalledWith('register', 'student@example.com', 'a-long-secure-password');
  });
});
