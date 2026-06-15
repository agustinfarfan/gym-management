import { useState, useEffect, useRef } from 'react';
import api from '../api/axiosConfig';
import { Smartphone, Send, AlertTriangle, Inbox, Upload, Image as ImageIcon, XCircle, BarChart3, CheckCircle2, Lock, Building2, Check, X, ChevronRight, Clock } from 'lucide-react';

// ── Helpers ──────────────────────────────────────────────────────────────────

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
    al_dia:     { cls: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30', label: <><Check className="w-3 h-3"/> Al día</> },
    por_vencer: { cls: 'bg-amber-500/20 text-amber-400 border-amber-500/30',    label: <><Clock className="w-3 h-3"/> Por vencer</> },
    vencido:    { cls: 'bg-red-500/20 text-red-400 border-red-500/30',           label: <><X className="w-3 h-3"/> En deuda</> },
  };
  const { cls, label } = map[estado] || { cls: 'bg-gray-700 text-gray-400 border-gray-600', label: estado };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {label}
    </span>
  );
}

// ── Panel de QR de una sucursal ───────────────────────────────────────────────

function PanelSucursal({ sucursal, qrVigente, previewUrl, loadingPreview, onRefresh }) {
  const [archivoSeleccionado, setArchivo] = useState(null);
  const [preview, setPreview]             = useState(null);
  const [confirmar, setConfirmar]         = useState(false);
  const [enviando, setEnviando]           = useState(false);
  const [resultado, setResultado]         = useState(null);
  const [error, setError]                 = useState(null);
  const [mostrarBloqueados, setMostrarBloq] = useState(false);
  const [mostrarEnviados, setMostrarEnv]    = useState(false);
  const [showReenviarModal, setShowReenviarModal] = useState(false);
  const [sociosParaReenviar, setSociosParaReenviar] = useState([]);
  const [selectedSociosIds, setSelectedSociosIds] = useState([]);
  const [modalSearch, setModalSearch] = useState('');
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setArchivo(file);
    setResultado(null);
    setError(null);
    setConfirmar(false);
    setPreview(URL.createObjectURL(file));
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files?.[0];
    if (!file) return;
    setArchivo(file);
    setResultado(null);
    setError(null);
    setConfirmar(false);
    setPreview(URL.createObjectURL(file));
  };

  const handleSubir = async () => {
    if (!archivoSeleccionado) return;
    setEnviando(true);
    setError(null);
    setResultado(null);
    setConfirmar(false);
    const formData = new FormData();
    formData.append('file', archivoSeleccionado);
    try {
      const res = await api.post(`/qr/${sucursal.id}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResultado(res.data);
      if (fileInputRef.current) fileInputRef.current.value = '';
      onRefresh();
      alert(`QR cargado y procesado.\nEnviados: ${res.data.enviados}\nBloqueados por deuda: ${res.data.bloqueados}\nErrores: ${res.data.errores?.length || 0}`);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Ocurrió un error al subir el QR.';
      setError(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setEnviando(false);
    }
  };

  const openReenviarModal = async () => {
    try {
      const res = await api.get('/socios/');
      setSociosParaReenviar(res.data.filter(s => s.estado && s.estado.toLowerCase() === 'activo' && s.sucursal_id === sucursal.id));
      setSelectedSociosIds([]);
      setModalSearch('');
      setShowReenviarModal(true);
    } catch (err) {
      setError("Error al cargar socios para reenviar.");
    }
  };

  const toggleSocioSelection = (id) => {
    if (selectedSociosIds.includes(id)) {
      setSelectedSociosIds(selectedSociosIds.filter(sId => sId !== id));
    } else {
      setSelectedSociosIds([...selectedSociosIds, id]);
    }
  };

  const handleReenviar = async () => {
    setEnviando(true);
    setError(null);
    setResultado(null);
    setShowReenviarModal(false);
    try {
      const payload = selectedSociosIds.length > 0 ? { socios_ids: selectedSociosIds } : {};
      const res = await api.post(`/qr/${sucursal.id}/reenviar`, payload);
      setResultado(res.data);
      alert(`QR enviados exitosamente.\nEnviados: ${res.data.enviados}\nBloqueados por deuda: ${res.data.bloqueados}\nErrores: ${res.data.errores?.length || 0}`);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Error al reenviar el QR.';
      setError(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setEnviando(false);
    }
  };

  return (
    <div className="space-y-5">
      {/* Estado QR vigente */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-base font-semibold text-gray-200 flex items-center gap-2">
            <Smartphone className="w-5 h-5 text-primary-400" /> QR Vigente
          </h3>
          {qrVigente && (
            <button
              id={`btn-reenviar-qr-${sucursal.id}`}
              onClick={openReenviarModal}
              disabled={enviando}
              className="btn-secondary text-sm flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {enviando ? (
                <span className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin" />
              ) : <Send className="w-4 h-4" />}
              Reenviar a elegibles
            </button>
          )}
        </div>

        {qrVigente ? (
          <div className="flex flex-col md:flex-row gap-5 items-start">
            <div className="flex-shrink-0">
              {loadingPreview ? (
                <div className="w-32 h-32 bg-surface-700 rounded-xl flex items-center justify-center">
                  <div className="w-5 h-5 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
                </div>
              ) : previewUrl ? (
                <img
                  src={previewUrl}
                  alt={`QR de ${sucursal.nombre}`}
                  className="w-32 h-32 object-contain bg-white rounded-xl p-2 shadow-lg"
                />
              ) : (
                <div className="w-32 h-32 bg-surface-700 rounded-xl flex items-center justify-center text-gray-500 text-xs text-center p-3">
                  Imagen no disponible
                </div>
              )}
            </div>
            <div className="flex-1 space-y-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
                QR Activo
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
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
              <p className="text-xs text-amber-400/80 bg-amber-500/10 border border-amber-500/20 rounded-lg px-3 py-2 flex gap-2 items-start">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" /> Al cargar un nuevo QR, este será reemplazado y se enviarán correos automáticamente a los socios con cuota al día.
              </p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-8 gap-2 text-gray-500">
            <Inbox className="w-10 h-10 text-gray-600 mb-2" />
            <p className="text-base font-medium text-gray-400">Sin QR activo para esta sucursal</p>
            <p className="text-sm">Cargá una imagen para habilitar el acceso.</p>
          </div>
        )}
      </div>

      {/* Zona de carga */}
      <div className="card">
        <h3 className="text-base font-semibold text-gray-200 mb-4 flex items-center gap-2">
          <Upload className="w-5 h-5 text-primary-400" /> Cargar Nuevo QR
        </h3>

        <div
          id={`zona-drop-${sucursal.id}`}
          onDrop={handleDrop}
          onDragOver={(e) => e.preventDefault()}
          onClick={() => fileInputRef.current?.click()}
          className={`relative border-2 border-dashed rounded-xl p-7 text-center cursor-pointer transition-all duration-200
            ${preview
              ? 'border-primary-500/60 bg-primary-500/5'
              : 'border-gray-600 hover:border-primary-500/50 hover:bg-surface-700/30'
            }`}
        >
          <input
            id={`input-archivo-qr-${sucursal.id}`}
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/webp,image/gif"
            onChange={handleFileChange}
            className="hidden"
          />
          {preview ? (
            <div className="flex flex-col items-center gap-2">
              <img src={preview} alt="Preview" className="w-28 h-28 object-contain bg-white rounded-xl p-2 shadow-md" />
              <p className="text-sm text-primary-400 font-medium">{archivoSeleccionado?.name}</p>
              <p className="text-xs text-gray-500">Hacé clic para cambiar</p>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-2">
              <ImageIcon className="w-10 h-10 text-gray-500 mb-2" />
              <p className="text-gray-300 font-medium">Arrastrá o hacé clic para seleccionar</p>
              <p className="text-gray-500 text-sm">PNG, JPG, WEBP — máx. 10 MB</p>
            </div>
          )}
        </div>

        {archivoSeleccionado && (
          <div className="mt-4 space-y-3">
            <div className="flex items-start gap-2 bg-amber-500/10 border border-amber-500/20 rounded-lg px-4 py-3">
              <input
                id={`checkbox-confirmar-${sucursal.id}`}
                type="checkbox"
                checked={confirmar}
                onChange={(e) => setConfirmar(e.target.checked)}
                className="mt-0.5 accent-amber-400 w-4 h-4 flex-shrink-0"
              />
              <label htmlFor={`checkbox-confirmar-${sucursal.id}`} className="text-sm text-amber-300 cursor-pointer">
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
                id={`btn-subir-qr-${sucursal.id}`}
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
                ) : <><Send className="w-4 h-4"/> Cargar QR y Enviar Correos</>}
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-4 flex items-start gap-3 animate-fade-in">
          <XCircle className="w-8 h-8 text-red-500 flex-shrink-0" />
          <div>
            <p className="text-red-400 font-semibold">Error</p>
            <p className="text-red-300 text-sm mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Resultado del despacho */}
      {resultado && (
        <div className="card animate-fade-in space-y-5">
          <h3 className="text-base font-semibold text-gray-200 flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-primary-400" /> Resultado del Despacho
          </h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-surface-700/40 rounded-xl p-4 border border-gray-700/50 text-center">
              <p className="text-3xl font-black text-primary-400">{resultado.total_elegibles}</p>
              <p className="text-xs text-gray-400 mt-1 uppercase tracking-wider">Elegibles</p>
            </div>
            <div className="bg-emerald-500/10 rounded-xl p-4 border border-emerald-500/20 text-center">
              <p className="text-3xl font-black text-emerald-400">{resultado.enviados}</p>
              <p className="text-xs text-emerald-500 mt-1 uppercase tracking-wider flex items-center justify-center gap-1"><CheckCircle2 className="w-3 h-3"/> Enviados</p>
            </div>
            <div className="bg-red-500/10 rounded-xl p-4 border border-red-500/20 text-center">
              <p className="text-3xl font-black text-red-400">{resultado.bloqueados}</p>
              <p className="text-xs text-red-500 mt-1 uppercase tracking-wider flex items-center justify-center gap-1"><Lock className="w-3 h-3"/> Bloqueados</p>
            </div>
          </div>

          {resultado.socios_enviados?.length > 0 && (
            <div>
              <button
                onClick={() => setMostrarEnv(v => !v)}
                className="flex items-center gap-2 text-sm text-emerald-400 hover:text-emerald-300 font-medium transition-colors"
              >
                <ChevronRight className={`w-4 h-4 transition-transform duration-200 ${mostrarEnviados ? 'rotate-90' : ''}`} />
                Ver {resultado.socios_enviados.length} socio{resultado.socios_enviados.length !== 1 ? 's' : ''} que recibieron el QR
              </button>
              {mostrarEnviados && (
                <div className="mt-3 rounded-xl overflow-hidden border border-emerald-500/20">
                  <table className="w-full text-sm">
                    <thead className="bg-emerald-500/10">
                      <tr>
                        <th className="px-4 py-2 text-left text-emerald-400 font-semibold">Socio</th>
                        <th className="px-4 py-2 text-left text-emerald-400 font-semibold">Email</th>
                        <th className="px-4 py-2 text-left text-emerald-400 font-semibold">Cuota</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-emerald-500/10">
                      {resultado.socios_enviados.map(s => (
                        <tr key={s.id} className="hover:bg-emerald-500/5">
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

          {resultado.socios_bloqueados?.length > 0 && (
            <div>
              <button
                onClick={() => setMostrarBloq(v => !v)}
                className="flex items-center gap-2 text-sm text-red-400 hover:text-red-300 font-medium transition-colors"
              >
                <ChevronRight className={`w-4 h-4 transition-transform duration-200 ${mostrarBloqueados ? 'rotate-90' : ''}`} />
                {resultado.socios_bloqueados.length} socio{resultado.socios_bloqueados.length !== 1 ? 's' : ''} bloqueado{resultado.socios_bloqueados.length !== 1 ? 's' : ''} por deuda
              </button>
              {mostrarBloqueados && (
                <div className="mt-3 rounded-xl overflow-hidden border border-red-500/20">
                  <table className="w-full text-sm">
                    <thead className="bg-red-500/10">
                      <tr>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">Socio</th>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">DNI</th>
                        <th className="px-4 py-2 text-left text-red-400 font-semibold">Estado</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-red-500/10">
                      {resultado.socios_bloqueados.map(s => (
                        <tr key={s.id} className="hover:bg-red-500/5">
                          <td className="px-4 py-2 text-gray-200">{s.nombre} {s.apellido}</td>
                          <td className="px-4 py-2 text-gray-400">{s.dni}</td>
                          <td className="px-4 py-2"><EstadoCuotaBadge estado={s.estado_cuota} /></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {resultado.errores?.length > 0 && (
            <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-4">
              <p className="text-amber-400 font-semibold text-sm mb-2 flex items-center gap-1">
                <AlertTriangle className="w-4 h-4"/> {resultado.errores.length} envío{resultado.errores.length !== 1 ? 's' : ''} fallido{resultado.errores.length !== 1 ? 's' : ''}
              </p>
              <ul className="space-y-1">
                {resultado.errores.map(s => (
                  <li key={s.id} className="text-xs text-amber-300">{s.nombre} {s.apellido} — {s.email}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Reenviar Modal */}
      {showReenviarModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-5xl p-6 animate-fade-in max-h-[90vh] flex flex-col">
            <h2 className="text-xl font-bold text-gray-100 mb-2">Reenviar QR a Socios</h2>
            <p className="text-gray-400 text-sm mb-4">Seleccioná a qué socios enviarles el QR (y sus rutinas). Si no seleccionás ninguno, se enviará a TODOS los socios activos al día.</p>
            
            <div className="flex justify-between items-center mb-3">
              <input 
                type="text" 
                placeholder="Buscar por nombre, email o DNI..." 
                className="input-field w-1/2"
                value={modalSearch}
                onChange={(e) => setModalSearch(e.target.value)}
              />
              <div className="flex gap-3">
                <button 
                  onClick={() => setSelectedSociosIds(sociosParaReenviar.map(s => s.id))}
                  className="text-sm text-primary-400 hover:text-primary-300"
                >
                  Seleccionar Todos
                </button>
                <button 
                  onClick={() => setSelectedSociosIds([])}
                  className="text-sm text-gray-400 hover:text-gray-300"
                >
                  Limpiar Selección
                </button>
              </div>
            </div>

            <div className="bg-surface-900 border border-gray-700 rounded-lg p-4 overflow-y-auto flex-grow max-h-[500px] mb-4">
              {sociosParaReenviar.length === 0 ? (
                <p className="text-center text-gray-500 py-4">No hay socios activos disponibles en esta sucursal.</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                  {sociosParaReenviar
                    .filter(s => {
                      if (!modalSearch) return true;
                      const term = modalSearch.toLowerCase();
                      const full = `${s.nombre || ''} ${s.apellido || ''} ${s.email || ''} ${s.dni || ''}`.toLowerCase();
                      return full.includes(term);
                    })
                    .map(s => (
                    <label key={s.id} className="flex items-center gap-3 p-3 rounded hover:bg-surface-700 cursor-pointer transition-colors border border-gray-700/50">
                      <input 
                        type="checkbox" 
                        className="w-4 h-4 rounded border-gray-600 text-primary-500 focus:ring-primary-500 bg-surface-800"
                        checked={selectedSociosIds.includes(s.id)}
                        onChange={() => toggleSocioSelection(s.id)}
                      />
                      <div className="flex flex-col truncate">
                        <span className="text-gray-200 font-medium truncate">{s.nombre} {s.apellido}</span>
                        <span className="text-gray-500 text-xs truncate">{s.email}</span>
                      </div>
                    </label>
                  ))}
                  {sociosParaReenviar.filter(s => {
                      if (!modalSearch) return true;
                      const term = modalSearch.toLowerCase();
                      const full = `${s.nombre || ''} ${s.apellido || ''} ${s.email || ''} ${s.dni || ''}`.toLowerCase();
                      return full.includes(term);
                    }).length === 0 && (
                      <p className="text-center text-gray-500 py-4 col-span-full">No se encontraron socios que coincidan con la búsqueda.</p>
                  )}
                </div>
              )}
            </div>
            
            <div className="flex justify-between items-center pt-2 border-t border-gray-700/50 mt-2">
              <span className="text-sm text-gray-400">
                {selectedSociosIds.length === 0 ? 'Se enviará a TODOS los elegibles' : `${selectedSociosIds.length} socio(s) seleccionado(s)`}
              </span>
              <div className="flex gap-3">
                <button onClick={() => setShowReenviarModal(false)} className="btn-secondary">Cancelar</button>
                <button onClick={handleReenviar} className="btn-primary">
                  Confirmar Envío
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// ── Componente principal ──────────────────────────────────────────────────────

export default function QREdificio() {
  const [sucursales, setSucursales]         = useState([]);
  const [sucursalSeleccionada, setSucursal] = useState(null);
  const [qrPorSucursal, setQrPorSucursal]   = useState({});   // { [sucursal_id]: qrData | null }
  const [previewUrls, setPreviewUrls]        = useState({});   // { [sucursal_id]: blobUrl }
  const [loadingPreview, setLoadingPreview]  = useState({});   // { [sucursal_id]: bool }
  const [loadingInit, setLoadingInit]        = useState(true);

  // ── Carga inicial: sucursales activas + QRs vigentes ───────────────────────

  const fetchSucursales = async () => {
    try {
      const res = await api.get('/sucursales/', { params: { activo: true } });
      return res.data;
    } catch {
      return [];
    }
  };

  const fetchQrDeSucursal = async (sucursalId) => {
    try {
      const res = await api.get(`/qr/${sucursalId}`);
      return res.data; // puede ser null
    } catch {
      return null;
    }
  };

  const fetchPreviewDeSucursal = async (sucursalId) => {
    setLoadingPreview(prev => ({ ...prev, [sucursalId]: true }));
    try {
      const res = await api.get(`/qr/${sucursalId}/preview`, { responseType: 'blob' });
      const newUrl = URL.createObjectURL(res.data);
      setPreviewUrls(prev => {
        if (prev[sucursalId]) URL.revokeObjectURL(prev[sucursalId]);
        return { ...prev, [sucursalId]: newUrl };
      });
    } catch {
      setPreviewUrls(prev => ({ ...prev, [sucursalId]: null }));
    } finally {
      setLoadingPreview(prev => ({ ...prev, [sucursalId]: false }));
    }
  };

  const inicializar = async () => {
    setLoadingInit(true);
    const subs = await fetchSucursales();
    setSucursales(subs);
    if (subs.length > 0 && !sucursalSeleccionada) {
      setSucursal(subs[0]);
    }

    // Cargar QRs de todas las sucursales en paralelo
    const qrMap = {};
    await Promise.all(
      subs.map(async (s) => {
        const qr = await fetchQrDeSucursal(s.id);
        qrMap[s.id] = qr;
        if (qr) fetchPreviewDeSucursal(s.id);
      })
    );
    setQrPorSucursal(qrMap);
    setLoadingInit(false);
  };

  useEffect(() => { inicializar(); }, []);

  const handleRefresh = async () => {
    if (!sucursalSeleccionada) return;
    const qr = await fetchQrDeSucursal(sucursalSeleccionada.id);
    setQrPorSucursal(prev => ({ ...prev, [sucursalSeleccionada.id]: qr }));
    if (qr) fetchPreviewDeSucursal(sucursalSeleccionada.id);
  };

  // ── Render ─────────────────────────────────────────────────────────────────

  if (loadingInit) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
        <span className="ml-3 text-gray-400">Cargando sucursales...</span>
      </div>
    );
  }

  if (sucursales.length === 0) {
    return (
      <div className="animate-fade-in space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">QR del Edificio</h1>
          <p className="text-gray-500 mt-1">Gestioná el código QR de acceso por sucursal.</p>
        </div>
        <div className="card flex flex-col items-center justify-center py-16 gap-3 text-gray-500">
          <Building2 className="w-12 h-12 text-gray-600 mb-2" />
          <p className="text-lg font-medium text-gray-400">No hay sucursales activas</p>
          <p className="text-sm">Creá al menos una sucursal en la sección <strong>Sucursales</strong> para poder gestionar los QR.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="animate-fade-in space-y-6">

      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-100">QR del Edificio</h1>
        <p className="text-gray-500 mt-1">
          Gestioná el código QR de acceso por sucursal y el despacho automático por correo.
        </p>
      </div>

      {/* Resumen de todas las sucursales */}
      <div className="card">
        <h2 className="text-base font-semibold text-gray-200 mb-4 flex items-center gap-2">
          <Building2 className="w-5 h-5 text-primary-400" /> Estado por Sucursal
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {sucursales.map(s => {
            const qr = qrPorSucursal[s.id];
            const isSelected = sucursalSeleccionada?.id === s.id;
            return (
              <button
                key={s.id}
                id={`btn-sucursal-${s.id}`}
                onClick={() => setSucursal(s)}
                className={`text-left p-4 rounded-xl border transition-all duration-200 ${
                  isSelected
                    ? 'border-primary-500/60 bg-primary-500/10 ring-1 ring-primary-500/30'
                    : 'border-gray-700/50 bg-surface-700/30 hover:border-gray-600 hover:bg-surface-700/50'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <p className="font-semibold text-gray-200 text-sm">{s.nombre}</p>
                  {qr ? (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                      <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" />
                      Activo
                    </span>
                  ) : (
                    <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-gray-700/60 text-gray-500 border border-gray-600/30">
                      Sin QR
                    </span>
                  )}
                </div>
                {qr && (
                  <p className="text-xs text-gray-500 truncate">{qr.nombre_original}</p>
                )}
                {qr && (
                  <p className="text-xs text-gray-600 mt-0.5">{formatFecha(qr.updated_at || qr.fecha_subida)}</p>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* Selector de sucursal activa */}
      {sucursalSeleccionada && (
        <>
          <div className="flex items-center gap-3">
            <label className="text-sm font-medium text-gray-400 whitespace-nowrap">Sucursal activa:</label>
            <select
              id="select-sucursal-qr"
              value={sucursalSeleccionada.id}
              onChange={e => {
                const s = sucursales.find(x => x.id === parseInt(e.target.value));
                if (s) setSucursal(s);
              }}
              className="input-field max-w-xs"
            >
              {sucursales.map(s => (
                <option key={s.id} value={s.id}>{s.nombre}</option>
              ))}
            </select>
          </div>

          {/* Panel de la sucursal seleccionada */}
          <div>
            <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
              <Building2 className="w-6 h-6 text-primary-400" /> {sucursalSeleccionada.nombre}
            </h2>
            <PanelSucursal
              key={sucursalSeleccionada.id}
              sucursal={sucursalSeleccionada}
              qrVigente={qrPorSucursal[sucursalSeleccionada.id]}
              previewUrl={previewUrls[sucursalSeleccionada.id]}
              loadingPreview={loadingPreview[sucursalSeleccionada.id]}
              onRefresh={handleRefresh}
            />
          </div>
        </>
      )}
    </div>
  );
}
