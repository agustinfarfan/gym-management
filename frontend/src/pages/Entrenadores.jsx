import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';

const emptyForm = { nombre: '', apellido: '', email: '', password: '', telefono: '', dni: '', rol: 'entrenador', activo: true };

export default function Entrenadores() {
  const [admins, setAdmins] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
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
          <h1 className="text-3xl font-bold text-gray-100">Entrenadores</h1>
          <p className="text-gray-500 mt-1">Gestión de administradores y entrenadores</p>
        </div>
        {isAdmin && <button onClick={openCreate} className="btn-primary">+ Nuevo Entrenador</button>}
      </div>

      <DataTable
        columns={columns} data={admins} loading={loading}
        emptyMsg="No se encontraron entrenadores"
        actions={isAdmin ? ((row) => (
          <>
            <button onClick={() => openEdit(row)} className="text-primary-400 hover:text-primary-300 text-sm font-medium">Editar</button>
            <button onClick={() => handleDelete(row.id)} className="text-red-400 hover:text-red-300 text-sm font-medium">Baja</button>
          </>
        )) : null}
      />

      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">
              {editing ? 'Editar Entrenador' : 'Nuevo Entrenador'}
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
