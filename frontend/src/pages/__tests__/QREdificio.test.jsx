import { render, screen, fireEvent, act, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import QREdificio from '../QREdificio';

// ── Mock de axios ────────────────────────────────────────────────────────────

vi.mock('../../api/axiosConfig', () => ({
  default: {
    get:  vi.fn(),
    post: vi.fn(),
  },
}));

import api from '../../api/axiosConfig';

// ── Mock de URL.createObjectURL / revokeObjectURL ──────────────────────────

global.URL.createObjectURL = vi.fn(() => 'blob:mock-url');
global.URL.revokeObjectURL = vi.fn();

// ── Helper para renderizar con router ────────────────────────────────────────

const renderPage = () =>
  render(
    <MemoryRouter>
      <QREdificio />
    </MemoryRouter>
  );

// ── Datos de prueba ──────────────────────────────────────────────────────────

const qrVigenteMock = {
  id: 1,
  nombre_original: 'edificio_qr_junio.png',
  ruta_archivo: 'uploads/qr/edificio_qr.png',
  subido_por: 'admin@gimnasio.com',
  fecha_subida: '2026-06-01T10:00:00',
  updated_at: '2026-06-01T10:00:00',
};

const resultadoDespachoMock = {
  total_elegibles: 3,
  enviados: 2,
  bloqueados: 1,
  socios_enviados: [
    { id: 1, nombre: 'Juan', apellido: 'Pérez', email: 'juan@test.com', estado_cuota: 'al_dia' },
    { id: 2, nombre: 'María', apellido: 'García', email: 'maria@test.com', estado_cuota: 'por_vencer' },
  ],
  socios_bloqueados: [
    { id: 3, nombre: 'Pedro', apellido: 'Lopez', email: 'pedro@test.com', dni: '33333333', estado_cuota: 'vencido' },
  ],
  errores: [],
};

// ═══════════════════════════════════════════════════════════════════════════
// Tests
// ═══════════════════════════════════════════════════════════════════════════

describe('QREdificio – página de gestión de QR del edificio', () => {

  beforeEach(() => {
    vi.clearAllMocks();
  });

  // ── 1. Sin QR vigente ──────────────────────────────────────────────────

  it('muestra estado "Sin QR activo" cuando no hay QR vigente', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/qr/') return Promise.resolve({ data: null });
      return Promise.reject(new Error('not found'));
    });

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/Sin QR activo/i)).toBeInTheDocument();
    });
  });

  // ── 2. Con QR vigente ──────────────────────────────────────────────────

  it('muestra la info del QR vigente cuando existe', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/qr/')      return Promise.resolve({ data: qrVigenteMock });
      if (url === '/qr/preview') return Promise.resolve({ data: new Blob(['img'], { type: 'image/png' }) });
      return Promise.reject();
    });

    renderPage();

    await waitFor(() => {
      expect(screen.getByText('edificio_qr_junio.png')).toBeInTheDocument();
      expect(screen.getByText('admin@gimnasio.com')).toBeInTheDocument();
      expect(screen.getByText(/QR Activo/i)).toBeInTheDocument();
    });
  });

  // ── 3. Botón de subir deshabilitado sin confirmación ──────────────────

  it('el botón "Cargar QR y Enviar Correos" está deshabilitado sin archivo', async () => {
    api.get.mockResolvedValue({ data: null });

    renderPage();

    await waitFor(() => screen.getByText(/Sin QR activo/i));

    // El botón no debe aparecer si no hay archivo seleccionado
    expect(screen.queryByRole('button', { name: /Cargar QR y Enviar Correos/i })).not.toBeInTheDocument();
  });

  it('el botón "Cargar QR y Enviar Correos" está deshabilitado sin marcar confirmación', async () => {
    api.get.mockResolvedValue({ data: null });

    renderPage();

    await waitFor(() => screen.getByText(/Sin QR activo/i));

    // Simular selección de archivo usando el input con id conocido
    const file = new File(['(qr content)'], 'qr_test.png', { type: 'image/png' });

    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr'), {
        target: { files: [file] },
      });
    });

    await waitFor(() => {
      const btn = screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i });
      expect(btn).toBeDisabled();
    });
  });


  // ── 4. Resultado del despacho tras subida exitosa ─────────────────────

  it('muestra el resultado del despacho tras subida exitosa', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/qr/')      return Promise.resolve({ data: qrVigenteMock });
      if (url === '/qr/preview') return Promise.resolve({ data: new Blob() });
      return Promise.reject();
    });
    api.post.mockResolvedValue({ data: resultadoDespachoMock });

    renderPage();

    await waitFor(() => screen.getByText(/QR Activo/i));

    // Seleccionar archivo
    const file = new File(['qr-data'], 'nuevo_qr.png', { type: 'image/png' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr'), {
        target: { files: [file] },
      });
    });

    // Marcar confirmación
    await waitFor(() => screen.getByLabelText(/Entiendo que/i));
    fireEvent.click(screen.getByLabelText(/Entiendo que/i));

    // Click en subir
    const btnSubir = await waitFor(() => screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i }));
    await act(async () => {
      fireEvent.click(btnSubir);
    });

    // Verificar resultado
    await waitFor(() => {
      expect(screen.getByText('2')).toBeInTheDocument(); // enviados
      expect(screen.getByText('1')).toBeInTheDocument(); // bloqueados
      expect(screen.getByText(/Resultado del Despacho/i)).toBeInTheDocument();
    });
  });

  // ── 5. Socios bloqueados en el resultado ──────────────────────────────

  it('muestra correctamente el conteo de socios bloqueados', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/qr/')       return Promise.resolve({ data: qrVigenteMock });
      if (url === '/qr/preview') return Promise.resolve({ data: new Blob() });
      return Promise.reject();
    });
    api.post.mockResolvedValue({ data: resultadoDespachoMock });

    renderPage();
    await waitFor(() => screen.getByText(/QR Activo/i));

    const file = new File(['q'], 'qr.png', { type: 'image/png' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr'), { target: { files: [file] } });
    });
    await waitFor(() => screen.getByLabelText(/Entiendo que/i));
    fireEvent.click(screen.getByLabelText(/Entiendo que/i));

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i }));
    });

    await waitFor(() => {
      expect(screen.getByText(/1 socio bloqueado/i)).toBeInTheDocument();
    });
  });

  // ── 6. Manejo de error de API ─────────────────────────────────────────

  it('muestra mensaje de error si la API falla al subir', async () => {
    api.get.mockResolvedValue({ data: null });
    api.post.mockRejectedValue({
      response: { data: { detail: 'Formato no permitido. Use: .png, .jpg, .webp' } },
    });

    renderPage();
    await waitFor(() => screen.getByText(/Sin QR activo/i));

    const file = new File(['bad'], 'archivo.bmp', { type: 'image/bmp' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr'), { target: { files: [file] } });
    });
    await waitFor(() => screen.getByLabelText(/Entiendo que/i));
    fireEvent.click(screen.getByLabelText(/Entiendo que/i));

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i }));
    });

    await waitFor(() => {
      expect(screen.getByText(/Formato no permitido/i)).toBeInTheDocument();
    });
  });

  // ── 7. Botón de reenvío manual ────────────────────────────────────────

  it('el botón "Reenviar a elegibles" aparece si hay QR vigente y llama al endpoint correcto', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/qr/')       return Promise.resolve({ data: qrVigenteMock });
      if (url === '/qr/preview') return Promise.resolve({ data: new Blob() });
      return Promise.reject();
    });
    api.post.mockResolvedValue({ data: { ...resultadoDespachoMock } });

    renderPage();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Reenviar a elegibles/i })).toBeInTheDocument();
    });

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Reenviar a elegibles/i }));
    });

    await waitFor(() => {
      expect(api.post).toHaveBeenCalledWith('/qr/reenviar');
    });
  });

  // ── 8. Renders del encabezado ─────────────────────────────────────────

  it('renderiza el encabezado de la página correctamente', async () => {
    api.get.mockResolvedValue({ data: null });

    renderPage();

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /QR del Edificio/i })).toBeInTheDocument();
      expect(screen.getByText(/Gestioná el código QR/i)).toBeInTheDocument();
    });
  });
});
