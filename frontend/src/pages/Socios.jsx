import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';

const estadoBadge = (estado) => {
  const map = { activo: 'badge-success', inactivo: 'badge-danger', suspendido: 'badge-warning' };
  return <span className={map[estado] || 'badge-info'}>{estado}</span>;
};

const emptyForm = { nombre: '', apellido: '', email: '', telefono: '', dni: '', fecha_nacimiento: '', fecha_inicio: '', sucursal_id: '', estado: 'activo' };

export default function Socios() {
  const [socios, setSocios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [search, setSearch] = useState('');

  const fetchSocios = async () => {
    setLoading(true);
    try {
      const params = search ? { search } : {};
      const res = await api.get('/socios/', { params });
      setSocios(res.data);
    } catch { /* handle */ }
    setLoading(false);
  };

  useEffect(() => { fetchSocios(); }, [search]);

  const openCreate = () => { setEditing(null); setForm(emptyForm); setShowModal(true); };
  const openEdit = (socio) => {
    setEditing(socio);
    setForm({
      nombre: socio.nombre, apellido: socio.apellido, email: socio.email,
      telefono: socio.telefono || '', dni: socio.dni,
      fecha_nacimiento: socio.fecha_nacimiento || '', 
      fecha_inicio: socio.fecha_inicio || '',
      sucursal_id: socio.sucursal_id || '',
      estado: socio.estado || 'activo'
    });
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = { ...form, sucursal_id: form.sucursal_id ? Number(form.sucursal_id) : null };
    if (!payload.fecha_nacimiento) delete payload.fecha_nacimiento;
    if (!payload.fecha_inicio) delete payload.fecha_inicio;
    try {
      if (editing) {
        await api.put(`/socios/${editing.id}`, payload);
      } else {
        await api.post('/socios/', payload);
      }
      setShowModal(false);
      fetchSocios();
    } catch { /* handle */ }
  };

  const handleDelete = async (id) => {
    if (!confirm('¿Dar de baja a este socio?')) return;
    await api.delete(`/socios/${id}`);
    fetchSocios();
  };

  const [profileSocio, setProfileSocio] = useState(null);
  const [socioPagos, setSocioPagos] = useState([]);
  const [loadingPagos, setLoadingPagos] = useState(false);
  const [allPagosLoaded, setAllPagosLoaded] = useState(false);

  const openProfile = async (socio) => {
    setProfileSocio(socio);
    setSocioPagos([]);
    setAllPagosLoaded(false);
    setLoadingPagos(true);
    try {
      const res = await api.get(`/pagos/?socio_id=${socio.id}&limit=10`);
      setSocioPagos(res.data);
      if (res.data.length < 10) setAllPagosLoaded(true);
    } catch { /* handle */ }
    setLoadingPagos(false);
  };

  const loadAllPagos = async () => {
    setLoadingPagos(true);
    try {
      const res = await api.get(`/pagos/?socio_id=${profileSocio.id}&limit=1000`);
      setSocioPagos(res.data);
      setAllPagosLoaded(true);
    } catch { /* handle */ }
    setLoadingPagos(false);
  };

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'nombre', label: 'Nombre', render: (r) => `${r.nombre} ${r.apellido}` },
    { key: 'dni', label: 'DNI' },
    { key: 'email', label: 'Email' },
    { key: 'telefono', label: 'Teléfono' },
    { key: 'estado', label: 'Estado', render: (r) => estadoBadge(r.estado) },
  ];

  return (
    <>
      <div className="animate-fade-in">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">Socios</h1>
          <p className="text-gray-500 mt-1">Gestión de socios del gimnasio</p>
        </div>
        <button onClick={openCreate} className="btn-primary">+ Nuevo Socio</button>
      </div>

      {/* Search */}
      <div className="mb-6">
        <input
          type="text" placeholder="Buscar por nombre, DNI o email..."
          value={search} onChange={(e) => setSearch(e.target.value)}
          className="input-field max-w-md"
        />
      </div>

      <DataTable
        columns={columns} data={socios} loading={loading}
        emptyMsg="No se encontraron socios"
        actions={(row) => (
          <>
            <button onClick={() => openProfile(row)} className="text-blue-400 hover:text-blue-300 text-sm font-medium">Ver Historial</button>
            <button onClick={() => openEdit(row)} className="text-primary-400 hover:text-primary-300 text-sm font-medium">Editar</button>
            <button onClick={() => handleDelete(row.id)} className="text-red-400 hover:text-red-300 text-sm font-medium">Baja</button>
          </>
        )}
      />

      </div>

      {/* Profile Modal */}
      {profileSocio && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-2xl p-6 animate-fade-in max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-gray-100">
                Historial de: {profileSocio.nombre} {profileSocio.apellido}
              </h2>
              <button onClick={() => setProfileSocio(null)} className="text-gray-400 hover:text-white">&times;</button>
            </div>
            
            <div className="mb-4">
              <h3 className="text-lg font-semibold text-gray-200 mb-2">Pagos Realizados</h3>
              {loadingPagos && socioPagos.length === 0 ? (
                <p className="text-gray-400">Cargando pagos...</p>
              ) : socioPagos.length === 0 ? (
                <p className="text-gray-500 italic">No hay pagos registrados para este socio.</p>
              ) : (
                <div className="space-y-3">
                  {socioPagos.map(p => (
                    <div key={p.id} className="flex justify-between items-center bg-surface-800 p-3 rounded border border-gray-700/50">
                      <div>
                        <p className="text-gray-200 font-medium">${p.monto}</p>
                        <p className="text-sm text-gray-400">{new Date(p.fecha_pago.includes('T') ? p.fecha_pago : p.fecha_pago + 'T00:00:00').toLocaleDateString()}</p>
                      </div>
                      <div>
                        <span className={`px-2 py-1 text-xs rounded-full ${p.estado === 'confirmado' ? 'bg-green-500/20 text-green-400' : p.estado === 'rechazado' ? 'bg-red-500/20 text-red-400' : 'bg-yellow-500/20 text-yellow-400'}`}>
                          {p.estado}
                        </span>
                      </div>
                    </div>
                  ))}
                  {!allPagosLoaded && (
                    <button 
                      onClick={loadAllPagos} 
                      disabled={loadingPagos}
                      className="w-full mt-4 py-2 text-sm text-primary-400 hover:text-primary-300 bg-surface-800 hover:bg-surface-700 rounded border border-primary-500/30 transition-colors"
                    >
                      {loadingPagos ? 'Cargando...' : 'Ver todos los pagos'}
                    </button>
                  )}
                </div>
              )}
            </div>

            <div className="flex justify-end pt-4">
              <button onClick={() => setProfileSocio(null)} className="btn-secondary">Cerrar</button>
            </div>
          </div>
        </div>
      )}

      {/* Edit Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">
              {editing ? 'Editar Socio' : 'Nuevo Socio'}
            </h2>
            <form onSubmit={handleSubmit} className="space-y-3">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Nombre</label>
                  <input className="input-field" value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} required />
                </div>
                <div>
                  <label className="label">Apellido</label>
                  <input className="input-field" value={form.apellido} onChange={(e) => setForm({ ...form, apellido: e.target.value })} required />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">DNI</label>
                  <input className="input-field" value={form.dni} onChange={(e) => setForm({ ...form, dni: e.target.value })} required disabled={!!editing} />
                </div>
                <div>
                  <label className="label">Teléfono</label>
                  <input className="input-field" value={form.telefono} onChange={(e) => setForm({ ...form, telefono: e.target.value })} />
                </div>
              </div>
              <div>
                <label className="label">Email</label>
                <input type="email" className="input-field" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Fecha de Nacimiento</label>
                  <input type="date" className="input-field" value={form.fecha_nacimiento} onChange={(e) => setForm({ ...form, fecha_nacimiento: e.target.value })} />
                </div>
                <div>
                  <label className="label">Fecha Inicio (Cuota)</label>
                  <input type="date" className="input-field" value={form.fecha_inicio} onChange={(e) => setForm({ ...form, fecha_inicio: e.target.value })} />
                </div>
              </div>
              <div>
                <label className="label">Estado</label>
                <select className="input-field" value={form.estado} onChange={(e) => setForm({ ...form, estado: e.target.value })}>
                  <option value="activo">Activo</option>
                  <option value="inactivo">Inactivo</option>
                  <option value="suspendido">Suspendido</option>
                </select>
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">{editing ? 'Guardar' : 'Crear'}</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
