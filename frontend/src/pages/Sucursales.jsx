import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';
import { Pencil, Trash2, SlidersHorizontal, ChevronDown, ChevronUp } from 'lucide-react';

const emptyForm = { nombre: '', direccion: '', telefono: '', activo: true };

export default function Sucursales() {
  const [sucursales, setSucursales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [activoFilter, setActivoFilter] = useState('');
  const [showFilters, setShowFilters] = useState(false);

  const isAdmin = (() => {
    const token = localStorage.getItem('token');
    if (!token) return false;
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      return payload.rol === 'admin';
    } catch { return false; }
  })();

  const fetchSucursales = async () => {
    setLoading(true);
    try {
      const params = {};
      if (search) params.search = search;
      if (activoFilter !== '') params.activo = activoFilter === 'true';
      const res = await api.get('/sucursales/', { params });
      setSucursales(res.data);
    } catch { /* handle silently */ }
    setLoading(false);
  };

  useEffect(() => { fetchSucursales(); }, [search, activoFilter]);

  const openCreate = () => {
    setEditing(null);
    setForm(emptyForm);
    setError('');
    setShowModal(true);
  };

  const openEdit = (s) => {
    setEditing(s);
    setForm({
      nombre: s.nombre,
      direccion: s.direccion || '',
      telefono: s.telefono || '',
      activo: s.activo !== false,
    });
    setError('');
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const payload = { ...form };
      if (editing) {
        await api.put(`/sucursales/${editing.id}`, payload);
      } else {
        await api.post('/sucursales/', payload);
      }
      setShowModal(false);
      fetchSucursales();
    } catch (err) {
      setError(err.response?.data?.detail || 'Error al guardar la sucursal');
    }
  };

  const handleBaja = async (id) => {
    if (!confirm('¿Dar de baja esta sucursal? Quedará marcada como inactiva.')) return;
    try {
      await api.delete(`/sucursales/${id}`);
      fetchSucursales();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error al dar de baja la sucursal');
    }
  };

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'nombre', label: 'Nombre' },
    { key: 'direccion', label: 'Dirección', render: (r) => r.direccion || '—' },
    { key: 'telefono', label: 'Teléfono', render: (r) => r.telefono || '—' },
    {
      key: 'activo', label: 'Estado', render: (r) => (
        <span className={r.activo ? 'badge-success' : 'badge-danger'}>
          {r.activo ? 'Activa' : 'Inactiva'}
        </span>
      ),
    },
  ];

  return (
    <>
      <div className="animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-100">Sucursales</h1>
            <p className="text-gray-500 mt-1">Gestión de sedes y sucursales del gimnasio</p>
          </div>
          {isAdmin && (
            <button id="btn-nueva-sucursal" onClick={openCreate} className="btn-primary">
              + Nueva Sucursal
            </button>
          )}
        </div>

        {/* Filtros */}
        <div className="mb-6 flex flex-col gap-4">
          <div className="flex gap-2">
            <input
              id="input-search-sucursales"
              type="text"
              placeholder="Buscar por nombre o dirección..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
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
                id="select-estado-sucursales"
                className="input-field"
                value={activoFilter}
                onChange={(e) => setActivoFilter(e.target.value)}
              >
                <option value="">Todos los estados</option>
                <option value="true">Activas</option>
                <option value="false">Inactivas</option>
              </select>
            </div>

            {(search || activoFilter !== '') && (
              <div className="col-span-1 sm:col-span-2 md:col-span-4 flex justify-end">
                <button
                  onClick={() => { setSearch(''); setActivoFilter(''); }}
                  className="text-red-400 hover:bg-red-500/10 px-4 py-2 rounded-lg border border-red-500/20 text-sm whitespace-nowrap transition-colors flex items-center gap-2"
                >
                  <Trash2 className="w-4 h-4" /> Limpiar Filtros
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Tabla */}
        <DataTable
          columns={columns}
          data={sucursales}
          loading={loading}
          emptyMsg="No se encontraron sucursales"
          actions={isAdmin ? (row) => (
            <div className="flex gap-2 justify-end">
              <button
                onClick={() => openEdit(row)}
                className="btn-secondary py-1 px-3 text-sm flex items-center gap-1"
              >
                <Pencil className="w-4 h-4"/> Editar
              </button>
              {row.activo && (
                <button
                  onClick={() => handleBaja(row.id)}
                  className="bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20 py-1 px-3 rounded text-sm transition-colors flex items-center gap-1"
                >
                  <Trash2 className="w-4 h-4"/> Dar de baja
                </button>
              )}
            </div>
          ) : undefined}
        />
      </div>

      {/* Modal Crear / Editar */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-6 animate-fade-in">
            <h2 className="text-xl font-semibold text-gray-100 mb-5">
              {editing ? 'Editar Sucursal' : 'Nueva Sucursal'}
            </h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Nombre */}
              <div>
                <label className="label" htmlFor="input-nombre">Nombre *</label>
                <input
                  id="input-nombre"
                  className="input-field"
                  value={form.nombre}
                  onChange={(e) => setForm({ ...form, nombre: e.target.value })}
                  placeholder="Ej: Sede Centro"
                  required
                />
              </div>

              {/* Dirección */}
              <div>
                <label className="label" htmlFor="input-direccion">Dirección</label>
                <input
                  id="input-direccion"
                  className="input-field"
                  value={form.direccion}
                  onChange={(e) => setForm({ ...form, direccion: e.target.value })}
                  placeholder="Ej: Av. Corrientes 1234"
                />
              </div>

              {/* Teléfono */}
              <div>
                <label className="label" htmlFor="input-telefono">Teléfono</label>
                <input
                  id="input-telefono"
                  className="input-field"
                  value={form.telefono}
                  onChange={(e) => setForm({ ...form, telefono: e.target.value })}
                  placeholder="Ej: 011 1234-5678"
                />
              </div>

              {/* Estado */}
              <div>
                <label className="label" htmlFor="select-activo">Estado</label>
                <select
                  id="select-activo"
                  className="input-field"
                  value={form.activo ? 'true' : 'false'}
                  onChange={(e) => setForm({ ...form, activo: e.target.value === 'true' })}
                >
                  <option value="true">Activa</option>
                  <option value="false">Inactiva</option>
                </select>
              </div>

              {/* Error */}
              {error && (
                <p className="text-red-400 text-sm bg-red-500/10 border border-red-500/20 rounded px-3 py-2">
                  {error}
                </p>
              )}

              {/* Acciones */}
              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn-secondary"
                >
                  Cancelar
                </button>
                <button type="submit" className="btn-primary">
                  {editing ? 'Guardar cambios' : 'Crear sucursal'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
