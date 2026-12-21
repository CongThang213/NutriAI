import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import UsersPage from './UsersPage';
import * as adminApi from '../../api/adminApi';

vi.mock('../../api/adminApi');
vi.mock('../../contexts/useAuth', () => ({ useAuth: () => ({ user: { id: 'me-id' } }) }));

const users = [
  { user_id: 'me-id', email: 'admin@x.com', full_name: 'Admin', is_active: true, is_admin: true, created_at: '2026-01-01T00:00:00Z', last_login: null },
  { user_id: 'u2', email: 'bob@x.com', full_name: 'Bob', is_active: true, is_admin: false, created_at: '2026-01-02T00:00:00Z', last_login: null },
];

describe('admin UsersPage', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    adminApi.listAdminUsersApi.mockResolvedValue({ total: 2, users });
  });

  it('lists users from the API', async () => {
    render(<UsersPage />);
    expect(await screen.findByText('bob@x.com')).toBeInTheDocument();
    expect(screen.getByText('2 người dùng trong hệ thống')).toBeInTheDocument();
  });

  it('shows an error message when loading fails', async () => {
    adminApi.listAdminUsersApi.mockRejectedValue({ response: { data: { detail: 'Forbidden' } } });
    render(<UsersPage />);
    expect(await screen.findByText('Forbidden')).toBeInTheDocument();
  });

  it('prevents the admin from locking or deleting their own account', async () => {
    render(<UsersPage />);
    await screen.findByText('bob@x.com');
    const rows = screen.getAllByRole('row');
    const myRow = rows.find((r) => r.textContent.includes('admin@x.com'));
    expect(myRow.querySelectorAll('button:disabled')).toHaveLength(3);
  });

  it('locks another user via the status API and reloads', async () => {
    adminApi.updateAdminUserStatusApi.mockResolvedValue({});
    render(<UsersPage />);
    await screen.findByText('bob@x.com');
    const bobRow = screen.getAllByRole('row').find((r) => r.textContent.includes('bob@x.com'));
    await userEvent.click(bobRow.querySelector('button:nth-of-type(2)'));
    await waitFor(() =>
      expect(adminApi.updateAdminUserStatusApi).toHaveBeenCalledWith('u2', { is_active: false })
    );
    expect(adminApi.listAdminUsersApi.mock.calls.length).toBeGreaterThanOrEqual(2);
  });

  it('asks for confirmation before deleting a user', async () => {
    adminApi.deleteAdminUserApi.mockResolvedValue();
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(false);
    render(<UsersPage />);
    await screen.findByText('bob@x.com');
    const bobRow = screen.getAllByRole('row').find((r) => r.textContent.includes('bob@x.com'));
    await userEvent.click(bobRow.querySelector('button:nth-of-type(4)'));
    expect(confirm).toHaveBeenCalled();
    expect(adminApi.deleteAdminUserApi).not.toHaveBeenCalled();

    confirm.mockReturnValue(true);
    await userEvent.click(bobRow.querySelector('button:nth-of-type(4)'));
    await waitFor(() => expect(adminApi.deleteAdminUserApi).toHaveBeenCalledWith('u2'));
  });

  it('grants admin rights to another user after confirmation', async () => {
    adminApi.updateAdminUserStatusApi.mockResolvedValue({});
    vi.spyOn(window, 'confirm').mockReturnValue(true);
    render(<UsersPage />);
    await screen.findByText('bob@x.com');
    const bobRow = screen.getAllByRole('row').find((r) => r.textContent.includes('bob@x.com'));
    await userEvent.click(bobRow.querySelector('button:nth-of-type(3)'));
    await waitFor(() =>
      expect(adminApi.updateAdminUserStatusApi).toHaveBeenCalledWith('u2', { is_admin: true })
    );
  });
});
