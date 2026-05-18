import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';

const estadoBadge = (estado) => {
  const map = { pendiente: 'badge-warning', confirmado: 'badge-success', rechazado: 'badge-danger' };
  return <span className={map[estado] || 'badge-info'}>{estado}</span>;
};

const emptyForm = { socio_id: '', plan_id: '', monto: '', metodo_pago: 'efectivo', fecha_vencimiento: '', observaciones: '' };
const emptyPlanForm = { nombre: '', meses: 1, precio: '' };

export default function Pagos() {
  const [activeTab, setActiveTab] = useState('seguimiento_cuotas');
  
  const [pagos, setPagos] = useState([]);
  const [socios, setSocios] = useState([]);
  const [estadoCuotas, setEstadoCuotas] = useState([]);
  const [planes, setPlanes] = useState([]);
  
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showPlanModal, setShowPlanModal] = useState(false);
  
  const [form, setForm] = useState(emptyForm);
  const [planForm, setPlanForm] = useState(emptyPlanForm);
  const [filtroEstado, setFiltroEstado] = useState('');

  const fetchPagos = async () => {
    setLoading(true);
    try {
      const params = filtroEstado ? { estado: filtroEstado } : {};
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

  useEffect(() => {
    fetchPlanes();
    fetchSocios();
    fetchEstadoCuotas();
  }, []);

  useEffect(() => {
    if (activeTab === 'registro_pagos') {
      fetchPagos();
    } else if (activeTab === 'seguimiento_cuotas') {
      fetchEstadoCuotas();
    } else if (activeTab === 'planes') {
      fetchPlanes();
    }
  }, [activeTab, filtroEstado]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = { ...form, socio_id: Number(form.socio_id), monto: Number(form.monto) };
    delete payload.plan_id; // Not sent to API directly
    if (!payload.fecha_vencimiento) delete payload.fecha_vencimiento;
    if (!payload.observaciones) delete payload.observaciones;
    try {
      await api.post('/pagos/', payload);
      setShowModal(false);
      setForm(emptyForm);
      if (activeTab === 'registro_pagos') fetchPagos();
      fetchEstadoCuotas(); // Update statuses
    } catch { /* handle */ }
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
  };

  const getSocioNombre = (socioId) => {
    const s = socios.find((s) => s.id === socioId);
    return s ? `${s.nombre} ${s.apellido}` : `#${socioId}`;
  };

  const badgeCuota = (estado) => {
    const map = { al_dia: 'badge-success', por_vencer: 'badge-warning', vencido: 'badge-danger' };
    const textMap = { al_dia: 'Al Día', por_vencer: 'Por Vencer', vencido: 'En Deuda' };
    return <span className={map[estado] || 'badge-info'}>{textMap[estado] || estado}</span>;
  };

  const handlePlanSelection = (planId) => {
    if (!planId) {
      setForm({ ...form, plan_id: '', monto: '' });
      return;
    }
    const plan = planes.find(p => p.id === Number(planId));
    if (!plan) return;

    let newFechaVenc = '';
    if (form.socio_id) {
      const s = estadoCuotas.find(c => c.id === Number(form.socio_id));
      if (s && s.fecha_vencimiento_actual) {
        const d = new Date(s.fecha_vencimiento_actual);
        // Sumar meses al vencimiento actual
        d.setMonth(d.getMonth() + plan.meses);
        newFechaVenc = d.toISOString().split('T')[0];
      } else {
        const d = new Date();
        d.setMonth(d.getMonth() + plan.meses);
        newFechaVenc = d.toISOString().split('T')[0];
      }
    }

    setForm({
      ...form,
      plan_id: planId,
      monto: plan.precio,
      fecha_vencimiento: newFechaVenc || form.fecha_vencimiento
    });
  };

  const columnsPagos = [
    { key: 'id', label: 'ID' },
    { key: 'socio_id', label: 'Socio', render: (r) => getSocioNombre(r.socio_id) },
    { key: 'monto', label: 'Monto', render: (r) => `$ ${Number(r.monto).toLocaleString('es-AR', { minimumFractionDigits: 2 })}` },
    { key: 'metodo_pago', label: 'Método', render: (r) => <span className="capitalize">{r.metodo_pago}</span> },
    { key: 'fecha_pago', label: 'Fecha', render: (r) => r.fecha_pago ? new Date(r.fecha_pago).toLocaleDateString('es-AR') : '-' },
    { key: 'estado', label: 'Estado', render: (r) => estadoBadge(r.estado) },
  ];

  const columnsEstadoCuotas = [
    { key: 'nombre', label: 'Socio', render: (r) => `${r.nombre} ${r.apellido}` },
    { key: 'dni', label: 'DNI' },
    { key: 'estado_socio', label: 'Estado Socio', render: (r) => <span className={r.estado_socio === 'activo' ? 'badge-success' : 'badge-danger'}>{r.estado_socio}</span> },
    { key: 'estado_cuota', label: 'Estado Cuota', render: (r) => badgeCuota(r.estado_cuota) },
    { key: 'fecha_vencimiento_actual', label: 'Vencimiento', render: (r) => r.fecha_vencimiento_actual ? new Date(r.fecha_vencimiento_actual).toLocaleDateString('es-AR') : '-' },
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
      return new Date(a.fecha_vencimiento_actual) - new Date(b.fecha_vencimiento_actual);
    });

  return (
    <>
      <div className="animate-fade-in flex flex-col min-h-[80vh]">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-100">Gestión Financiera</h1>
            <p className="text-gray-500 mt-1">Cuotas, seguimiento de vencimientos y planes del gimnasio</p>
          </div>
          {activeTab === 'registro_pagos' && (
            <button onClick={() => { setForm(emptyForm); setShowModal(true); }} className="btn-primary">+ Nuevo Pago</button>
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
              <DataTable
                columns={columnsEstadoCuotas} data={sortedCuotas} loading={loading}
                emptyMsg="No se encontraron socios"
              />
            </div>
          )}

          {activeTab === 'registro_pagos' && (
            <div className="animate-fade-in">
              <div className="flex gap-3 mb-6">
                {['', 'pendiente', 'confirmado', 'rechazado'].map((e) => (
                  <button
                    key={e} onClick={() => setFiltroEstado(e)}
                    className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
                      filtroEstado === e ? 'bg-primary-600 text-white' : 'bg-surface-700 text-gray-400 hover:text-gray-200'
                    }`}
                  >
                    {e || 'Todos'}
                  </button>
                ))}
              </div>
              <DataTable
                columns={columnsPagos} data={pagos} loading={loading}
                emptyMsg="No se encontraron pagos"
                actions={(row) => (
                  <>
                    {row.estado === 'pendiente' && (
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

      {/* Modal Pagos */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">Registrar Pago</h2>
            <form onSubmit={handleSubmit} className="space-y-3">
              <div>
                <label className="label">Socio</label>
                <select className="input-field" value={form.socio_id} onChange={(e) => setForm({ ...form, socio_id: e.target.value })} required>
                  <option value="">Seleccionar socio...</option>
                  {socios.map((s) => <option key={s.id} value={s.id}>{s.nombre} {s.apellido} — DNI {s.dni}</option>)}
                </select>
              </div>
              {form.socio_id && planes.length > 0 && (
                <div>
                  <label className="label">Asignar Plan (Auto-calcula Fecha y Monto)</label>
                  <select className="input-field" value={form.plan_id} onChange={(e) => handlePlanSelection(e.target.value)}>
                    <option value="">Ingreso manual (sin plan)...</option>
                    {planes.map((p) => <option key={p.id} value={p.id}>{p.nombre} — {p.meses} mes(es)</option>)}
                  </select>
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
                <label className="label">Fecha de Vencimiento (Proyectada)</label>
                <input type="date" className="input-field" value={form.fecha_vencimiento} onChange={(e) => setForm({ ...form, fecha_vencimiento: e.target.value })} required />
              </div>
              <div>
                <label className="label">Observaciones</label>
                <textarea className="input-field" rows="2" value={form.observaciones} onChange={(e) => setForm({ ...form, observaciones: e.target.value })} />
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">Registrar Pago</button>
              </div>
            </form>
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

