import { render, screen, fireEvent, act, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import Sucursales from '../Sucursales';

// ── Mock de axios ─────────────────────────────────────────────────────────────

vi.mock('../../api/axiosConfig', () => ({
  default: {
    get:    vi.fn(),
    post:   vi.fn(),
    put:    vi.fn(),
    delete: vi.fn(),
  },
}));

import api from '../../api/axiosConfig';

// ── Mock de localStorage (usuario admin) ──────────────────────────────────────

const makeAdminToken = () => {
  const payload = btoa(JSON.stringify({ rol: 'admin', sub: 'admin@test.com' }));
  return `header.${payload}.signature`;
};

// ── Datos de prueba ───────────────────────────────────────────────────────────

const sucursalesMock = [
  { id: 1, nombre: 'Sede Centro',  direccion: 'Av. Corrientes 100', telefono: '0111111', activo: true },
  { id: 2, nombre: 'Sede Norte',   direccion: 'Av. Santa Fe 200',   telefono: '0112222', activo: true },
  { id: 3, nombre: 'Sede Inactiva', direccion: null,                 telefono: null,      activo: false },
];

// ── Helper ────────────────────────────────────────────────────────────────────

const renderPage = () =>
  render(
    <MemoryRouter>
      <Sucursales />
    </MemoryRouter>
  );

// ═══════════════════════════════════════════════════════════════════════════════
// Tests
// ═══════════════════════════════════════════════════════════════════════════════

describe('Sucursales – ABM de sucursales', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    // Simular usuario admin
    localStorage.setItem('token', makeAdminToken());
  });

  // ── 1. Renderizado inicial ────────────────────────────────────────────────

  it('muestra el encabezado de la página', async () => {
    api.get.mockResolvedValue({ data: [] });

    renderPage();

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /Sucursales/i })).toBeInTheDocument();
      expect(screen.getByText(/Gestión de sedes y sucursales/i)).toBeInTheDocument();
    });
  });

  it('renderiza la lista de sucursales al cargar', async () => {
    api.get.mockResolvedValue({ data: sucursalesMock });

    renderPage();

    await waitFor(() => {
      expect(screen.getByText('Sede Centro')).toBeInTheDocument();
      expect(screen.getByText('Sede Norte')).toBeInTheDocument();
      expect(screen.getByText('Sede Inactiva')).toBeInTheDocument();
    });
  });

  it('muestra mensaje cuando no hay sucursales', async () => {
    api.get.mockResolvedValue({ data: [] });

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/No se encontraron sucursales/i)).toBeInTheDocument();
    });
  });

  // ── 2. Botón "Nueva Sucursal" ─────────────────────────────────────────────

  it('muestra el botón "Nueva Sucursal" para usuarios admin', async () => {
    api.get.mockResolvedValue({ data: [] });

    renderPage();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Nueva Sucursal/i })).toBeInTheDocument();
    });
  });

  // ── 3. Modal de creación ──────────────────────────────────────────────────

  it('abre el modal al hacer clic en "Nueva Sucursal"', async () => {
    api.get.mockResolvedValue({ data: [] });

    renderPage();

    await waitFor(() => screen.getByRole('button', { name: /Nueva Sucursal/i }));

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Nueva Sucursal/i }));
    });

    expect(screen.getByRole('heading', { name: /Nueva Sucursal/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/Nombre/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Dirección/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Teléfono/i)).toBeInTheDocument();
  });

  it('cierra el modal al hacer clic en Cancelar', async () => {
    api.get.mockResolvedValue({ data: [] });

    renderPage();

    await waitFor(() => screen.getByRole('button', { name: /Nueva Sucursal/i }));
    fireEvent.click(screen.getByRole('button', { name: /Nueva Sucursal/i }));

    await waitFor(() => screen.getByRole('heading', { name: /Nueva Sucursal/i }));
    fireEvent.click(screen.getByRole('button', { name: /Cancelar/i }));

    expect(screen.queryByRole('heading', { name: /Nueva Sucursal/i })).not.toBeInTheDocument();
  });

  // ── 4. Crear sucursal ─────────────────────────────────────────────────────

  it('envía POST al crear una nueva sucursal y refresca la lista', async () => {
    api.get.mockResolvedValue({ data: [] });
    api.post.mockResolvedValue({ data: { id: 10, nombre: 'Sede Nueva', activo: true } });

    renderPage();

    await waitFor(() => screen.getByRole('button', { name: /Nueva Sucursal/i }));
    fireEvent.click(screen.getByRole('button', { name: /Nueva Sucursal/i }));

    await waitFor(() => screen.getByLabelText(/Nombre/i));
    fireEvent.change(screen.getByLabelText(/Nombre/i), { target: { value: 'Sede Nueva' } });
    fireEvent.change(screen.getByLabelText(/Dirección/i), { target: { value: 'Calle Falsa 123' } });

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Crear sucursal/i }));
    });

    await waitFor(() => {
      expect(api.post).toHaveBeenCalledWith('/sucursales/', expect.objectContaining({
        nombre: 'Sede Nueva',
        direccion: 'Calle Falsa 123',
      }));
    });
  });

  // ── 5. Editar sucursal ────────────────────────────────────────────────────

  it('abre el modal de edición con los datos pre-cargados y envía PUT', async () => {
    api.get.mockResolvedValue({ data: sucursalesMock });
    api.put.mockResolvedValue({ data: { ...sucursalesMock[0], nombre: 'Sede Centro Editada' } });

    renderPage();

    await waitFor(() => screen.getByText('Sede Centro'));

    const editButtons = screen.getAllByRole('button', { name: /Editar/i });
    await act(async () => {
      fireEvent.click(editButtons[0]);
    });

    // Verificar que el modal tiene el nombre precargado
    await waitFor(() => {
      const input = screen.getByLabelText(/Nombre/i);
      expect(input.value).toBe('Sede Centro');
    });

    // Cambiar nombre
    fireEvent.change(screen.getByLabelText(/Nombre/i), { target: { value: 'Sede Centro Editada' } });

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Guardar cambios/i }));
    });

    await waitFor(() => {
      expect(api.put).toHaveBeenCalledWith(
        `/sucursales/${sucursalesMock[0].id}`,
        expect.objectContaining({ nombre: 'Sede Centro Editada' })
      );
    });
  });

  // ── 6. Dar de baja ────────────────────────────────────────────────────────

  it('envía DELETE al dar de baja una sucursal activa', async () => {
    api.get.mockResolvedValue({ data: sucursalesMock });
    api.delete.mockResolvedValue({ data: { ...sucursalesMock[0], activo: false } });

    // Mock del confirm
    vi.stubGlobal('confirm', () => true);

    renderPage();

    await waitFor(() => screen.getByText('Sede Centro'));

    const bajaButtons = screen.getAllByRole('button', { name: /Dar de baja/i });
    await act(async () => {
      fireEvent.click(bajaButtons[0]);
    });

    await waitFor(() => {
      expect(api.delete).toHaveBeenCalledWith(`/sucursales/${sucursalesMock[0].id}`);
    });

    vi.unstubAllGlobals();
  });

  it('no envía DELETE si el usuario cancela la confirmación', async () => {
    api.get.mockResolvedValue({ data: sucursalesMock });

    vi.stubGlobal('confirm', () => false);

    renderPage();

    await waitFor(() => screen.getByText('Sede Centro'));

    const bajaButtons = screen.getAllByRole('button', { name: /Dar de baja/i });
    await act(async () => {
      fireEvent.click(bajaButtons[0]);
    });

    expect(api.delete).not.toHaveBeenCalled();

    vi.unstubAllGlobals();
  });

  // ── 7. Manejo de errores ──────────────────────────────────────────────────

  it('muestra mensaje de error si la API falla al crear', async () => {
    api.get.mockResolvedValue({ data: [] });
    api.post.mockRejectedValue({
      response: { data: { detail: "Ya existe una sucursal con el nombre 'Sede Duplicada'" } },
    });

    renderPage();

    await waitFor(() => screen.getByRole('button', { name: /Nueva Sucursal/i }));
    fireEvent.click(screen.getByRole('button', { name: /Nueva Sucursal/i }));

    await waitFor(() => screen.getByLabelText(/Nombre/i));
    fireEvent.change(screen.getByLabelText(/Nombre/i), { target: { value: 'Sede Duplicada' } });

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Crear sucursal/i }));
    });

    await waitFor(() => {
      expect(screen.getByText(/Ya existe una sucursal/i)).toBeInTheDocument();
    });
  });

  // ── 8. Badges de estado ───────────────────────────────────────────────────

  it('muestra el badge "Activa" e "Inactiva" correctamente', async () => {
    api.get.mockResolvedValue({ data: sucursalesMock });

    renderPage();

    await waitFor(() => {
      const activaBadges = screen.getAllByText('Activa');
      const inactivaBadges = screen.getAllByText('Inactiva');
      expect(activaBadges.length).toBe(2);
      expect(inactivaBadges.length).toBe(1);
    });
  });
});
