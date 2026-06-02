import { useState, useEffect, useRef } from 'react';
import api from '../api/axiosConfig';

// ── Helpers ─────────────────────────────────────────────────────────────────

function formatFecha(isoStr) {
  if (!isoStr) return '—';
  const d = new Date(isoStr.includes('T') ? isoStr : isoStr + 'T00:00:00');
  return d.toLocaleString('es-AR', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

function EstadoCuotaBadge({ estado }) {
  const map = {
    al_dia:     { cls: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30', label: '✓ Al día' },
    por_vencer: { cls: 'bg-amber-500/20 text-amber-400 border-amber-500/30',    label: '⏰ Por vencer' },
    vencido:    { cls: 'bg-red-500/20 text-red-400 border-red-500/30',           label: '✗ En deuda' },
  };
  const { cls, label } = map[estado] || { cls: 'bg-gray-700 text-gray-400 border-gray-600', label: estado };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {label}
    </span>
  );
}

// ── Componente principal ─────────────────────────────────────────────────────

export default function QREdificio() {
  const [qrVigente, setQrVigente]           = useState(null);
  const [loadingQr, setLoadingQr]           = useState(true);
  const [archivoSeleccionado, setArchivo]   = useState(null);
  const [preview, setPreview]               = useState(null);
  const [enviando, setEnviando]             = useState(false);
  const [resultado, setResultado]           = useState(null);
  const [error, setError]                   = useState(null);
  const [mostrarBloqueados, setMostrarBloq] = useState(false);
  const [mostrarEnviados, setMostrarEnv]    = useState(false);
  const [confirmar, setConfirmar]           = useState(false);
  const [previewQr, setPreviewQr]           = useState(null);
  const [loadingPreview, setLoadingPreview] = useState(false);
  const fileInputRef = useRef(null);

  // ── Fetch QR vigente ────────────────────────────────────────────────────

  const fetchQrVigente = async () => {
    setLoadingQr(true);
    try {
      const res = await api.get('/qr/');
      setQrVigente(res.data);
      if (res.data) fetchPreviewQr();
    } catch {
      setQrVigente(null);
    } finally {
      setLoadingQr(false);
    }
  };

  const fetchPreviewQr = async () => {
    setLoadingPreview(true);
    try {
      const res = await api.get('/qr/preview', { responseType: 'blob' });
      const newUrl = URL.createObjectURL(res.data);
      setPreviewQr((oldUrl) => {
        if (oldUrl) URL.revokeObjectURL(oldUrl);
        return newUrl;
      });
    } catch {
      setPreviewQr(null);
    } finally {
      setLoadingPreview(false);
    }
  };

  useEffect(() => {
    fetchQrVigente();
  }, []);

  // ── Selección de archivo ────────────────────────────────────────────────

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setArchivo(file);
    setResultado(null);
    setError(null);
    setConfirmar(false);
    const url = URL.createObjectURL(file);
    setPreview(url);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files?.[0];
    if (!file) return;
    setArchivo(file);
    setResultado(null);
    setError(null);
    setConfirmar(false);
    const url = URL.createObjectURL(file);
    setPreview(url);
  };

  const handleDragOver = (e) => e.preventDefault();

  // ── Subida de QR ─────────────────────────────────────────────────────────

  const handleSubir = async () => {
    if (!archivoSeleccionado) return;
    setEnviando(true);
    setError(null);
    setResultado(null);
    setConfirmar(false);

    const formData = new FormData();
    formData.append('file', archivoSeleccionado);

    try {
      const res = await api.post('/qr/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResultado(res.data);
      setArchivo(null);
      setPreview(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      await fetchQrVigente();
    } catch (err) {
      const msg = err.response?.data?.detail || 'Ocurrió un error al subir el QR.';
      setError(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setEnviando(false);
    }
  };

  // ── Reenvío manual ────────────────────────────────────────────────────────

  const handleReenviar = async () => {
    setEnviando(true);
    setError(null);
    setResultado(null);
    try {
      const res = await api.post('/qr/reenviar');
      setResultado(res.data);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Error al reenviar el QR.';
      setError(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setEnviando(false);
    }
  };

  // ── Render ────────────────────────────────────────────────────────────────

  return (
    <div className="animate-fade-in space-y-6">

      {/* ── Header ── */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">QR del Edificio</h1>
          <p className="text-gray-500 mt-1">
            Gestioná el código QR de acceso al edificio y el despacho automático por correo.
          </p>
        </div>
        {qrVigente && (
          <button
            id="btn-reenviar-qr"
            onClick={handleReenviar}
            disabled={enviando}
            className="btn-secondary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {enviando ? (
              <span className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin" />
            ) : '📤'}
            Reenviar a elegibles
          </button>
        )}
      </div>

      {/* ── Estado del QR vigente ── */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
          <span>📲</span> QR Vigente
        </h2>

        {loadingQr ? (
          <div className="flex justify-center py-8">
            <div className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : qrVigente ? (
          <div className="flex flex-col md:flex-row gap-6 items-start">
            {/* Imagen */}
            <div className="flex-shrink-0">
              {loadingPreview ? (
                <div className="w-40 h-40 bg-surface-700 rounded-xl flex items-center justify-center">
                  <div className="w-6 h-6 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
                </div>
              ) : previewQr ? (
                <img
                  id="qr-vigente-img"
                  src={previewQr}
                  alt="QR del edificio vigente"
                  className="w-40 h-40 object-contain bg-white rounded-xl p-2 shadow-lg"
                />
              ) : (
                <div className="w-40 h-40 bg-surface-700 rounded-xl flex items-center justify-center text-gray-500 text-sm text-center p-4">
                  Imagen no disponible
                </div>
              )}
            </div>

            {/* Info */}
            <div className="flex-1 space-y-3">
              <div className="flex items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                  <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
                  QR Activo
                </span>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
                <div>
                  <p className="text-gray-500 text-xs uppercase tracking-wider mb-0.5">Archivo</p>
                  <p className="text-gray-200 font-medium truncate">{qrVigente.nombre_original}</p>
                </div>
                <div>
                  <p className="text-gray-500 text-xs uppercase tracking-wider mb-0.5">Cargado</p>
                  <p className="text-gray-200 font-medium">{formatFecha(qrVigente.updated_at || qrVigente.fecha_subida)}</p>
                </div>
                {qrVigente.subido_por && (
                  <div>
                    <p className="text-gray-500 text-xs uppercase tracking-wider mb-0.5">Subido por</p>
                    <p className="text-gray-200 font-medium">{qrVigente.subido_por}</p>
                  </div>
                )}
              </div>
              <p className="text-xs text-amber-400/80 bg-amber-500/10 border border-amber-500/20 rounded-lg px-3 py-2">
                ⚠ Al cargar un nuevo QR, este será reemplazado y se enviarán correos automáticamente a los socios con cuota al día.
              </p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-10 gap-3 text-gray-500">
            <span className="text-5xl">📭</span>
            <p id="estado-sin-qr" className="text-lg font-medium text-gray-400">Sin QR activo</p>
            <p className="text-sm">Cargá una imagen para habilitar el acceso al edificio.</p>
          </div>
        )}
      </div>

      {/* ── Carga de nuevo QR ── */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
          <span>⬆️</span> Cargar Nuevo QR
        </h2>

        {/* Zona drag & drop */}
        <div
          id="zona-drop"
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onClick={() => fileInputRef.current?.click()}
          className={`relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200
            ${preview
              ? 'border-primary-500/60 bg-primary-500/5'
              : 'border-gray-600 hover:border-primary-500/50 hover:bg-surface-700/30'
            }`}
        >
          <input
            id="input-archivo-qr"
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/webp,image/gif"
            onChange={handleFileChange}
            className="hidden"
          />

          {preview ? (
            <div className="flex flex-col items-center gap-3">
              <img
                src={preview}
                alt="Preview del nuevo QR"
                className="w-36 h-36 object-contain bg-white rounded-xl p-2 shadow-md"
              />
              <p className="text-sm text-primary-400 font-medium">{archivoSeleccionado?.name}</p>
              <p className="text-xs text-gray-500">
                {archivoSeleccionado ? `${(archivoSeleccionado.size / 1024).toFixed(1)} KB` : ''}
              </p>
              <p className="text-xs text-gray-500">Hacé clic para cambiar la imagen</p>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-3">
              <span className="text-4xl text-gray-500">🖼️</span>
              <div>
                <p className="text-gray-300 font-medium">Arrastrá o hacé clic para seleccionar</p>
                <p className="text-gray-500 text-sm mt-1">PNG, JPG, WEBP — máx. 10 MB</p>
              </div>
            </div>
          )}
        </div>

        {/* Confirmación y botón */}
        {archivoSeleccionado && (
          <div className="mt-4 space-y-3">
            <div className="flex items-start gap-2 bg-amber-500/10 border border-amber-500/20 rounded-lg px-4 py-3">
              <input
                id="checkbox-confirmar"
                type="checkbox"
                checked={confirmar}
                onChange={(e) => setConfirmar(e.target.checked)}
                className="mt-0.5 accent-amber-400 w-4 h-4 flex-shrink-0"
              />
              <label htmlFor="checkbox-confirmar" className="text-sm text-amber-300 cursor-pointer">
                Entiendo que al cargar este QR, <strong>se reemplazará el anterior</strong> y se enviarán
                correos automáticamente a todos los socios <strong>con cuota al día</strong>.
              </label>
            </div>

            <div className="flex justify-end gap-3">
              <button
                type="button"
                onClick={() => { setArchivo(null); setPreview(null); setConfirmar(false); if (fileInputRef.current) fileInputRef.current.value = ''; }}
                className="btn-secondary"
              >
                Cancelar
              </button>
              <button
                id="btn-subir-qr"
                type="button"
                onClick={handleSubir}
                disabled={!confirmar || enviando}
                className="btn-primary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {enviando ? (
                  <>
                    <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    Enviando correos...
                  </>
                ) : (
                  '📤 Cargar QR y Enviar Correos'
                )}
              </button>
            </div>
          </div>
        )}
      </div>

      {/* ── Error ── */}
      {error && (
        <div id="mensaje-error" className="bg-red-500/10 border border-red-500/30 rounded-xl p-4 flex items-start gap-3 animate-fade-in">
          <span className="text-2xl flex-shrink-0">❌</span>
          <div>
            <p className="text-red-400 font-semibold">Error</p>
            <p className="text-red-300 text-sm mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* ── Resultado del despacho ── */}
      {resultado && (
        <div id="resultado-despacho" className="card animate-fade-in space-y-5">
          <h2 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
            <span>📊</span> Resultado del Despacho
          </h2>

          {/* Tarjetas de conteo */}
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div className="bg-surface-700/40 rounded-xl p-4 border border-gray-700/50 text-center">
              <p className="text-3xl font-black text-primary-400">{resultado.total_elegibles}</p>
              <p className="text-xs text-gray-400 mt-1 uppercase tracking-wider">Elegibles</p>
            </div>
            <div className="bg-emerald-500/10 rounded-xl p-4 border border-emerald-500/20 text-center">
              <p id="contador-enviados" className="text-3xl font-black text-emerald-400">{resultado.enviados}</p>
              <p className="text-xs text-emerald-500 mt-1 uppercase tracking-wider">✅ Correos enviados</p>
            </div>
            <div className="bg-red-500/10 rounded-xl p-4 border border-red-500/20 text-center col-span-2 md:col-span-1">
              <p id="contador-bloqueados" className="text-3xl font-black text-red-400">{resultado.bloqueados}</p>
              <p className="text-xs text-red-500 mt-1 uppercase tracking-wider">🔒 Bloqueados por deuda</p>
            </div>
          </div>

          {/* Socios enviados (colapsable) */}
          {resultado.socios_enviados?.length > 0 && (
            <div>
              <button
                onClick={() => setMostrarEnv((v) => !v)}
                className="flex items-center gap-2 text-sm text-emerald-400 hover:text-emerald-300 font-medium transition-colors"
              >
                <span className={`transition-transform duration-200 ${mostrarEnviados ? 'rotate-90' : ''}`}>▶</span>
                Ver {resultado.socios_enviados.length} socio{resultado.socios_enviados.length !== 1 ? 's' : ''} que recibieron el QR
              </button>
              {mostrarEnviados && (
                <div className="mt-3 rounded-xl overflow-hidden border border-emerald-500/20">
                  <table className="w-full text-sm">
                    <thead className="bg-emerald-500/10">
                      <tr>
                        <th className="px-4 py-2 text-left text-emerald-400 font-semibold">Socio</th>
                        <th className="px-4 py-2 text-left text-emerald-400 font-semibold">Email</th>
                        <th className="px-4 py-2 text-left text-emerald-400 font-semibold">Estado cuota</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-emerald-500/10">
                      {resultado.socios_enviados.map((s) => (
                        <tr key={s.id} className="hover:bg-emerald-500/5 transition-colors">
                          <td className="px-4 py-2 text-gray-200">{s.nombre} {s.apellido}</td>
                          <td className="px-4 py-2 text-gray-400">{s.email}</td>
                          <td className="px-4 py-2"><EstadoCuotaBadge estado={s.estado_cuota} /></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {/* Socios bloqueados (colapsable) */}
          {resultado.socios_bloqueados?.length > 0 && (
            <div>
              <button
                id="btn-ver-bloqueados"
                onClick={() => setMostrarBloq((v) => !v)}
                className="flex items-center gap-2 text-sm text-red-400 hover:text-red-300 font-medium transition-colors"
              >
                <span className={`transition-transform duration-200 ${mostrarBloqueados ? 'rotate-90' : ''}`}>▶</span>
                Ver {resultado.socios_bloqueados.length} socio{resultado.socios_bloqueados.length !== 1 ? 's' : ''} bloqueados por deuda
              </button>
              {mostrarBloqueados && (
                <div className="mt-3 rounded-xl overflow-hidden border border-red-500/20">
                  <table className="w-full text-sm">
                    <thead className="bg-red-500/10">
                      <tr>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">Socio</th>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">DNI</th>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">Email</th>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">Estado</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-red-500/10">
                      {resultado.socios_bloqueados.map((s) => (
                        <tr key={s.id} className="hover:bg-red-500/5 transition-colors">
                          <td className="px-4 py-2 text-gray-200">{s.nombre} {s.apellido}</td>
                          <td className="px-4 py-2 text-gray-400">{s.dni}</td>
                          <td className="px-4 py-2 text-gray-400">{s.email}</td>
                          <td className="px-4 py-2"><EstadoCuotaBadge estado={s.estado_cuota} /></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {/* Errores de envío */}
          {resultado.errores?.length > 0 && (
            <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-4">
              <p className="text-amber-400 font-semibold text-sm mb-2">
                ⚠ {resultado.errores.length} envío{resultado.errores.length !== 1 ? 's' : ''} fallido{resultado.errores.length !== 1 ? 's' : ''}
              </p>
              <ul className="space-y-1">
                {resultado.errores.map((s) => (
                  <li key={s.id} className="text-xs text-amber-300">
                    {s.nombre} {s.apellido} — {s.email}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Mensaje si SMTP deshabilitado */}
          {resultado.enviados === resultado.total_elegibles && resultado.total_elegibles > 0 && (
            <p className="text-xs text-gray-500 text-center italic">
              Nota: Si SMTP_ENABLED=False en .env, los correos se simulan (modo desarrollo).
            </p>
          )}
        </div>
      )}
    </div>
  );
}
