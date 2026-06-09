import { render, screen, fireEvent, act, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import QREdificio from '../QREdificio';

// ── Mock de axios ─────────────────────────────────────────────────────────────

vi.mock('../../api/axiosConfig', () => ({
  default: {
    get:  vi.fn(),
    post: vi.fn(),
  },
}));

import api from '../../api/axiosConfig';

// ── Mock de URL.createObjectURL / revokeObjectURL ─────────────────────────────

global.URL.createObjectURL = vi.fn(() => 'blob:mock-url');
global.URL.revokeObjectURL = vi.fn();

// ── Datos de prueba ───────────────────────────────────────────────────────────

const sucursalesMock = [
  { id: 1, nombre: 'Sede Centro', activo: true },
  { id: 2, nombre: 'Sede Norte',  activo: true },
];

const qrSedeCentroMock = {
  id: 1,
  sucursal_id: 1,
  sucursal_nombre: 'Sede Centro',
  nombre_original: 'qr_centro.png',
  ruta_archivo: 'uploads/qr/sucursal_1_qr.png',
  subido_por: 'admin@gimnasio.com',
  fecha_subida: '2026-06-01T10:00:00',
  updated_at:   '2026-06-01T10:00:00',
};

const resultadoDespachoMock = {
  total_elegibles: 3,
  enviados: 2,
  bloqueados: 1,
  socios_enviados: [
    { id: 1, nombre: 'Juan',  apellido: 'Pérez',  email: 'juan@test.com',  estado_cuota: 'al_dia' },
    { id: 2, nombre: 'María', apellido: 'García', email: 'maria@test.com', estado_cuota: 'por_vencer' },
  ],
  socios_bloqueados: [
    { id: 3, nombre: 'Pedro', apellido: 'Lopez', email: 'pedro@test.com', dni: '33333333', estado_cuota: 'vencido' },
  ],
  errores: [],
};

// ── Helper ────────────────────────────────────────────────────────────────────

const renderPage = () =>
  render(
    <MemoryRouter>
      <QREdificio />
    </MemoryRouter>
  );

// ── Setup por defecto de mocks de API ─────────────────────────────────────────

function setupMocksConQr() {
  api.get.mockImplementation((url) => {
    if (url === '/sucursales/')         return Promise.resolve({ data: sucursalesMock });
    if (url === '/qr/1')               return Promise.resolve({ data: qrSedeCentroMock });
    if (url === '/qr/2')               return Promise.resolve({ data: null });
    if (url === '/qr/1/preview')       return Promise.resolve({ data: new Blob(['img'], { type: 'image/png' }) });
    if (url === '/qr/2/preview')       return Promise.reject(new Error('no preview'));
    return Promise.reject(new Error(`URL no mockeada: ${url}`));
  });
}

function setupMocksSinQr() {
  api.get.mockImplementation((url) => {
    if (url === '/sucursales/') return Promise.resolve({ data: sucursalesMock });
    if (url === '/qr/1')        return Promise.resolve({ data: null });
    if (url === '/qr/2')        return Promise.resolve({ data: null });
    return Promise.reject(new Error(`URL no mockeada: ${url}`));
  });
}

// ═══════════════════════════════════════════════════════════════════════════════
// Tests
// ═══════════════════════════════════════════════════════════════════════════════

describe('QREdificio – gestión de QR por sucursal', () => {

  beforeEach(() => {
    vi.clearAllMocks();
  });

  // ── 1. Sin sucursales ──────────────────────────────────────────────────────

  it('muestra aviso cuando no hay sucursales activas', async () => {
    api.get.mockImplementation((url) => {
      if (url === '/sucursales/') return Promise.resolve({ data: [] });
      return Promise.reject();
    });

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/No hay sucursales activas/i)).toBeInTheDocument();
    });
  });

  // ── 2. Encabezado y título ─────────────────────────────────────────────────

  it('renderiza el encabezado de la página correctamente', async () => {
    setupMocksSinQr();
    renderPage();

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /QR del Edificio/i })).toBeInTheDocument();
      expect(screen.getByText(/Gestioná el código QR/i)).toBeInTheDocument();
    });
  });

  // ── 3. Resumen de sucursales ───────────────────────────────────────────────

  it('muestra el resumen de todas las sucursales con sus estados', async () => {
    setupMocksConQr();
    renderPage();

    await waitFor(() => {
      // Los nombres aparecen en el grid (y quizás también en el panel), usamos getAllByText
      expect(screen.getAllByText('Sede Centro').length).toBeGreaterThanOrEqual(1);
      expect(screen.getAllByText('Sede Norte').length).toBeGreaterThanOrEqual(1);
    });
  });

  it('muestra "QR Activo" para la sucursal que tiene QR y "Sin QR" para la que no', async () => {
    setupMocksConQr();
    renderPage();

    await waitFor(() => {
      expect(screen.getByText('Activo')).toBeInTheDocument();
      expect(screen.getByText('Sin QR')).toBeInTheDocument();
    });
  });

  // ── 4. Selector de sucursal ───────────────────────────────────────────────

  it('muestra el selector de sucursal activa con las opciones correctas', async () => {
    setupMocksSinQr();
    renderPage();

    await waitFor(() => {
      const select = screen.getByRole('combobox');
      expect(select).toBeInTheDocument();
    });

    const options = screen.getAllByRole('option');
    expect(options.some(o => o.textContent === 'Sede Centro')).toBe(true);
    expect(options.some(o => o.textContent === 'Sede Norte')).toBe(true);
  });

  it('cambia el panel al seleccionar otra sucursal en el selector', async () => {
    setupMocksConQr();
    renderPage();

    await waitFor(() => screen.getByRole('combobox'));

    // Cambiar a Sede Norte
    await act(async () => {
      fireEvent.change(screen.getByRole('combobox'), { target: { value: '2' } });
    });

    // El título del panel debe actualizarse
    await waitFor(() => {
      expect(screen.getByText(/Sede Norte/i, { selector: 'h2' })).toBeInTheDocument();
    });
  });

  // ── 5. Panel con QR vigente ───────────────────────────────────────────────

  it('muestra info del QR vigente cuando existe para la sucursal seleccionada', async () => {
    setupMocksConQr();
    renderPage();

    await waitFor(() => {
      // El nombre del archivo y el admin pueden aparecer en el grid y en el panel
      expect(screen.getAllByText('qr_centro.png').length).toBeGreaterThanOrEqual(1);
      expect(screen.getAllByText('admin@gimnasio.com').length).toBeGreaterThanOrEqual(1);
      expect(screen.getByText(/QR Activo/i)).toBeInTheDocument();
    });
  });

  it('muestra "Sin QR activo" cuando la sucursal no tiene QR', async () => {
    setupMocksSinQr();
    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/Sin QR activo para esta sucursal/i)).toBeInTheDocument();
    });
  });

  // ── 6. Botón Reenviar ──────────────────────────────────────────────────────

  it('muestra el botón "Reenviar a elegibles" cuando hay QR vigente', async () => {
    setupMocksConQr();
    renderPage();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Reenviar a elegibles/i })).toBeInTheDocument();
    });
  });

  it('el botón Reenviar llama al endpoint correcto de la sucursal seleccionada', async () => {
    setupMocksConQr();
    api.post.mockResolvedValue({ data: resultadoDespachoMock });

    renderPage();
    await waitFor(() => screen.getByRole('button', { name: /Reenviar a elegibles/i }));

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Reenviar a elegibles/i }));
    });

    await waitFor(() => {
      expect(api.post).toHaveBeenCalledWith('/qr/1/reenviar');
    });
  });

  // ── 7. Carga de archivo ───────────────────────────────────────────────────

  it('el botón de subida está deshabilitado sin marcar confirmación', async () => {
    setupMocksSinQr();
    renderPage();

    await waitFor(() => screen.getByText(/Sin QR activo/i));

    const file = new File(['(qr content)'], 'qr_test.png', { type: 'image/png' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr-1'), {
        target: { files: [file] },
      });
    });

    await waitFor(() => {
      const btn = screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i });
      expect(btn).toBeDisabled();
    });
  });

  it('envía POST al endpoint correcto de la sucursal al subir un QR', async () => {
    setupMocksConQr();
    api.post.mockResolvedValue({ data: resultadoDespachoMock });

    renderPage();
    await waitFor(() => screen.getByText(/QR Activo/i));

    const file = new File(['qr-data'], 'nuevo_qr.png', { type: 'image/png' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr-1'), {
        target: { files: [file] },
      });
    });

    await waitFor(() => screen.getByLabelText(/Entiendo que/i));
    fireEvent.click(screen.getByLabelText(/Entiendo que/i));

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i }));
    });

    await waitFor(() => {
      expect(api.post).toHaveBeenCalledWith(
        '/qr/1/upload',
        expect.any(FormData),
        expect.any(Object)
      );
    });
  });

  // ── 8. Resultado del despacho ─────────────────────────────────────────────

  it('muestra el resultado del despacho tras subida exitosa', async () => {
    setupMocksConQr();
    api.post.mockResolvedValue({ data: resultadoDespachoMock });

    renderPage();
    await waitFor(() => screen.getByText(/QR Activo/i));

    const file = new File(['qr'], 'nuevo_qr.png', { type: 'image/png' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr-1'), { target: { files: [file] } });
    });

    await waitFor(() => screen.getByLabelText(/Entiendo que/i));
    fireEvent.click(screen.getByLabelText(/Entiendo que/i));

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /Cargar QR y Enviar Correos/i }));
    });

    await waitFor(() => {
      expect(screen.getByText(/Resultado del Despacho/i)).toBeInTheDocument();
    });
  });

  // ── 9. Manejo de errores ──────────────────────────────────────────────────

  it('muestra mensaje de error si la API falla al subir', async () => {
    setupMocksSinQr();
    api.post.mockRejectedValue({
      response: { data: { detail: 'Formato no permitido. Use: .png, .jpg, .webp' } },
    });

    renderPage();
    await waitFor(() => screen.getByText(/Sin QR activo/i));

    const file = new File(['bad'], 'archivo.bmp', { type: 'image/bmp' });
    await act(async () => {
      fireEvent.change(document.getElementById('input-archivo-qr-1'), { target: { files: [file] } });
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
});
