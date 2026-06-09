import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import Sidebar from '../Sidebar';
import { useAuth } from '../../context/AuthContext';

vi.mock('../../context/AuthContext', () => ({
  useAuth: vi.fn(),
}));

describe('Sidebar Roles', () => {
  it('shows all links for admin', () => {
    useAuth.mockReturnValue({
      user: { email: 'admin@test.com', rol: 'admin' },
      logout: vi.fn(),
    });

    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>
    );

    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Socios')).toBeInTheDocument();
    expect(screen.getByText('Pagos')).toBeInTheDocument();
    expect(screen.getByText('Rutinas')).toBeInTheDocument();
    expect(screen.getByText('Personal')).toBeInTheDocument();
    expect(screen.getByText('Sucursales')).toBeInTheDocument();
    expect(screen.getByText('QR Edificio')).toBeInTheDocument();
  });

  it('hides protected links for entrenador', () => {
    useAuth.mockReturnValue({
      user: { email: 'entrenador@test.com', rol: 'entrenador' },
      logout: vi.fn(),
    });

    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>
    );

    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Socios')).toBeInTheDocument();
    expect(screen.getByText('Rutinas')).toBeInTheDocument();
    
    expect(screen.queryByText('Pagos')).not.toBeInTheDocument();
    expect(screen.queryByText('Personal')).not.toBeInTheDocument();
    expect(screen.queryByText('Sucursales')).not.toBeInTheDocument();
    expect(screen.queryByText('QR Edificio')).not.toBeInTheDocument();
  });
});
