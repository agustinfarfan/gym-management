import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';
import { AlertTriangle, Clock, Hourglass, CreditCard, ClipboardList, FileText, Check, Lock, SlidersHorizontal, ChevronDown, ChevronUp, Trash2 } from 'lucide-react';

const estadoBadge = (estado) => {
  const map = { pendiente: 'badge-warning', confirmado: 'badge-success', rechazado: 'badge-danger', parcial: 'badge-warning' };
  return <span className={map[estado] || 'badge-info'}>{estado === 'parcial' ? 'Pago Parcial' : estado}</span>;
};

const emptyForm = { socio_id: '', monto: '', metodo_pago: 'efectivo', fecha_vencimiento: '', observaciones: '' };
const emptyPlanForm = { nombre: '', meses: 1, precio: '' };

export default function Pagos() {
  const [activeTab, setActiveTab] = useState('seguimiento_cuotas');
  
  const [pagos, setPagos] = useState([]);
  const [socios, setSocios] = useState([]);
  const [estadoCuotas, setEstadoCuotas] = useState([]);
  const [planes, setPlanes] = useState([]);
  const [cuotasPendientes, setCuotasPendientes] = useState([]);
  
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showPlanModal, setShowPlanModal] = useState(false);
  const [showObsModal, setShowObsModal] = useState(null); // pago object or null
  
  const [socioSearch, setSocioSearch] = useState('');
  const [showSocioDropdown, setShowSocioDropdown] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [planForm, setPlanForm] = useState(emptyPlanForm);
  const [filtroEstado, setFiltroEstado] = useState('');
  const [search, setSearch] = useState('');
  const [filtroMetodo, setFiltroMetodo] = useState('');
  const [fechaDesde, setFechaDesde] = useState('');
  const [fechaHasta, setFechaHasta] = useState('');
  const [showFilters, setShowFilters] = useState(false);
  const [socioInfo, setSocioInfo] = useState(null); // info del socio seleccionado en el modal
  const [fechaVencLocked, setFechaVencLocked] = useState(false); // true cuando la cuota está incompleta

  const [cuotasSearch, setCuotasSearch] = useState('');
  const [cuotasFiltroPlan, setCuotasFiltroPlan] = useState('');
  const [cuotasFiltroEstado, setCuotasFiltroEstado] = useState('');
  const [cuotasFechaDesde, setCuotasFechaDesde] = useState('');
  const [cuotasFechaHasta, setCuotasFechaHasta] = useState('');
  const [showCuotasFilters, setShowCuotasFilters] = useState(false);

  const fetchPagos = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filtroEstado) params.estado = filtroEstado;
      if (search) params.search = search;
      if (filtroMetodo) params.metodo_pago = filtroMetodo;
      if (fechaDesde) params.fecha_desde = fechaDesde;
      if (fechaHasta) params.fecha_hasta = fechaHasta;
      
      const res = await api.get('/pagos/', { params });
      setPagos(res.data);
    } catch { /* handle */ }
    setLoading(false);
  };

  const fetchSocios = async () => {
    try {
      const res = await api.get('/socios/');
      setSocios(res.data);
    } catch { /* handle */ }
  };

  const fetchEstadoCuotas = async () => {
    setLoading(true);
    try {
      const res = await api.get('/socios/estado-cuotas');
      setEstadoCuotas(res.data);
    } catch { /* handle */ }
    setLoading(false);
  };

  const fetchPlanes = async () => {
    try {
      const res = await api.get('/planes/');
      setPlanes(res.data);
    } catch { /* handle */ }
  };

  const fetchCuotasPendientes = async () => {
    try {
      const res = await api.get('/pagos/cuotas-pendientes');
      setCuotasPendientes(res.data);
    } catch { /* handle */ }
  };

  useEffect(() => {
    fetchPlanes();
    fetchSocios();
    fetchEstadoCuotas();
    fetchCuotasPendientes();
  }, []);

  useEffect(() => {
    if (activeTab === 'registro_pagos') {
      fetchPagos();
      fetchCuotasPendientes();
    } else if (activeTab === 'seguimiento_cuotas') {
      fetchEstadoCuotas();
    } else if (activeTab === 'planes') {
      fetchPlanes();
    }
  }, [activeTab, filtroEstado, search, filtroMetodo, fechaDesde, fechaHasta]);

  // ── Auto-fill al seleccionar socio ──
  const handleSocioSelection = (socioId) => {
    if (!socioId) {
      setForm({ ...emptyForm });
      setSocioInfo(null);
      setFechaVencLocked(false);
      return;
    }

    const cuotaInfo = estadoCuotas.find(c => c.id === Number(socioId));
    
    if (cuotaInfo && cuotaInfo.plan_precio > 0) {
      const cuotaCompleta = cuotaInfo.monto_faltante <= 0;
      
      let fechaVenc = '';
      if (cuotaCompleta && cuotaInfo.fecha_vencimiento_actual && cuotaInfo.plan_meses) {
        // Cuota completa → calcular siguiente fecha de vencimiento
        const d = new Date(cuotaInfo.fecha_vencimiento_actual.includes('T') ? cuotaInfo.fecha_vencimiento_actual : cuotaInfo.fecha_vencimiento_actual + 'T00:00:00');
        d.setMonth(d.getMonth() + cuotaInfo.plan_meses);
        fechaVenc = d.toISOString().split('T')[0];
      } else if (cuotaInfo.fecha_vencimiento_actual) {
        // Cuota incompleta → mantener misma fecha de vencimiento
        fechaVenc = cuotaInfo.fecha_vencimiento_actual;
      }

      const montoSugerido = cuotaCompleta ? cuotaInfo.plan_precio : cuotaInfo.monto_faltante;

      setForm({
        ...emptyForm,
        socio_id: socioId,
        monto: montoSugerido,
        fecha_vencimiento: fechaVenc,
      });
      setSocioInfo(cuotaInfo);
      // Bloquear fecha si la cuota NO está completa
      setFechaVencLocked(!cuotaCompleta && !!fechaVenc);
    } else {
      setForm({ ...emptyForm, socio_id: socioId });
      setSocioInfo(cuotaInfo || null);
      setFechaVencLocked(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.socio_id) {
      alert('Por favor, busque y seleccione un socio de la lista.');
      return;
    }
    const payload = { ...form, socio_id: Number(form.socio_id), monto: Number(form.monto) };
    if (!payload.fecha_vencimiento) delete payload.fecha_vencimiento;
    if (!payload.observaciones) delete payload.observaciones;
    try {
      await api.post('/pagos/', payload);
      setShowModal(false);
      setForm(emptyForm);
      setSocioInfo(null);
      setFechaVencLocked(false);
      setSocioSearch('');
      if (activeTab === 'registro_pagos') fetchPagos();
      fetchEstadoCuotas();
      fetchCuotasPendientes();
    } catch { /* handle */ }
  };

  // Pre-fill form from a pending cuota card
  const handleRegistrarDesde = (cuota) => {
    setForm({
      socio_id: String(cuota.socio_id),
      monto: cuota.monto_faltante,
      metodo_pago: 'efectivo',
      fecha_vencimiento: cuota.fecha_vencimiento || '',
      observaciones: '',
    });
    // Set socioInfo for the modal progress bar
    const cuotaInfo = estadoCuotas.find(c => c.id === cuota.socio_id);
    setSocioInfo(cuotaInfo || null);
    // Cuota pendiente → bloquear fecha de vencimiento
    setFechaVencLocked(true);
    setSocioSearch(`${cuota.socio_nombre} — DNI ${cuota.socio_dni}`);
    setShowModal(true);
  };

  const handlePlanSubmit = async (e) => {
    e.preventDefault();
    const payload = { ...planForm, meses: Number(planForm.meses), precio: Number(planForm.precio) };
    try {
      await api.post('/planes/', payload);
      setShowPlanModal(false);
      setPlanForm(emptyPlanForm);
      fetchPlanes();
    } catch { /* handle */ }
  };

  const deletePlan = async (id) => {
    if (!confirm('¿Eliminar este plan?')) return;
    try {
      await api.delete(`/planes/${id}`);
      fetchPlanes();
    } catch { alert('No se pudo eliminar el plan'); }
  };

  const cambiarEstado = async (id, nuevoEstado) => {
    await api.put(`/pagos/${id}`, { estado: nuevoEstado });
    fetchPagos();
    fetchEstadoCuotas();
  };

  const getSocioNombre = (socioId) => {
    const s = socios.find((s) => s.id === socioId);
    return s ? `${s.nombre} ${s.apellido}` : `#${socioId}`;
  };

  const badgeCuota = (estado) => {
    const map = { al_dia: 'badge-success', por_vencer: 'badge-warning', vencido: 'badge-danger', pago_incompleto: 'badge-info bg-orange-500/20 text-orange-400 border border-orange-500/30', en_deuda: 'badge-danger bg-red-500/20 text-red-400 border border-red-500/30' };
    const textMap = { al_dia: 'Al Día', por_vencer: 'Por Vencer', vencido: 'Vencida', pago_incompleto: 'Pago Incompleto', en_deuda: 'En Deuda' };
    return <span className={map[estado] || 'badge-info'}>{textMap[estado] || estado}</span>;
  };

  const columnsPagos = [
    { key: 'id', label: 'ID' },
    { key: 'socio_id', label: 'Socio', render: (r) => getSocioNombre(r.socio_id) },
    { key: 'monto', label: 'Monto', render: (r) => `$ ${Number(r.monto).toLocaleString('es-AR', { minimumFractionDigits: 2 })}` },
    { key: 'metodo_pago', label: 'Método', render: (r) => <span className="capitalize">{r.metodo_pago}</span> },
    { key: 'fecha_pago', label: 'Fecha', render: (r) => r.fecha_pago ? new Date(r.fecha_pago.includes('T') ? r.fecha_pago : r.fecha_pago + 'T00:00:00').toLocaleDateString('es-AR') : '-' },
    { key: 'estado', label: 'Estado', render: (r) => estadoBadge(r.estado) },
  ];

  const columnsPlanes = [
    { key: 'nombre', label: 'Nombre del Plan' },
    { key: 'meses', label: 'Duración (Meses)', render: (r) => `${r.meses} mes(es)` },
    { key: 'precio', label: 'Precio Total', render: (r) => `$ ${Number(r.precio).toLocaleString('es-AR', { minimumFractionDigits: 2 })}` },
  ];

  // Seguimiento de Cuotas unificado: ordenamos por fecha_vencimiento_actual ascendente
  const sortedCuotas = [...estadoCuotas]
    .sort((a, b) => {
      if (!a.fecha_vencimiento_actual) return 1;
      if (!b.fecha_vencimiento_actual) return -1;
      return new Date(a.fecha_vencimiento_actual.includes('T') ? a.fecha_vencimiento_actual : a.fecha_vencimiento_actual + 'T00:00:00') - new Date(b.fecha_vencimiento_actual.includes('T') ? b.fecha_vencimiento_actual : b.fecha_vencimiento_actual + 'T00:00:00');
    });

  const finalCuotas = sortedCuotas.filter(c => {
    const searchStr = `${c.nombre} ${c.apellido} ${c.dni}`.toLowerCase();
    const matchesSearch = searchStr.includes(cuotasSearch.toLowerCase());
    const matchesPlan = cuotasFiltroPlan ? (c.plan_nombre === cuotasFiltroPlan || (c.plan_id && c.plan_id.toString() === cuotasFiltroPlan)) : true;
    const matchesEstado = cuotasFiltroEstado ? c.estado_cuota === cuotasFiltroEstado : true;
    
    // Filter by dates
    let matchesFechaDesde = true;
    let matchesFechaHasta = true;
    if (c.fecha_vencimiento_actual) {
      const f_venc = c.fecha_vencimiento_actual.substring(0, 10);
      if (cuotasFechaDesde) matchesFechaDesde = f_venc >= cuotasFechaDesde;
      if (cuotasFechaHasta) matchesFechaHasta = f_venc <= cuotasFechaHasta;
    } else {
      if (cuotasFechaDesde || cuotasFechaHasta) {
        matchesFechaDesde = false;
        matchesFechaHasta = false;
      }
    }
    
    return matchesSearch && matchesPlan && matchesEstado && matchesFechaDesde && matchesFechaHasta;
  });

  const filteredSocios = socios.filter(s => 
    `${s.nombre} ${s.apellido} ${s.dni}`.toLowerCase().includes(socioSearch.toLowerCase())
  );

  // Helper para color de barra de progreso
  const getProgressColor = (pct) => {
    if (pct >= 100) return 'from-emerald-500 to-emerald-400';
    if (pct >= 50) return 'from-amber-500 to-yellow-400';
    return 'from-red-500 to-orange-400';
  };

  return (
    <>
      <div className="animate-fade-in flex flex-col min-h-[80vh]">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-100">Gestión Financiera</h1>
            <p className="text-gray-500 mt-1">Cuotas, seguimiento de vencimientos y planes del gimnasio</p>
          </div>
          {activeTab === 'registro_pagos' && (
            <button onClick={() => { setForm(emptyForm); setSocioInfo(null); setSocioSearch(''); setShowModal(true); }} className="btn-primary">+ Nuevo Pago</button>
          )}
          {activeTab === 'planes' && (
            <button onClick={() => { setPlanForm(emptyPlanForm); setShowPlanModal(true); }} className="btn-primary">+ Nuevo Plan</button>
          )}
        </div>

        {/* Tabs */}
        <div className="flex gap-4 border-b border-gray-700/50 mb-6">
          <button
            onClick={() => setActiveTab('seguimiento_cuotas')}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 ${
              activeTab === 'seguimiento_cuotas' ? 'border-primary-500 text-primary-400' : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            Seguimiento de Cuotas
          </button>
          <button
            onClick={() => setActiveTab('registro_pagos')}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 ${
              activeTab === 'registro_pagos' ? 'border-primary-500 text-primary-400' : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            Registro de Pagos
          </button>
          <button
            onClick={() => setActiveTab('planes')}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 ${
              activeTab === 'planes' ? 'border-primary-500 text-primary-400' : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            Planes y Tarifas
          </button>
        </div>

        <div className="flex-grow">
          {activeTab === 'seguimiento_cuotas' && (
            <div className="animate-fade-in">
              {/* Filtros Seguimiento Cuotas */}
              <div className="mb-6 flex flex-col gap-4">
                <div className="flex gap-2">
                  <input
                    type="text" placeholder="Buscar por nombre o DNI de socio..."
                    value={cuotasSearch} onChange={(e) => setCuotasSearch(e.target.value)}
                    className="input-field flex-grow"
                  />
                  <button
                    onClick={() => setShowCuotasFilters(!showCuotasFilters)}
                    className={`btn-secondary flex items-center gap-2 whitespace-nowrap transition-all ${showCuotasFilters ? 'bg-surface-700 text-primary-400 border-primary-500/50' : ''}`}
                  >
                    <SlidersHorizontal className="w-4 h-4" />
                    <span className="hidden sm:inline">Filtros</span>
                    {showCuotasFilters ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </button>
                </div>

                <div className={`grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 bg-surface-800 p-4 rounded-lg border border-gray-700/50 transition-all duration-300 overflow-hidden ${showCuotasFilters ? 'max-h-96 opacity-100' : 'max-h-0 opacity-0 py-0 border-transparent'}`}>
                  <div>
                    <label className="label text-xs">Plan</label>
                    <select
                      className="input-field"
                      value={cuotasFiltroPlan}
                      onChange={(e) => setCuotasFiltroPlan(e.target.value)}
                    >
                      <option value="">Todos los Planes</option>
                      {planes.map(p => (
                        <option key={p.id} value={p.nombre}>{p.nombre}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="label text-xs">Estado Cuota</label>
                    <select
                      className="input-field"
                      value={cuotasFiltroEstado}
                      onChange={(e) => setCuotasFiltroEstado(e.target.value)}
                    >
                      <option value="">Todos los Estados</option>
                      <option value="al_dia">Al Día</option>
                      <option value="por_vencer">Por Vencer</option>
                      <option value="vencido">Vencida</option>
                      <option value="pago_incompleto">Pago Incompleto</option>
                      <option value="en_deuda">En Deuda</option>
                    </select>
                  </div>
                  <div>
                    <label className="label text-xs">Vence Desde</label>
                    <input
                      type="date"
                      className="input-field"
                      value={cuotasFechaDesde}
                      onChange={(e) => setCuotasFechaDesde(e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="label text-xs">Vence Hasta</label>
                    <input
                      type="date"
                      className="input-field"
                      value={cuotasFechaHasta}
                      onChange={(e) => setCuotasFechaHasta(e.target.value)}
                    />
                  </div>

                  {(cuotasSearch || cuotasFiltroPlan || cuotasFiltroEstado || cuotasFechaDesde || cuotasFechaHasta) && (
                    <div className="col-span-1 sm:col-span-2 md:col-span-4 flex justify-end items-end">
                      <button
                        onClick={() => { setCuotasSearch(''); setCuotasFiltroPlan(''); setCuotasFiltroEstado(''); setCuotasFechaDesde(''); setCuotasFechaHasta(''); }}
                        className="text-red-400 hover:bg-red-500/10 px-4 py-2 rounded-lg border border-red-500/20 text-sm whitespace-nowrap transition-colors flex items-center gap-2"
                      >
                        <Trash2 className="w-4 h-4" /> Limpiar Filtros
                      </button>
                    </div>
                  )}
                </div>
              </div>

              {loading ? (
                <div className="flex justify-center py-12"><div className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" /></div>
              ) : finalCuotas.length === 0 ? (
                <div className="text-center py-12 text-gray-500">No se encontraron socios</div>
              ) : (
                <div className="card overflow-hidden p-0 border-gray-700/50">
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="bg-surface-900/50 border-b border-gray-700/50">
                          <th className="p-4 text-sm font-semibold text-gray-300">Socio</th>
                          <th className="p-4 text-sm font-semibold text-gray-300">DNI</th>
                          <th className="p-4 text-sm font-semibold text-gray-300">Plan</th>
                          <th className="p-4 text-sm font-semibold text-gray-300">Estado Cuota</th>
                          <th className="p-4 text-sm font-semibold text-gray-300">Vencimiento</th>
                          <th className="p-4 text-sm font-semibold text-gray-300 min-w-[260px]">Progreso de Pago</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-700/50">
                        {finalCuotas.map((c) => {
                          const pct = c.porcentaje_pagado || 0;
                          return (
                            <tr key={c.id} className="hover:bg-surface-700/30 transition-colors">
                              <td className="p-4 font-medium text-gray-200">{c.nombre} {c.apellido}</td>
                              <td className="p-4 text-gray-400">{c.dni}</td>
                              <td className="p-4 text-gray-300">{c.plan_nombre || <span className="text-gray-600 italic">Sin plan</span>}</td>
                              <td className="p-4">{badgeCuota(c.estado_cuota)}</td>
                              <td className="p-4 text-gray-400">
                                {c.fecha_vencimiento_actual ? new Date(c.fecha_vencimiento_actual.includes('T') ? c.fecha_vencimiento_actual : c.fecha_vencimiento_actual + 'T00:00:00').toLocaleDateString('es-AR') : '-'}
                              </td>
                              <td className="p-4">
                                {c.plan_precio > 0 ? (
                                  <div className="space-y-1">
                                    <div className="flex items-center gap-3">
                                      <div className="flex-1 bg-surface-700 rounded-full h-3 overflow-hidden">
                                        <div
                                          className={`bg-gradient-to-r ${getProgressColor(pct)} h-3 rounded-full transition-all duration-700 ease-out`}
                                          style={{ width: `${Math.min(pct, 100)}%` }}
                                        />
                                      </div>
                                      <span className={`text-sm font-bold min-w-[45px] text-right ${pct >= 100 ? 'text-emerald-400' : pct >= 50 ? 'text-amber-400' : 'text-red-400'}`}>
                                        {pct}%
                                      </span>
                                    </div>
                                    <div className="flex justify-between text-xs">
                                      <span className="text-gray-500">
                                        Pagado: <span className="text-gray-300">${Number(c.monto_pagado).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span>
                                      </span>
                                      {c.monto_faltante > 0 && (
                                        <span className="text-red-400 font-medium">
                                          Faltante: ${Number(c.monto_faltante).toLocaleString('es-AR', { minimumFractionDigits: 2 })}
                                        </span>
                                      )}
                                      {c.monto_faltante <= 0 && (
                                        <span className="text-emerald-400 font-medium flex items-center gap-1">Completo <Check className="w-3 h-3"/></span>
                                      )}
                                    </div>
                                  </div>
                                ) : (
                                  <span className="text-gray-600 text-sm italic">Sin plan asignado</span>
                                )}
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === 'registro_pagos' && (
            <div className="animate-fade-in">

              {/* ── Cuotas Pendientes Auto-generadas ── */}
              {cuotasPendientes.length > 0 && (
                <div className="mb-8">
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
                    <h2 className="text-lg font-semibold text-gray-200">Cuotas Pendientes de Cobro</h2>
                    <span className="bg-amber-500/20 text-amber-400 text-xs font-bold px-2.5 py-1 rounded-full">
                      {cuotasPendientes.length} socio{cuotasPendientes.length !== 1 ? 's' : ''}
                    </span>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                    {cuotasPendientes.map((cuota) => {
                      const pct = cuota.porcentaje_pagado || 0;
                      const esVencido = cuota.estado_cuota === 'vencido';
                      const esPorVencer = cuota.estado_cuota === 'por_vencer';
                      const esPagoIncompleto = cuota.estado_cuota === 'pago_incompleto';
                      const esEnDeuda = cuota.estado_cuota === 'en_deuda';
                      return (
                        <div
                          key={cuota.socio_id}
                          className={`relative overflow-hidden rounded-xl border p-4 transition-all hover:scale-[1.02] hover:shadow-lg ${
                            (esVencido || esEnDeuda)
                              ? 'bg-gradient-to-br from-red-950/40 to-surface-800 border-red-500/30'
                              : esPorVencer
                              ? 'bg-gradient-to-br from-amber-950/40 to-surface-800 border-amber-500/30'
                              : esPagoIncompleto
                              ? 'bg-gradient-to-br from-orange-950/40 to-surface-800 border-orange-500/30'
                              : 'bg-gradient-to-br from-surface-800 to-surface-900 border-gray-700/50'
                          }`}
                        >
                          {/* Estado badge */}
                          <div className="absolute top-3 right-3">
                            <span className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full ${
                              (esVencido || esEnDeuda) ? 'bg-red-500/20 text-red-400' : esPorVencer ? 'bg-amber-500/20 text-amber-400' : esPagoIncompleto ? 'bg-orange-500/20 text-orange-400' : 'bg-blue-500/20 text-blue-400'
                            }`}>
                              {esVencido ? <span className="flex items-center gap-1"><AlertTriangle className="w-3 h-3"/> Vencida</span> : esEnDeuda ? <span className="flex items-center gap-1"><AlertTriangle className="w-3 h-3"/> En Deuda</span> : esPorVencer ? <span className="flex items-center gap-1"><Clock className="w-3 h-3"/> Por Vencer</span> : esPagoIncompleto ? <span className="flex items-center gap-1"><Hourglass className="w-3 h-3"/> Pago Incompleto</span> : 'Pendiente'}
                            </span>
                          </div>

                          {/* Socio info */}
                          <div className="mb-3">
                            <h3 className="text-sm font-bold text-gray-100 truncate pr-20">{cuota.socio_nombre}</h3>
                            <p className="text-xs text-gray-500">DNI: {cuota.socio_dni} · {cuota.plan_nombre}</p>
                          </div>

                          {/* Progress bar */}
                          <div className="mb-3">
                            <div className="flex items-center gap-2 mb-1">
                              <div className="flex-1 bg-surface-700 rounded-full h-2 overflow-hidden">
                                <div
                                  className={`bg-gradient-to-r ${getProgressColor(pct)} h-2 rounded-full transition-all duration-700 ease-out`}
                                  style={{ width: `${Math.min(pct, 100)}%` }}
                                />
                              </div>
                              <span className={`text-xs font-bold min-w-[35px] text-right ${pct >= 100 ? 'text-emerald-400' : pct >= 50 ? 'text-amber-400' : 'text-red-400'}`}>
                                {pct}%
                              </span>
                            </div>
                            <div className="flex justify-between text-[11px]">
                              <span className="text-gray-500">Pagado: <span className="text-gray-300">${Number(cuota.monto_pagado).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span></span>
                              <span className="text-gray-500">de <span className="text-gray-300">${Number(cuota.plan_precio).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span></span>
                            </div>
                          </div>

                          {/* Monto faltante + Vencimiento */}
                          <div className="flex items-end justify-between mb-3">
                            <div>
                              <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-0.5">Monto a cobrar</p>
                              <p className={`text-xl font-black ${esVencido ? 'text-red-400' : 'text-amber-400'}`}>
                                ${Number(cuota.monto_faltante).toLocaleString('es-AR', { minimumFractionDigits: 2 })}
                              </p>
                            </div>
                            {cuota.fecha_vencimiento && (
                              <div className="text-right">
                                <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-0.5">Vencimiento</p>
                                <p className={`text-sm font-semibold ${esVencido ? 'text-red-400' : 'text-gray-300'}`}>
                                  {new Date(cuota.fecha_vencimiento.includes('T') ? cuota.fecha_vencimiento : cuota.fecha_vencimiento + 'T00:00:00').toLocaleDateString('es-AR')}
                                </p>
                              </div>
                            )}
                          </div>

                          {/* CTA button */}
                          <button
                            onClick={() => handleRegistrarDesde(cuota)}
                            className={`w-full py-2 rounded-lg text-sm font-semibold transition-all ${
                              esVencido
                                ? 'bg-red-500/20 hover:bg-red-500/30 text-red-300 border border-red-500/30'
                                : esPagoIncompleto
                                ? 'bg-orange-500/20 hover:bg-orange-500/30 text-orange-300 border border-orange-500/30'
                                : 'bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/30'
                            }`}
                          >
                            <span className="flex items-center justify-center gap-2"><CreditCard className="w-4 h-4"/> Registrar Pago</span>
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* ── Filtros + Historial de Pagos ── */}
              <div className="flex items-center gap-3 mb-4">
                <h2 className="text-lg font-semibold text-gray-200">Historial de Pagos</h2>
              </div>
              <div className="mb-6 flex flex-col gap-4">
                <div className="flex gap-2">
                  <input
                    type="text" placeholder="Buscar por nombre o DNI de socio..."
                    value={search} onChange={(e) => setSearch(e.target.value)}
                    className="input-field flex-grow"
                  />
                  <button
                    onClick={() => setShowFilters(!showFilters)}
                    className={`btn-secondary flex items-center gap-2 whitespace-nowrap transition-all ${showFilters ? 'bg-surface-700 text-primary-400 border-primary-500/50' : ''}`}
                  >
                    <SlidersHorizontal className="w-4 h-4" />
                    <span className="hidden sm:inline">Filtros</span>
                    {showFilters ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </button>
                </div>

                <div className={`grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4 bg-surface-800 p-4 rounded-lg border border-gray-700/50 transition-all duration-300 overflow-hidden ${showFilters ? 'max-h-96 opacity-100' : 'max-h-0 opacity-0 py-0 border-transparent'}`}>
                  <div>
                    <label className="label text-xs">Estado</label>
                    <select
                      className="input-field"
                      value={filtroEstado}
                      onChange={(e) => setFiltroEstado(e.target.value)}
                    >
                      <option value="">Todos los Estados</option>
                      <option value="pendiente">Pendiente</option>
                      <option value="confirmado">Confirmado</option>
                      <option value="parcial">Parcial</option>
                      <option value="rechazado">Rechazado</option>
                    </select>
                  </div>
                  <div>
                    <label className="label text-xs">Método de Pago</label>
                    <select
                      className="input-field"
                      value={filtroMetodo}
                      onChange={(e) => setFiltroMetodo(e.target.value)}
                    >
                      <option value="">Todos</option>
                      <option value="efectivo">Efectivo</option>
                      <option value="transferencia">Transferencia</option>
                      <option value="tarjeta">Tarjeta</option>
                    </select>
                  </div>
                  <div>
                    <label className="label text-xs">Fecha Desde</label>
                    <input
                      type="date"
                      className="input-field"
                      value={fechaDesde}
                      onChange={(e) => setFechaDesde(e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="label text-xs">Fecha Hasta</label>
                    <input
                      type="date"
                      className="input-field"
                      value={fechaHasta}
                      onChange={(e) => setFechaHasta(e.target.value)}
                    />
                  </div>

                  {(search || filtroEstado || filtroMetodo || fechaDesde || fechaHasta) && (
                    <div className="col-span-1 sm:col-span-2 md:col-span-4 flex justify-end">
                      <button
                        onClick={() => { setSearch(''); setFiltroEstado(''); setFiltroMetodo(''); setFechaDesde(''); setFechaHasta(''); }}
                        className="text-red-400 hover:bg-red-500/10 px-4 py-2 rounded-lg border border-red-500/20 text-sm whitespace-nowrap transition-colors flex items-center gap-2"
                      >
                        <Trash2 className="w-4 h-4" /> Limpiar Filtros
                      </button>
                    </div>
                  )}
                </div>
              </div>
              <DataTable
                columns={columnsPagos} data={pagos} loading={loading}
                emptyMsg="No se encontraron pagos"
                actions={(row) => (
                  <>
                    {row.observaciones && (
                      <button onClick={() => setShowObsModal(row)} className="text-sky-400 hover:text-sky-300 text-sm font-medium flex items-center gap-1" title="Ver observación"><FileText className="w-4 h-4"/> Obs.</button>
                    )}
                    {(row.estado === 'pendiente' || row.estado === 'parcial') && (
                      <>
                        <button onClick={() => cambiarEstado(row.id, 'confirmado')} className="text-emerald-400 hover:text-emerald-300 text-sm font-medium">Confirmar</button>
                        <button onClick={() => cambiarEstado(row.id, 'rechazado')} className="text-red-400 hover:text-red-300 text-sm font-medium">Rechazar</button>
                      </>
                    )}
                  </>
                )}
              />
            </div>
          )}

          {activeTab === 'planes' && (
            <div className="animate-fade-in">
              <DataTable
                columns={columnsPlanes} data={planes} loading={loading}
                emptyMsg="No hay planes configurados"
                actions={(row) => (
                  <button onClick={() => deletePlan(row.id)} className="text-red-400 hover:text-red-300 text-sm font-medium">Eliminar</button>
                )}
              />
            </div>
          )}
        </div>

      </div>

      {/* Modal Nuevo Pago */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-2xl p-6 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-2xl font-semibold text-gray-100 mb-6">Registrar Pago</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 gap-4 relative">
                <div>
                  <label className="label">Buscar y Seleccionar Socio</label>
                  <input 
                    type="text" 
                    className="input-field w-full" 
                    placeholder="Escriba nombre, apellido o DNI para buscar..."
                    value={socioSearch}
                    onChange={(e) => {
                      setSocioSearch(e.target.value);
                      if (!showSocioDropdown) setShowSocioDropdown(true);
                      if (e.target.value === '') {
                        handleSocioSelection('');
                      }
                    }}
                    onFocus={() => setShowSocioDropdown(true)}
                    onBlur={() => setTimeout(() => setShowSocioDropdown(false), 200)}
                  />
                  {showSocioDropdown && (
                    <div className="absolute z-[110] w-full mt-1 bg-surface-800 border border-gray-700/50 rounded-lg shadow-xl max-h-60 overflow-y-auto">
                      {filteredSocios.length > 0 ? filteredSocios.map(s => (
                        <div 
                          key={s.id} 
                          className={`px-4 py-2.5 hover:bg-surface-700 cursor-pointer transition-colors flex justify-between items-center ${form.socio_id == s.id ? 'bg-primary-500/10 border-l-2 border-primary-500' : ''}`}
                          onClick={() => {
                            handleSocioSelection(s.id);
                            setSocioSearch(`${s.nombre} ${s.apellido} — DNI ${s.dni}`);
                            setShowSocioDropdown(false);
                          }}
                        >
                          <span className="text-gray-200 font-medium">{s.nombre} {s.apellido}</span>
                          <span className="text-gray-500 text-xs">DNI: {s.dni}</span>
                        </div>
                      )) : (
                        <div className="px-4 py-3 text-sm text-gray-500 text-center">No se encontraron socios</div>
                      )}
                    </div>
                  )}
                </div>
              </div>

              {/* Info del socio seleccionado */}
              {socioInfo && socioInfo.plan_precio > 0 && (
                <div className="bg-surface-800/60 border border-gray-700/50 rounded-lg p-3 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-gray-200 flex items-center gap-2"><ClipboardList className="w-4 h-4"/> {socioInfo.plan_nombre}</span>
                    <span className="text-xs text-gray-400">
                      Precio plan: <span className="text-primary-400 font-semibold">${Number(socioInfo.plan_precio).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span>
                    </span>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="flex-1 bg-surface-700 rounded-full h-2 overflow-hidden">
                      <div
                        className={`bg-gradient-to-r ${getProgressColor(socioInfo.porcentaje_pagado)} h-2 rounded-full transition-all duration-500`}
                        style={{ width: `${Math.min(socioInfo.porcentaje_pagado, 100)}%` }}
                      />
                    </div>
                    <span className={`text-xs font-bold ${socioInfo.porcentaje_pagado >= 100 ? 'text-emerald-400' : 'text-amber-400'}`}>
                      {socioInfo.porcentaje_pagado}%
                    </span>
                  </div>
                  <div className="flex justify-between text-xs">
                    <span className="text-gray-500">Pagado: <span className="text-gray-300">${Number(socioInfo.monto_pagado).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span></span>
                    {socioInfo.monto_faltante > 0 ? (
                      <span className="text-orange-400">Faltante: ${Number(socioInfo.monto_faltante).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span>
                    ) : (
                      <span className="text-emerald-400 flex items-center gap-1"><Check className="w-3 h-3"/> Cuota completa (nuevo periodo)</span>
                    )}
                  </div>
                </div>
              )}

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Monto ($)</label>
                  <input type="number" step="0.01" className="input-field" value={form.monto} onChange={(e) => setForm({ ...form, monto: e.target.value })} required />
                </div>
                <div>
                  <label className="label">Método de Pago</label>
                  <select className="input-field" value={form.metodo_pago} onChange={(e) => setForm({ ...form, metodo_pago: e.target.value })}>
                    <option value="efectivo">Efectivo</option>
                    <option value="transferencia">Transferencia</option>
                    <option value="tarjeta">Tarjeta</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="label flex items-center gap-2">Fecha de Vencimiento {fechaVencLocked && <span className="text-xs text-amber-400 ml-1 flex items-center gap-1"><Lock className="w-3 h-3"/> Cuota en curso</span>}</label>
                <input
                  type="date"
                  className={`input-field ${fechaVencLocked ? 'opacity-60 cursor-not-allowed' : ''}`}
                  value={form.fecha_vencimiento}
                  onChange={(e) => setForm({ ...form, fecha_vencimiento: e.target.value })}
                  disabled={fechaVencLocked}
                  required
                />
              </div>
              <div>
                <label className="label">Observaciones</label>
                <textarea className="input-field" rows="2" placeholder="Opcional — notas sobre este pago..." value={form.observaciones} onChange={(e) => setForm({ ...form, observaciones: e.target.value })} />
              </div>
              <div className="flex justify-end gap-3 pt-4">
                <button type="button" onClick={() => { setShowModal(false); setSocioInfo(null); setFechaVencLocked(false); setSocioSearch(''); }} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">Registrar Pago</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal Observaciones */}
      {showObsModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-md p-5 animate-fade-in">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold text-gray-100 flex items-center gap-2"><FileText className="w-5 h-5"/> Observación del Pago #{showObsModal.id}</h2>
              <button onClick={() => setShowObsModal(null)} className="text-gray-400 hover:text-white text-xl">&times;</button>
            </div>
            <div className="bg-surface-800 border border-gray-700/50 rounded-lg p-4 mb-2">
              <div className="flex justify-between text-sm text-gray-400 mb-2">
                <span>Socio: <span className="text-gray-200">{getSocioNombre(showObsModal.socio_id)}</span></span>
                <span>Monto: <span className="text-primary-400 font-semibold">${Number(showObsModal.monto).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span></span>
              </div>
              <p className="text-gray-200 whitespace-pre-wrap">{showObsModal.observaciones}</p>
            </div>
            <div className="flex justify-end pt-2">
              <button onClick={() => setShowObsModal(null)} className="btn-secondary">Cerrar</button>
            </div>
          </div>
        </div>
      )}

      {/* Modal Planes */}
      {showPlanModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-sm p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">Configurar Plan de Cuotas</h2>
            <form onSubmit={handlePlanSubmit} className="space-y-3">
              <div>
                <label className="label">Nombre del Plan</label>
                <input type="text" placeholder="Ej: Pase Mensual, Trimestral" className="input-field" value={planForm.nombre} onChange={(e) => setPlanForm({ ...planForm, nombre: e.target.value })} required />
              </div>
              <div>
                <label className="label">Duración (Meses)</label>
                <input type="number" min="1" className="input-field" value={planForm.meses} onChange={(e) => setPlanForm({ ...planForm, meses: e.target.value })} required />
              </div>
              <div>
                <label className="label">Precio Total ($)</label>
                <input type="number" step="0.01" className="input-field" value={planForm.precio} onChange={(e) => setPlanForm({ ...planForm, precio: e.target.value })} required />
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setShowPlanModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">Guardar Plan</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
