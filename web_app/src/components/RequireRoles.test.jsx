import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import RequireAuth from './RequireAuth';
import RequireAdmin from './RequireAdmin';
import { useAuth } from '../contexts/useAuth';

vi.mock('../contexts/useAuth', () => ({ useAuth: vi.fn() }));

const renderAt = (path, element) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/login" element={<div>login page</div>} />
        <Route path="/dashboard" element={<div>dashboard page</div>} />
        <Route path="/secret" element={element} />
      </Routes>
    </MemoryRouter>
  );

describe('RequireAuth', () => {
  it('redirects anonymous users to /login', () => {
    useAuth.mockReturnValue({ isAuthenticated: false });
    renderAt('/secret', <RequireAuth><div>secret</div></RequireAuth>);
    expect(screen.getByText('login page')).toBeInTheDocument();
    expect(screen.queryByText('secret')).not.toBeInTheDocument();
  });

  it('renders children for authenticated users', () => {
    useAuth.mockReturnValue({ isAuthenticated: true });
    renderAt('/secret', <RequireAuth><div>secret</div></RequireAuth>);
    expect(screen.getByText('secret')).toBeInTheDocument();
  });
});

describe('RequireAdmin', () => {
  const guarded = <RequireAdmin><div>admin area</div></RequireAdmin>;

  it('redirects anonymous users to /login', () => {
    useAuth.mockReturnValue({ isAuthenticated: false, user: null });
    renderAt('/secret', guarded);
    expect(screen.getByText('login page')).toBeInTheDocument();
  });

  it('sends regular users back to the dashboard', () => {
    useAuth.mockReturnValue({ isAuthenticated: true, user: { isAdmin: false } });
    renderAt('/secret', guarded);
    expect(screen.getByText('dashboard page')).toBeInTheDocument();
    expect(screen.queryByText('admin area')).not.toBeInTheDocument();
  });

  it('lets admins in', () => {
    useAuth.mockReturnValue({ isAuthenticated: true, user: { isAdmin: true } });
    renderAt('/secret', guarded);
    expect(screen.getByText('admin area')).toBeInTheDocument();
  });
});
