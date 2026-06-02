import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';

const emptyForm = { nombre: '', apellido: '', email: '', password: '', telefono: '', dni: '', rol: 'entrenador', activo: true, legajo: '', especialidades: '' };

export default function Entrenadores() {
  const [admins, setAdmins] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [profileAdmin, setProfileAdmin] = useState(null);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);

  const isAdmin = (() => {
    const token = localStorage.getItem('token');
    if (!token) return false;
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      return payload.rol === 'admin';
    } catch { return false; }
  })();

  const fetchAdmins = async () => {
    setLoading(true);
    try {
      const res = await api.get('/admin/');
      setAdmins(res.data);
    } catch { /* handle */ }
    setLoading(false);
  };

  useEffect(() => { fetchAdmins(); }, []);

  const openCreate = () => { setEditing(null); setForm(emptyForm); setShowModal(true); };
  const openEdit = (a) => {
    setEditing(a);
    setForm({
      nombre: a.nombre, apellido: a.apellido, email: a.email, password: '',
      telefono: a.telefono || '', dni: a.dni || '', rol: a.rol, activo: a.activo !== false,
      legajo: a.legajo || '', especialidades: a.especialidades || '',
    });
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editing) {
        const { password, ...payload } = form;
        await api.put(`/admin/${editing.id}`, payload);
      } else {
        await api.post('/admin/', form);
      }
      setShowModal(false);
      fetchAdmins();
    } catch { /* handle */ }
  };

  const handleDelete = async (id) => {
    if (!confirm('¿Dar de baja a este entrenador?')) return;
    await api.delete(`/admin/${id}`);
    fetchAdmins();
  };

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'nombre', label: 'Nombre', render: (r) => `${r.nombre} ${r.apellido}` },
    { key: 'email', label: 'Email' },
    { key: 'dni', label: 'DNI' },
    { key: 'legajo', label: 'Legajo' },
    { key: 'especialidades', label: 'Especialidades', render: (r) => (r.especialidades && r.especialidades.length > 20 ? r.especialidades.substring(0, 20) + '...' : r.especialidades) },
    { key: 'rol', label: 'Rol', render: (r) => (
      <span className={r.rol === 'admin' ? 'badge-info' : 'badge-success'}>{r.rol}</span>
    )},
    { key: 'activo', label: 'Estado', render: (r) => (
      <span className={r.activo ? 'badge-success' : 'badge-danger'}>{r.activo ? 'Activo' : 'Inactivo'}</span>
    )},
  ];

  return (
    <>
      <div className="animate-fade-in">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">Profesores / Staff</h1>
          <p className="text-gray-500 mt-1">Gestión de profesores, entrenadores y administradores</p>
        </div>
        {isAdmin && <button onClick={openCreate} className="btn-primary">+ Nuevo Miembro</button>}
      </div>

      <DataTable
        columns={columns} data={admins} loading={loading}
        emptyMsg="No se encontraron entrenadores"
        actions={(row) => (
          <button onClick={() => setProfileAdmin(row)} className="btn-secondary py-1 px-3 text-sm">Ver Detalle</button>
        )}
      />

      </div>

      {/* Profile Modal */}
      {profileAdmin && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-2xl p-6 animate-fade-in max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="text-2xl font-bold text-gray-100">
                  Detalle de Miembro: {profileAdmin.nombre} {profileAdmin.apellido}
                </h2>
                <div className="flex items-center gap-3 mt-2">
                  <span className="text-gray-400 text-sm">ID: {profileAdmin.id}</span>
                  <span className={profileAdmin.activo ? 'badge-success' : 'badge-danger'}>{profileAdmin.activo ? 'Activo' : 'Inactivo'}</span>
                  <span className={profileAdmin.rol === 'admin' ? 'badge-info' : 'badge-success'}>{profileAdmin.rol}</span>
                </div>
              </div>
              <button onClick={() => setProfileAdmin(null)} className="text-gray-400 hover:text-white">&times;</button>
            </div>
            
            {/* Datos del Miembro */}
            <div className="bg-surface-800/80 border border-gray-700/50 rounded-lg p-5 mb-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold text-gray-200">Información Personal y Profesional</h3>
                {isAdmin && (
                  <div className="flex gap-2">
                    <button onClick={() => { setProfileAdmin(null); openEdit(profileAdmin); }} className="btn-secondary py-1 px-3 text-sm flex items-center gap-1">✏️ Editar</button>
                    <button onClick={() => { setProfileAdmin(null); handleDelete(profileAdmin.id); }} className="bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20 py-1 px-3 rounded text-sm transition-colors flex items-center gap-1">🗑️ Baja</button>
                  </div>
                )}
              </div>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div><span className="text-gray-500 block mb-0.5">DNI</span> <span className="text-gray-200">{profileAdmin.dni || '-'}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Email</span> <span className="text-gray-200">{profileAdmin.email || '-'}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Teléfono</span> <span className="text-gray-200">{profileAdmin.telefono || '-'}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Legajo</span> <span className="text-gray-200">{profileAdmin.legajo || '-'}</span></div>
                <div className="col-span-2"><span className="text-gray-500 block mb-0.5">Especialidades</span> <span className="text-gray-200">{profileAdmin.especialidades || '-'}</span></div>
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button onClick={() => setProfileAdmin(null)} className="btn-secondary">Cerrar</button>
            </div>
          </div>
        </div>
      )}

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">
              {editing ? 'Editar Miembro del Staff' : 'Nuevo Miembro del Staff'}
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
              <div>
                <label className="label">Email</label>
                <input type="email" className="input-field" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
              </div>
              {!editing && (
                <div>
                  <label className="label">Contraseña</label>
                  <input type="password" className="input-field" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
                </div>
              )}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">DNI</label>
                  <input className="input-field" value={form.dni} onChange={(e) => setForm({ ...form, dni: e.target.value })} />
                </div>
                <div>
                  <label className="label">Teléfono</label>
                  <input className="input-field" value={form.telefono} onChange={(e) => setForm({ ...form, telefono: e.target.value })} />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Legajo</label>
                  <input className="input-field" value={form.legajo} onChange={(e) => setForm({ ...form, legajo: e.target.value })} placeholder="Ej: PROF-001" />
                </div>
                <div>
                  <label className="label">Especialidades</label>
                  <input className="input-field" value={form.especialidades} onChange={(e) => setForm({ ...form, especialidades: e.target.value })} placeholder="Ej: Musculación, Yoga" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Rol</label>
                  <select className="input-field" value={form.rol} onChange={(e) => setForm({ ...form, rol: e.target.value })}>
                    <option value="entrenador">Entrenador</option>
                    <option value="admin">Administrador</option>
                  </select>
                </div>
                <div>
                  <label className="label">Estado</label>
                  <select className="input-field" value={form.activo ? 'true' : 'false'} onChange={(e) => setForm({ ...form, activo: e.target.value === 'true' })}>
                    <option value="true">Activo</option>
                    <option value="false">Inactivo</option>
                  </select>
                </div>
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
