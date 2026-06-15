import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';
import { SlidersHorizontal, ChevronDown, ChevronUp, Trash2 } from 'lucide-react';

const DIAS_SEMANA = [
  { id: 'Lunes', initial: 'L' },
  { id: 'Martes', initial: 'M' },
  { id: 'Miércoles', initial: 'X' },
  { id: 'Jueves', initial: 'J' },
  { id: 'Viernes', initial: 'V' },
  { id: 'Sábado', initial: 'S' },
  { id: 'Domingo', initial: 'D' },
];

const emptyForm = { especialidad: '', profesor_id: '', cupo_maximo: '', dias: '', horarios: '', sucursal_id: '' };

export default function Clases() {
  const [clases, setClases] = useState([]);
  const [entrenadores, setEntrenadores] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [search, setSearch] = useState('');
  const [profesorFilter, setProfesorFilter] = useState('');
  const [sucursalFilter, setSucursalFilter] = useState('');
  const [showFilters, setShowFilters] = useState(false);
  const [sucursales, setSucursales] = useState([]);
  
  // Modal Alumnos
  const [showSociosModal, setShowSociosModal] = useState(false);
  const [selectedClase, setSelectedClase] = useState(null);
  const [claseSocios, setClaseSocios] = useState([]);
  const [sociosSearch, setSociosSearch] = useState('');
  
  // Agregar Alumnos
  const [allSocios, setAllSocios] = useState([]);
  const [showAddPanel, setShowAddPanel] = useState(false);
  const [addSearch, setAddSearch] = useState('');

  const fetchClases = async () => {
    setLoading(true);
    try {
      const params = {};
      if (profesorFilter) params.profesor_id = profesorFilter;
      if (sucursalFilter) params.sucursal_id = sucursalFilter;
      const res = await api.get('/clases/', { params });
      setClases(res.data);
    } catch { /* handle error */ }
    setLoading(false);
  };

  const fetchEntrenadores = async () => {
    try {
      const res = await api.get('/admin/?rol=entrenador');
      setEntrenadores(res.data.filter(a => a.activo));
    } catch { /* handle error */ }
  };

  const fetchSucursales = async () => {
    try {
      const res = await api.get('/sucursales/');
      setSucursales(res.data);
    } catch { /* handle error */ }
  };

  useEffect(() => {
    fetchClases();
  }, [profesorFilter, sucursalFilter]);

  useEffect(() => {
    fetchEntrenadores();
    fetchSucursales();
  }, []);

  useEffect(() => {
    if (form.profesor_id) {
      const p = entrenadores.find(e => e.id === Number(form.profesor_id));
      if (p && p.sucursal_id) {
        setForm(prev => ({ ...prev, sucursal_id: p.sucursal_id.toString() }));
      }
    }
  }, [form.profesor_id, entrenadores]);

  const toggleDia = (diaId) => {
    let currentDias = form.dias ? form.dias.split(', ').filter(Boolean) : [];
    if (currentDias.includes(diaId)) {
      currentDias = currentDias.filter(d => d !== diaId);
    } else {
      currentDias.push(diaId);
    }
    currentDias.sort((a, b) => DIAS_SEMANA.findIndex(d => d.id === a) - DIAS_SEMANA.findIndex(d => d.id === b));
    setForm({ ...form, dias: currentDias.join(', ') });
  };

  const openCreate = () => {
    setEditing(null);
    setForm(emptyForm);
    setShowModal(true);
  };

  const openEdit = (clase) => {
    setEditing(clase);
    setForm({
      especialidad: clase.especialidad,
      profesor_id: clase.profesor_id,
      cupo_maximo: clase.cupo_maximo,
      dias: clase.dias || '',
      horarios: clase.horarios || '',
      sucursal_id: clase.sucursal_id || ''
    });
    setShowModal(true);
  };

  const openSocios = async (clase) => {
    setSelectedClase(clase);
    setSociosSearch('');
    setShowAddPanel(false);
    setAddSearch('');
    try {
      const [resSociosClase, resAllSocios] = await Promise.all([
        api.get(`/clases/${clase.id}/socios`),
        api.get('/socios/')
      ]);
      setClaseSocios(resSociosClase.data);
      setAllSocios(resAllSocios.data.filter(s => s.estado === 'activo'));
      setShowSociosModal(true);
    } catch {
      alert("Error al cargar los socios inscriptos");
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        ...form,
        profesor_id: Number(form.profesor_id),
        cupo_maximo: Number(form.cupo_maximo),
        sucursal_id: form.sucursal_id ? Number(form.sucursal_id) : null,
      };
      if (editing) {
        await api.put(`/clases/${editing.id}`, payload);
      } else {
        await api.post('/clases/', payload);
      }
      setShowModal(false);
      fetchClases();
    } catch {
      alert(`Error al ${editing ? 'actualizar' : 'guardar'} la clase`);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm("¿Seguro que deseas eliminar esta clase? Esto quitará a todos los socios inscriptos.")) return;
    try {
      await api.delete(`/clases/${id}`);
      fetchClases();
    } catch {
      alert("Error al eliminar la clase");
    }
  };

  const filteredClases = clases.filter(c => 
    c.especialidad.toLowerCase().includes(search.toLowerCase()) || 
    (c.profesor?.nombre && c.profesor.nombre.toLowerCase().includes(search.toLowerCase())) ||
    (c.profesor?.apellido && c.profesor.apellido.toLowerCase().includes(search.toLowerCase()))
  );

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'especialidad', label: 'Especialidad' },
    { 
      key: 'profesor', 
      label: 'Profesor Titular', 
      render: (r) => r.profesor ? `${r.profesor.nombre} ${r.profesor.apellido}` : 'Sin asignar' 
    },
    { 
      key: 'cupos', 
      label: 'Cupos (Inscriptos/Max)', 
      render: (r) => {
        const isFull = r.inscriptos_count >= r.cupo_maximo;
        return (
          <span className={isFull ? 'text-red-400 font-bold' : 'text-emerald-400'}>
            {r.inscriptos_count} / {r.cupo_maximo}
          </span>
        );
      }
    },
    { key: 'dias', label: 'Días', render: (r) => r.dias || '-' },
    { key: 'horarios', label: 'Horarios', render: (r) => r.horarios || '-' },
    { key: 'sucursal', label: 'Sucursal', render: (r) => r.sucursal_nombre || '-' },
  ];

  return (
    <>
      <div className="animate-fade-in">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-100">Clases</h1>
            <p className="text-gray-500 mt-1">Gestión de clases y especialidades</p>
          </div>
          <button onClick={openCreate} className="btn-primary">+ Nueva Clase</button>
        </div>

        <div className="mb-6 flex flex-col gap-4">
          <div className="flex gap-2">
            <input
              type="text" placeholder="Buscar por especialidad o profesor..."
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
              <label className="label text-xs">Profesor Titular</label>
              <select 
                className="input-field"
                value={profesorFilter}
                onChange={(e) => setProfesorFilter(e.target.value)}
              >
                <option value="">Todos los Profesores</option>
                {entrenadores.map(e => (
                  <option key={e.id} value={e.id}>{e.nombre} {e.apellido}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="label text-xs">Sucursal</label>
              <select 
                className="input-field"
                value={sucursalFilter}
                onChange={(e) => setSucursalFilter(e.target.value)}
              >
                <option value="">Todas las Sucursales</option>
                {sucursales.map(s => <option key={s.id} value={s.id}>{s.nombre}</option>)}
              </select>
            </div>

            {(search || profesorFilter || sucursalFilter) && (
              <div className="col-span-1 sm:col-span-2 md:col-span-4 flex justify-end">
                <button 
                  onClick={() => { setSearch(''); setProfesorFilter(''); setSucursalFilter(''); }}
                  className="text-red-400 hover:bg-red-500/10 px-4 py-2 rounded-lg border border-red-500/20 text-sm whitespace-nowrap transition-colors flex items-center gap-2"
                >
                  <Trash2 className="w-4 h-4" /> Limpiar Filtros
                </button>
              </div>
            )}
          </div>
        </div>

        <DataTable
          columns={columns} 
          data={filteredClases} 
          loading={loading}
          emptyMsg="No se encontraron clases"
          actions={(row) => (
            <div className="flex gap-2">
              <button onClick={() => openSocios(row)} className="btn-secondary py-1 px-3 text-sm">
                Alumnos
              </button>
              <button onClick={() => openEdit(row)} className="btn-secondary py-1 px-3 text-sm">
                Editar
              </button>
              <button onClick={() => handleDelete(row.id)} className="bg-red-500/10 text-red-400 hover:bg-red-500/20 px-3 py-1 rounded text-sm transition-colors border border-red-500/20">
                Eliminar
              </button>
            </div>
          )}
        />
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-md p-6 animate-fade-in">
            <h2 className="text-xl font-bold text-gray-100 mb-4">{editing ? 'Editar Clase' : 'Nueva Clase'}</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="label">Especialidad / Nombre de Clase</label>
                <input 
                  type="text" 
                  className="input-field" 
                  value={form.especialidad} 
                  onChange={(e) => setForm({...form, especialidad: e.target.value})} 
                  placeholder="Ej: Crossfit, Yoga, Funcional"
                  required 
                />
              </div>
              <div>
                <label className="label">Profesor Titular</label>
                <select 
                  className="input-field" 
                  value={form.profesor_id} 
                  onChange={(e) => setForm({...form, profesor_id: e.target.value})} 
                  required
                >
                  <option value="">Seleccione un profesor...</option>
                  {entrenadores.map(e => (
                    <option key={e.id} value={e.id}>{e.nombre} {e.apellido} - {e.especialidades}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Cupo Máximo</label>
                <input 
                  type="number" 
                  min="1"
                  className="input-field" 
                  value={form.cupo_maximo} 
                  onChange={(e) => setForm({...form, cupo_maximo: e.target.value})} 
                  required 
                />
              </div>
              <div>
                <label className="label">Sucursal</label>
                <select 
                  className="input-field" 
                  value={form.sucursal_id} 
                  onChange={(e) => setForm({...form, sucursal_id: e.target.value})} 
                  required
                  disabled={!!(form.profesor_id && entrenadores.find(e => e.id === Number(form.profesor_id))?.sucursal_id)}
                >
                  <option value="">Seleccione una sucursal...</option>
                  {sucursales.map(s => (
                    <option key={s.id} value={s.id}>{s.nombre}</option>
                  ))}
                </select>
                {form.profesor_id && entrenadores.find(e => e.id === Number(form.profesor_id))?.sucursal_id && (
                  <p className="text-xs text-primary-400 mt-1">Sucursal asignada automáticamente por el profesor.</p>
                )}
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Días</label>
                  <div className="flex gap-2 flex-wrap">
                    {DIAS_SEMANA.map(d => {
                      const isSelected = form.dias && form.dias.split(', ').includes(d.id);
                      return (
                        <button
                          key={d.id}
                          type="button"
                          onClick={() => toggleDia(d.id)}
                          title={d.id}
                          className={`w-9 h-9 sm:w-10 sm:h-10 rounded-full flex items-center justify-center font-bold text-sm transition-colors ${
                            isSelected ? 'bg-primary-500 text-surface-900' : 'bg-surface-700 text-gray-400 hover:bg-surface-600 border border-gray-600'
                          }`}
                        >
                          {d.initial}
                        </button>
                      );
                    })}
                  </div>
                  {form.dias && <p className="text-xs text-primary-400 mt-2">{form.dias}</p>}
                </div>
                <div>
                  <label className="label">Horarios</label>
                  <input 
                    type="text" 
                    className="input-field" 
                    value={form.horarios} 
                    onChange={(e) => setForm({...form, horarios: e.target.value})} 
                    placeholder="Ej: 15:00 a 16:00"
                    required 
                  />
                </div>
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-gray-700/50">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">Guardar</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal Socios Inscriptos */}
      {showSociosModal && selectedClase && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-5xl p-6 animate-fade-in max-h-[90vh] flex flex-col">
            <div className="flex justify-between items-start mb-4">
              <div>
                <h2 className="text-xl font-bold text-gray-100">Gestión de Alumnos</h2>
                <p className="text-sm text-gray-400 mt-1">Clase: {selectedClase.especialidad} | Cupo: {claseSocios.length} / {selectedClase.cupo_maximo}</p>
              </div>
              <button onClick={() => setShowSociosModal(false)} className="text-gray-400 hover:text-white text-xl">&times;</button>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 flex-1 min-h-[400px] overflow-hidden">
              
              {/* Columna Izquierda: Inscriptos */}
              <div className="flex flex-col bg-surface-800/50 p-4 rounded-xl border border-gray-700/50">
                <h3 className="text-lg font-semibold text-gray-200 mb-3">Alumnos Inscriptos</h3>
                <div className="mb-4">
                  <input
                    type="text" placeholder="Buscar inscriptos por nombre, DNI..."
                    value={sociosSearch} onChange={(e) => setSociosSearch(e.target.value)}
                    className="input-field w-full text-sm"
                  />
                </div>
                
                <div className="flex-1 overflow-y-auto space-y-3 pr-2">
                  {claseSocios
                    .filter(s => 
                      s.nombre.toLowerCase().includes(sociosSearch.toLowerCase()) || 
                      s.apellido.toLowerCase().includes(sociosSearch.toLowerCase()) ||
                      s.dni.includes(sociosSearch) ||
                      s.email.toLowerCase().includes(sociosSearch.toLowerCase())
                    )
                    .map(s => (
                      <div key={s.id} className="bg-surface-700/80 p-3 rounded-lg flex justify-between items-center border border-gray-600/50">
                        <div>
                          <p className="font-semibold text-gray-100">{s.nombre} {s.apellido}</p>
                          <p className="text-xs text-gray-400">DNI: {s.dni} | Email: {s.email}</p>
                        </div>
                        <button 
                          onClick={async () => {
                            if (!confirm(`¿Seguro que deseas quitar a ${s.nombre} ${s.apellido} de la clase?`)) return;
                            try {
                              await api.delete(`/clases/${selectedClase.id}/socios/${s.id}`);
                              setClaseSocios(prev => prev.filter(x => x.id !== s.id));
                              fetchClases(); // Actualizar contador en la tabla de fondo
                            } catch {
                              alert("Error al quitar al socio de la clase");
                            }
                          }}
                          className="bg-red-500/10 text-red-400 hover:bg-red-500/20 px-3 py-1.5 rounded text-sm transition-colors border border-red-500/20"
                        >
                          Quitar
                        </button>
                      </div>
                    ))}
                  
                  {claseSocios.length === 0 && (
                    <p className="text-center text-gray-500 py-8">No hay alumnos inscriptos en esta clase.</p>
                  )}
                </div>
              </div>

              {/* Columna Derecha: Añadir Alumnos */}
              <div className="flex flex-col bg-surface-800/50 p-4 rounded-xl border border-gray-700/50">
                <h3 className="text-lg font-semibold text-primary-300 mb-3">Inscribir nuevo alumno</h3>
                <div className="mb-4">
                  <input
                    type="text" placeholder="Buscar socio activo por nombre, DNI..."
                    value={addSearch} onChange={(e) => setAddSearch(e.target.value)}
                    className="input-field w-full text-sm"
                  />
                </div>
                
                <div className="flex-1 overflow-y-auto space-y-2 pr-2">
                  {allSocios
                    .filter(s => !claseSocios.some(cs => cs.id === s.id)) // Solo los que no están inscriptos
                    .filter(s => 
                      s.nombre.toLowerCase().includes(addSearch.toLowerCase()) || 
                      s.apellido.toLowerCase().includes(addSearch.toLowerCase()) ||
                      s.dni.includes(addSearch)
                    )
                    .map(s => {
                      const isFull = claseSocios.length >= selectedClase.cupo_maximo;
                      return (
                        <div key={s.id} className="bg-surface-700/50 p-3 rounded-lg flex justify-between items-center text-sm border border-gray-600/30 hover:border-primary-500/30 transition-colors">
                          <div>
                            <p className="font-semibold text-gray-200">{s.nombre} {s.apellido}</p>
                            <p className="text-xs text-gray-400 mt-0.5">DNI: {s.dni}</p>
                          </div>
                          <button 
                            disabled={isFull}
                            onClick={async () => {
                              try {
                                await api.post(`/clases/${selectedClase.id}/socios/${s.id}`);
                                setClaseSocios(prev => [...prev, s]);
                                fetchClases(); // Actualizar contador en la tabla de fondo
                              } catch(err) {
                                alert(err.response?.data?.detail || "Error al inscribir al alumno");
                              }
                            }}
                            className={`px-3 py-1.5 rounded transition-colors ${
                              isFull ? 'bg-gray-600 text-gray-400 cursor-not-allowed' : 'bg-primary-600/20 text-primary-400 hover:bg-primary-600/40 border border-primary-500/30'
                            }`}
                          >
                            {isFull ? 'Cupo Lleno' : 'Añadir'}
                          </button>
                        </div>
                      )
                    })}
                    {allSocios.filter(s => !claseSocios.some(cs => cs.id === s.id)).length === 0 && (
                      <p className="text-center text-gray-500 py-8">Todos los socios ya están inscriptos.</p>
                    )}
                </div>
              </div>

            </div>
          </div>
        </div>
      )}
    </>
  );
}
