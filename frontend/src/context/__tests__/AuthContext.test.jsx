import { render, screen, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { AuthProvider, useAuth } from '../AuthContext';
import api from '../../api/axiosConfig';

// Mock the axios api config
vi.mock('../../api/axiosConfig', () => ({
  default: {
    post: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
  },
}));

const makeToken = (payload) => {
  const header = btoa(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const payloadStr = btoa(JSON.stringify(payload));
  const signature = 'dummy_sig';
  return `${header}.${payloadStr}.${signature}`;
};

// Helper component to consume context
function AuthConsumer() {
  const { user, isAuthenticated, login, logout } = useAuth();
  return (
    <div>
      <div data-testid="auth-status">{isAuthenticated ? 'Auth' : 'NoAuth'}</div>
      <div data-testid="user-email">{user ? user.email : 'NoUser'}</div>
      <button onClick={() => login('admin@gym.com', 'pwd')}>Login</button>
      <button onClick={logout}>Logout</button>
    </div>
  );
}

describe('AuthContext', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  it('provides initial unauthenticated state', () => {
    render(
      <AuthProvider>
        <AuthConsumer />
      </AuthProvider>
    );

    expect(screen.getByTestId('auth-status')).toHaveTextContent('NoAuth');
    expect(screen.getByTestId('user-email')).toHaveTextContent('NoUser');
  });

  it('restores user session on mount if token is in localStorage', () => {
    const token = makeToken({ sub: 'admin@gym.com', id: 1, rol: 'admin' });
    localStorage.setItem('token', token);

    render(
      <AuthProvider>
        <AuthConsumer />
      </AuthProvider>
    );

    expect(screen.getByTestId('auth-status')).toHaveTextContent('Auth');
    expect(screen.getByTestId('user-email')).toHaveTextContent('admin@gym.com');
  });

  it('successfully logs in and saves session', async () => {
    const token = makeToken({ sub: 'test@gym.com', id: 2, rol: 'entrenador' });
    api.post.mockResolvedValue({ data: { access_token: token } });

    render(
      <AuthProvider>
        <AuthConsumer />
      </AuthProvider>
    );

    const loginButton = screen.getByText('Login');
    await act(async () => {
      loginButton.click();
    });

    expect(api.post).toHaveBeenCalledWith('/auth/login', {
      email: 'admin@gym.com',
      password: 'pwd',
    });
    expect(localStorage.getItem('token')).toBe(token);
    expect(screen.getByTestId('auth-status')).toHaveTextContent('Auth');
    expect(screen.getByTestId('user-email')).toHaveTextContent('test@gym.com');
  });

  it('successfully logs out and clears session', () => {
    const token = makeToken({ sub: 'admin@gym.com', id: 1, rol: 'admin' });
    localStorage.setItem('token', token);

    render(
      <AuthProvider>
        <AuthConsumer />
      </AuthProvider>
    );

    expect(screen.getByTestId('auth-status')).toHaveTextContent('Auth');

    const logoutButton = screen.getByText('Logout');
    act(() => {
      logoutButton.click();
    });

    expect(localStorage.getItem('token')).toBeNull();
    expect(screen.getByTestId('auth-status')).toHaveTextContent('NoAuth');
  });
});
