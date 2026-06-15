import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { CalendarDays, Flag } from 'lucide-react';

export default function Rutinas() {
  const [activeTab, setActiveTab] = useState('plantillas');
  const [socios, setSocios] = useState([]);
  const [selectedSocio, setSelectedSocio] = useState('');
  const [socioSearch, setSocioSearch] = useState('');
  const [inputFocused, setInputFocused] = useState(false);
  const [rutinas, setRutinas] = useState([]);
  const [plantillas, setPlantillas] = useState([]);
  const [loading, setLoading] = useState(false);
  const [emailSending, setEmailSending] = useState(false);
  const [assignProfesor, setAssignProfesor] = useState(true);

  // Modals state
  const [showModal, setShowModal] = useState(false); // For Creating/Editing
  const [viewing, setViewing] = useState(null); // For viewing details
  
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({ nombre: '', descripcion: '', contenido: '', ejercicios: [] });
  
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [selectedRutinasIds, setSelectedRutinasIds] = useState([]);

  // Despacho state
  const [showDespachoModal, setShowDespachoModal] = useState(false);
  const [sociosParaDespacho, setSociosParaDespacho] = useState([]);
  const [selectedSociosDespachoIds, setSelectedSociosDespachoIds] = useState([]);
  const [enviandoRutinas, setEnviandoRutinas] = useState(false);
  const [modalSearch, setModalSearch] = useState('');
  const [modalSucursalFilter, setModalSucursalFilter] = useState('');
  const [sucursalesDisponibles, setSucursalesDisponibles] = useState([]);

  useEffect(() => {
    api.get('/socios/').then((res) => setSocios(res.data)).catch(() => {});
    fetchPlantillas();
  }, []);

  const fetchPlantillas = async () => {
    setLoading(true);
    try {
      const res = await api.get('/rutinas/plantillas');
      setPlantillas(res.data);
    } catch { setPlantillas([]); }
    setLoading(false);
  };

  const fetchRutinas = async (socioId) => {
    if (!socioId) { setRutinas([]); return; }
    setLoading(true);
    try {
      const res = await api.get(`/rutinas/socio/${socioId}`);
      setRutinas(res.data);
    } catch { setRutinas([]); }
    setLoading(false);
  };

  useEffect(() => {
    if (activeTab === 'asignaciones') {
      fetchRutinas(selectedSocio);
    }
  }, [selectedSocio, activeTab]);

  const filteredSocios = socios.filter(s => {
    if (!socioSearch) return true;
    const term = socioSearch.toLowerCase().trim();
    const fullName = `${s.nombre || ''} ${s.apellido || ''}`.toLowerCase();
    return (
      fullName.includes(term) ||
      (s.dni && String(s.dni).includes(term)) ||
      (s.email && s.email.toLowerCase().includes(term))
    );
  });

  const openCreate = () => {
    setEditing(null);
    setForm({ nombre: '', descripcion: '', contenido: '', ejercicios: [] });
    setShowModal(true);
  };

  const openEdit = (r) => {
    setEditing(r);
    let parsedEjercicios = [];
    if (r.contenido) {
      try {
        parsedEjercicios = JSON.parse(r.contenido);
        if (!Array.isArray(parsedEjercicios)) parsedEjercicios = [];
      } catch (e) {
        parsedEjercicios = [{ nombre: 'Texto Original', series: '', repeticiones: '', descanso: '', observaciones: r.contenido }];
      }
    }
    setForm({
      nombre: r.nombre,
      descripcion: r.descripcion || '',
      contenido: r.contenido || '',
      ejercicios: parsedEjercicios
    });
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = { ...form };
    
    // Convert ejercicios to JSON string
    if (payload.ejercicios && payload.ejercicios.length > 0) {
      payload.contenido = JSON.stringify(payload.ejercicios);
    } else {
      payload.contenido = '';
    }
    
    delete payload.ejercicios;
    
    if (!payload.contenido) delete payload.contenido;

    // Si estamos editando una rutina asignada (no es plantilla), mantenemos el socio_id
    if (editing && editing.socio_id) {
      payload.socio_id = editing.socio_id;
    }

    try {
      if (editing) {
        await api.put(`/rutinas/${editing.id}`, payload);
      } else {
        // Al crear (sólo creamos plantillas) no enviamos socio_id
        await api.post('/rutinas/', payload);
      }
      setShowModal(false);
      if (activeTab === 'plantillas') fetchPlantillas();
      else fetchRutinas(selectedSocio);
      
      if (viewing) {
        setViewing({ ...viewing, ...payload });
      }
    } catch { /* handle */ }
  };

  const handleDelete = async (id, isPlantilla) => {
    if (!confirm('¿Seguro que deseas eliminar esta rutina permanentemente?')) return;
    try {
      await api.delete(`/rutinas/${id}`);
      setViewing(null);
      if (isPlantilla) fetchPlantillas();
      else fetchRutinas(selectedSocio);
    } catch { /* handle */ }
  };

  const handleAssign = async () => {
    if (selectedRutinasIds.length === 0 || !selectedSocio) return;
    try {
      if (assignProfesor) {
        // En este caso, si asume un profesor, no tenemos un entrenador_id fijo como antes,
        // porque estamos asignando múltiples rutinas que pueden ser de distintos entrenadores.
        // Pero podríamos asignar el usuario actual como profesor si es entrenador.
      }
      
      const promises = selectedRutinasIds.map(rid => 
        api.post(`/rutinas/${rid}/asignar`, { socios_ids: [selectedSocio] })
      );
      await Promise.all(promises);
      
      setShowAssignModal(false);
      setSelectedRutinasIds([]);
      fetchRutinas(selectedSocio);
      // alert(`Se asignaron ${selectedRutinasIds.length} rutina(s) al socio exitosamente.`);
    } catch {
      alert('Ocurrió un error al asignar las rutinas.');
    }
  };

  const openDespachoModal = async () => {
    try {
      const [resSocios, resSucursales] = await Promise.all([
        api.get('/socios/'),
        api.get('/sucursales/', { params: { activo: true } })
      ]);
      setSociosParaDespacho(resSocios.data.filter(s => s.estado && s.estado.toLowerCase() === 'activo'));
      setSucursalesDisponibles(resSucursales.data || []);
      setSelectedSociosDespachoIds([]);
      setModalSearch('');
      setModalSucursalFilter('');
      setShowDespachoModal(true);
    } catch {
      alert("Error al cargar datos para el despacho.");
    }
  };

  const toggleSocioDespacho = (id) => {
    if (selectedSociosDespachoIds.includes(id)) {
      setSelectedSociosDespachoIds(selectedSociosDespachoIds.filter(sId => sId !== id));
    } else {
      setSelectedSociosDespachoIds([...selectedSociosDespachoIds, id]);
    }
  };

  const handleDespachar = async () => {
    setEnviandoRutinas(true);
    try {
      const payload = selectedSociosDespachoIds.length > 0 ? { socios_ids: selectedSociosDespachoIds } : {};
      const res = await api.post('/rutinas/despachar', payload);
      alert(`Rutinas enviadas exitosamente.\nEnviados: ${res.data.enviados}\nErrores: ${res.data.errores}`);
      setShowDespachoModal(false);
    } catch (err) {
      alert('Error al enviar rutinas por correo.');
    } finally {
      setEnviandoRutinas(false);
    }
  };

  const toggleRutinaSelection = (id) => {
    if (selectedRutinasIds.includes(id)) {
      setSelectedRutinasIds(selectedRutinasIds.filter((r) => r !== id));
    } else {
      setSelectedRutinasIds([...selectedRutinasIds, id]);
    }
  };

  const addEjercicio = () => {
    setForm({ ...form, ejercicios: [...form.ejercicios, { nombre: '', series: '', repeticiones: '', descanso: '', observaciones: '' }] });
  };

  const updateEjercicio = (index, field, value) => {
    const newEjercicios = [...form.ejercicios];
    newEjercicios[index][field] = value;
    setForm({ ...form, ejercicios: newEjercicios });
  };

  const removeEjercicio = (index) => {
    const newEjercicios = form.ejercicios.filter((_, i) => i !== index);
    setForm({ ...form, ejercicios: newEjercicios });
  };



  const renderRoutineCard = (r, isPlantilla) => (
    <div key={r.id} className="card hover:border-primary-500/30 transition-colors flex flex-col">
      <div className="flex justify-between items-start mb-3">
        <h3 className="font-semibold text-gray-100 text-lg">{r.nombre}</h3>
      </div>
      {r.descripcion && <p className="text-gray-400 text-sm mb-3 line-clamp-2">{r.descripcion}</p>}
      <div className="mt-auto pt-4 flex gap-3 flex-wrap">
        <button onClick={() => setViewing(r)} className="btn-secondary py-1.5 px-3 text-sm">Ver Detalle</button>
        <button onClick={() => openEdit(r)} className="text-primary-400 hover:text-primary-300 text-sm font-medium px-2">Editar</button>
        <button onClick={() => handleDelete(r.id, isPlantilla)} className="text-red-400 hover:text-red-300 text-sm font-medium px-2">Eliminar</button>
      </div>
    </div>
  );

  return (
    <>
      <div className="animate-fade-in flex flex-col min-h-[80vh]">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-100">Rutinas</h1>
            <p className="text-gray-500 mt-1">Gestión de plantillas y rutinas de socios</p>
          </div>
          {activeTab === 'plantillas' && (
            <button onClick={openCreate} className="btn-primary">+ Nueva Plantilla</button>
          )}
        </div>

        {/* Tabs */}
        <div className="flex gap-4 border-b border-gray-700/50 mb-6">
          <button
            onClick={() => setActiveTab('plantillas')}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 ${
              activeTab === 'plantillas' ? 'border-primary-500 text-primary-400' : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            Plantillas Base
          </button>
          <button
            onClick={() => setActiveTab('asignaciones')}
            className={`pb-3 text-sm font-medium transition-colors border-b-2 ${
              activeTab === 'asignaciones' ? 'border-primary-500 text-primary-400' : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            Asignaciones por Socio
          </button>
        </div>

        {/* CONTENIDO TABS */}
        <div className="flex-grow">
          {activeTab === 'plantillas' && (
            <div>
              {loading ? (
                <div className="flex items-center justify-center py-12"><div className="w-6 h-6 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" /></div>
              ) : plantillas.length === 0 ? (
                <div className="card text-center py-12">
                  <p className="text-gray-500 text-lg">No hay plantillas de rutinas creadas.</p>
                  <p className="text-gray-600 mt-2 text-sm">Creá una plantilla base para luego asignarla a los socios.</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 animate-fade-in">
                  {plantillas.map(p => renderRoutineCard(p, true))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'asignaciones' && (
            <div className="animate-fade-in">
              <div className="flex justify-between items-start mb-6">
                <div className="w-full max-w-md relative">
                  <label className="label">Buscar y Seleccionar Socio</label>
                  <div className="flex gap-2">
                    <input 
                      type="text"
                      className="input-field w-full"
                      placeholder="Escribí nombre, apellido, DNI o email..."
                      value={socioSearch}
                      onChange={(e) => {
                        setSocioSearch(e.target.value);
                        if (selectedSocio) setSelectedSocio('');
                      }}
                      onFocus={() => setInputFocused(true)}
                      onBlur={() => setTimeout(() => setInputFocused(false), 200)}
                    />
                    {selectedSocio && (
                      <button onClick={() => { setSelectedSocio(''); setSocioSearch(''); setRutinas([]); }} className="text-red-400 hover:bg-red-500/10 px-3 rounded border border-red-500/20 text-sm whitespace-nowrap">
                        Limpiar
                      </button>
                    )}
                  </div>
                  
                  {(socioSearch || inputFocused) && !selectedSocio && (
                    <div className="absolute z-10 w-full bg-surface-800 border border-gray-700 mt-1 rounded-lg shadow-xl max-h-60 overflow-y-auto">
                      {filteredSocios.slice(0, 50).map(s => (
                        <div 
                          key={s.id} 
                          className="p-3 hover:bg-surface-700 cursor-pointer border-b border-gray-700/50 last:border-0"
                          onClick={() => {
                            setSelectedSocio(s.id);
                            setSocioSearch(`${s.nombre} ${s.apellido} (DNI: ${s.dni})`);
                          }}
                        >
                          <div className="font-medium text-gray-200">{s.nombre} {s.apellido}</div>
                          <div className="text-xs text-gray-500">DNI: {s.dni} • {s.email}</div>
                        </div>
                      ))}
                      {filteredSocios.length === 0 && (
                        <div className="p-3 text-sm text-gray-500 text-center">No se encontraron socios con ese texto.</div>
                      )}
                    </div>
                  )}
                </div>
                <button onClick={openDespachoModal} className="btn-secondary text-sm ml-4 self-end">
                  Enviar Rutinas por Correo
                </button>
              </div>

              {!selectedSocio ? (
                <div className="card text-center py-12">
                  <p className="text-gray-500 text-lg">Seleccioná un socio para ver sus rutinas asignadas</p>
                </div>
              ) : loading ? (
                <div className="card flex items-center justify-center py-12">
                  <div className="w-6 h-6 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
                </div>
              ) : (
                <>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-xl font-bold text-gray-200">Rutinas Asignadas</h3>
                    <button onClick={() => { setShowAssignModal(true); setSelectedRutinasIds([]); }} className="btn-primary text-sm">
                      + Asignar Rutinas a este Socio
                    </button>
                  </div>
                  {rutinas.length === 0 ? (
                    <div className="card text-center py-12">
                      <p className="text-gray-500 text-lg">Este socio no tiene rutinas asignadas.</p>
                      <p className="text-gray-600 mt-2 text-sm">Hacé clic en el botón superior para asignarle una.</p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {rutinas.map(r => renderRoutineCard(r, false))}
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </div>
      </div>

      {/* MODALES REUTILIZABLES */}

      {/* Modal Create/Edit */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">
              {editing ? 'Editar Rutina' : 'Nueva Plantilla'}
            </h2>
            <form onSubmit={handleSubmit} className="space-y-3">
              <div>
                <label className="label">Nombre</label>
                <input className="input-field" value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} required />
              </div>
              <div>
                <label className="label">Descripción</label>
                <textarea className="input-field" rows="2" value={form.descripcion} onChange={(e) => setForm({ ...form, descripcion: e.target.value })} />
              </div>

              
              <div className="pt-2">
                <div className="flex justify-between items-center mb-3">
                  <label className="label !mb-0">Lista de Ejercicios</label>
                  <button type="button" onClick={addEjercicio} className="text-sm text-primary-400 hover:text-primary-300 font-medium bg-primary-500/10 px-3 py-1 rounded-full">+ Agregar Ejercicio</button>
                </div>
                
                {form.ejercicios.length === 0 ? (
                  <div className="text-center py-6 bg-surface-800 rounded-lg border border-dashed border-gray-700">
                    <p className="text-gray-500 text-sm">No hay ejercicios agregados a esta rutina.</p>
                  </div>
                ) : (
                  <div className="space-y-4 max-h-80 overflow-y-auto pr-2 custom-scrollbar">
                    {form.ejercicios.map((ej, idx) => (
                      <div key={idx} className="bg-surface-800 border border-gray-700 p-4 rounded-lg relative group">
                        <button type="button" onClick={() => removeEjercicio(idx)} className="absolute top-2 right-2 text-gray-500 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-opacity" title="Eliminar ejercicio">&times;</button>
                        <div className="mb-3">
                          <label className="text-xs font-semibold text-gray-400 uppercase">Nombre del Ejercicio</label>
                          <input className="input-field mt-1" value={ej.nombre} onChange={(e) => updateEjercicio(idx, 'nombre', e.target.value)} required placeholder="Ej: Press Banca" />
                        </div>
                        <div className="grid grid-cols-3 gap-3 mb-3">
                          <div>
                            <label className="text-xs font-semibold text-gray-400 uppercase">Series</label>
                            <input className="input-field mt-1" value={ej.series} onChange={(e) => updateEjercicio(idx, 'series', e.target.value)} required placeholder="Ej: 4" />
                          </div>
                          <div>
                            <label className="text-xs font-semibold text-gray-400 uppercase">Reps.</label>
                            <input className="input-field mt-1" value={ej.repeticiones} onChange={(e) => updateEjercicio(idx, 'repeticiones', e.target.value)} required placeholder="Ej: 10-12" />
                          </div>
                          <div>
                            <label className="text-xs font-semibold text-gray-400 uppercase">Descanso</label>
                            <input className="input-field mt-1" value={ej.descanso} onChange={(e) => updateEjercicio(idx, 'descanso', e.target.value)} required placeholder="Ej: 90s" />
                          </div>
                        </div>
                        <div>
                          <label className="text-xs font-semibold text-gray-400 uppercase">Observaciones</label>
                          <input className="input-field mt-1" value={ej.observaciones} onChange={(e) => updateEjercicio(idx, 'observaciones', e.target.value)} placeholder="Técnica, cadencia, etc..." />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-gray-700/50">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">{editing ? 'Guardar' : 'Crear'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Viewing Modal */}
      {viewing && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-2xl p-6 animate-fade-in max-h-[90vh] overflow-y-auto flex flex-col">
            <div className="flex justify-between items-start mb-4">
              <h2 className="text-2xl font-bold text-gray-100">{viewing.nombre}</h2>
              {!viewing.socio_id && <span className="badge-info">Plantilla</span>}
            </div>
            {viewing.descripcion && <p className="text-gray-300 text-base mb-6">{viewing.descripcion}</p>}
            


            <div className="mb-6 flex-grow">
              <h4 className="text-sm font-semibold text-gray-400 mb-3 uppercase tracking-wider">Contenido / Ejercicios</h4>
              {(() => {
                if (!viewing.contenido) return <div className="text-gray-500 italic">No hay contenido definido.</div>;
                try {
                  const ejercicios = JSON.parse(viewing.contenido);
                  if (!Array.isArray(ejercicios)) throw new Error('Not an array');
                  return (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {ejercicios.map((ej, i) => (
                        <div key={i} className="bg-surface-800 border border-gray-700/50 rounded-lg p-4 hover:border-primary-500/30 transition-colors">
                          <h5 className="font-bold text-lg text-primary-400 mb-3">{ej.nombre || 'Ejercicio sin nombre'}</h5>
                          <div className="grid grid-cols-3 gap-2 mb-3">
                            <div className="bg-surface-900 rounded p-2 text-center border border-gray-700/30">
                              <span className="block text-[10px] text-gray-500 uppercase font-bold tracking-wider mb-1">Series</span>
                              <span className="text-gray-200 font-semibold">{ej.series || '-'}</span>
                            </div>
                            <div className="bg-surface-900 rounded p-2 text-center border border-gray-700/30">
                              <span className="block text-[10px] text-gray-500 uppercase font-bold tracking-wider mb-1">Reps.</span>
                              <span className="text-gray-200 font-semibold">{ej.repeticiones || '-'}</span>
                            </div>
                            <div className="bg-surface-900 rounded p-2 text-center border border-gray-700/30">
                              <span className="block text-[10px] text-gray-500 uppercase font-bold tracking-wider mb-1">Descanso</span>
                              <span className="text-gray-200 font-semibold">{ej.descanso || '-'}</span>
                            </div>
                          </div>
                          {ej.observaciones && (
                            <div className="text-sm text-gray-400 bg-surface-900/50 p-2 rounded border border-gray-700/30">
                              <strong className="text-gray-500">Obs:</strong> {ej.observaciones}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  );
                } catch (e) {
                  return (
                    <div className="bg-surface-900 rounded-lg p-5 text-gray-200 whitespace-pre-wrap font-mono text-sm border border-gray-700">
                      {viewing.contenido}
                    </div>
                  );
                }
              })()}
            </div>

            <div className="flex justify-between items-center pt-4 border-t border-gray-700/50">
              <button onClick={() => handleDelete(viewing.id, !viewing.socio_id)} className="text-red-400 hover:text-red-300 text-sm font-medium">
                Eliminar {viewing.socio_id ? 'Rutina' : 'Plantilla'}
              </button>
              <div className="flex gap-3">
                <button onClick={() => { setViewing(null); openEdit(viewing); }} className="btn-secondary">Editar</button>
                <button onClick={() => setViewing(null)} className="btn-primary">Cerrar</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Assign Modal */}
      {showAssignModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-3xl p-6 animate-fade-in max-h-[90vh] flex flex-col">
            <h2 className="text-xl font-bold text-gray-100 mb-2">Asignar Rutinas al Socio</h2>
            <p className="text-gray-400 text-sm mb-4">Seleccioná las rutinas que querés asignarle a este socio.</p>
            
            <div className="bg-surface-900 border border-gray-700 rounded-lg p-4 overflow-y-auto flex-grow max-h-[500px] mb-4">
              {plantillas.length === 0 ? (
                <p className="text-center text-gray-500 py-4">No hay rutinas disponibles para asignar.</p>
              ) : (
                <div className="space-y-2">
                  {plantillas.map(r => {
                    const alreadyAssigned = rutinas.some(assigned => assigned.nombre === r.nombre);
                    return (
                    <label key={r.id} className={`flex items-center gap-3 p-2 rounded transition-colors ${alreadyAssigned ? 'bg-surface-800 opacity-60 cursor-not-allowed' : 'hover:bg-surface-700 cursor-pointer'}`}>
                      <input 
                        type="checkbox" 
                        className="w-4 h-4 rounded border-gray-600 text-primary-500 focus:ring-primary-500 bg-surface-800 disabled:opacity-50"
                        checked={selectedRutinasIds.includes(r.id) || alreadyAssigned}
                        onChange={() => !alreadyAssigned && toggleRutinaSelection(r.id)}
                        disabled={alreadyAssigned}
                      />
                      <span className="text-gray-200 font-medium">
                        {r.nombre} {alreadyAssigned && <span className="text-xs text-primary-400 ml-2">(Ya asignada)</span>}
                      </span>
                    </label>
                  )})}
                </div>
              )}
            </div>
            
            <div className="flex justify-between items-center pt-2 border-t border-gray-700/50 mt-2">
              <span className="text-sm text-gray-400">{selectedRutinasIds.length} rutina(s) seleccionada(s)</span>
              <div className="flex gap-3">
                <button onClick={() => setShowAssignModal(false)} className="btn-secondary">Cancelar</button>
                <button onClick={handleAssign} disabled={selectedRutinasIds.length === 0} className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed">
                  Confirmar Asignación
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Despacho Modal */}
      {showDespachoModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-5xl p-6 animate-fade-in max-h-[90vh] flex flex-col">
            <h2 className="text-xl font-bold text-gray-100 mb-2">Enviar Rutinas por Correo</h2>
            <p className="text-gray-400 text-sm mb-4">Seleccioná a qué socios querés enviarles sus rutinas. Si no seleccionás ninguno, se enviará a TODOS los socios activos elegibles.</p>
            
            <div className="flex justify-between items-center mb-3">
              <div className="flex gap-2 w-2/3">
                <input 
                  type="text" 
                  placeholder="Buscar por nombre, email o DNI..." 
                  className="input-field w-2/3"
                  value={modalSearch}
                  onChange={(e) => setModalSearch(e.target.value)}
                />
                <select 
                  className="input-field w-1/3"
                  value={modalSucursalFilter}
                  onChange={(e) => setModalSucursalFilter(e.target.value)}
                >
                  <option value="">Todas las sucursales</option>
                  {sucursalesDisponibles.map(suc => (
                    <option key={suc.id} value={suc.id}>{suc.nombre}</option>
                  ))}
                </select>
              </div>
              <div className="flex gap-3">
                <button 
                  onClick={() => setSelectedSociosDespachoIds(sociosParaDespacho.map(s => s.id))}
                  className="text-sm text-primary-400 hover:text-primary-300"
                >
                  Seleccionar Todos
                </button>
                <button 
                  onClick={() => setSelectedSociosDespachoIds([])}
                  className="text-sm text-gray-400 hover:text-gray-300"
                >
                  Limpiar Selección
                </button>
              </div>
            </div>

            <div className="bg-surface-900 border border-gray-700 rounded-lg p-4 overflow-y-auto flex-grow max-h-[500px] mb-4">
              {sociosParaDespacho.length === 0 ? (
                <p className="text-center text-gray-500 py-4">No hay socios activos disponibles.</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                  {sociosParaDespacho
                    .filter(s => {
                      let matchSearch = true;
                      if (modalSearch) {
                        const term = modalSearch.toLowerCase();
                        const full = `${s.nombre || ''} ${s.apellido || ''} ${s.email || ''} ${s.dni || ''}`.toLowerCase();
                        matchSearch = full.includes(term);
                      }
                      let matchSucursal = true;
                      if (modalSucursalFilter) {
                        matchSucursal = s.sucursal_id === Number(modalSucursalFilter);
                      }
                      return matchSearch && matchSucursal;
                    })
                    .map(s => (
                    <label key={s.id} className="flex items-center gap-3 p-3 rounded hover:bg-surface-700 cursor-pointer transition-colors border border-gray-700/50">
                      <input 
                        type="checkbox" 
                        className="w-4 h-4 rounded border-gray-600 text-primary-500 focus:ring-primary-500 bg-surface-800"
                        checked={selectedSociosDespachoIds.includes(s.id)}
                        onChange={() => toggleSocioDespacho(s.id)}
                      />
                      <div className="flex flex-col truncate">
                        <span className="text-gray-200 font-medium truncate">{s.nombre} {s.apellido}</span>
                        <span className="text-gray-500 text-xs truncate">{s.email}</span>
                      </div>
                    </label>
                  ))}
                  {sociosParaDespacho.filter(s => {
                      let matchSearch = true;
                      if (modalSearch) {
                        const term = modalSearch.toLowerCase();
                        const full = `${s.nombre || ''} ${s.apellido || ''} ${s.email || ''} ${s.dni || ''}`.toLowerCase();
                        matchSearch = full.includes(term);
                      }
                      let matchSucursal = true;
                      if (modalSucursalFilter) {
                        matchSucursal = s.sucursal_id === Number(modalSucursalFilter);
                      }
                      return matchSearch && matchSucursal;
                    }).length === 0 && (
                      <p className="text-center text-gray-500 py-4 col-span-full">No se encontraron socios que coincidan con los filtros.</p>
                  )}
                </div>
              )}
            </div>
            
            <div className="flex justify-between items-center pt-2 border-t border-gray-700/50 mt-2">
              <span className="text-sm text-gray-400">
                {selectedSociosDespachoIds.length === 0 ? 'Se enviará a TODOS los elegibles' : `${selectedSociosDespachoIds.length} socio(s) seleccionado(s)`}
              </span>
              <div className="flex gap-3">
                <button onClick={() => setShowDespachoModal(false)} className="btn-secondary">Cancelar</button>
                <button onClick={handleDespachar} disabled={enviandoRutinas} className="btn-primary flex items-center gap-2">
                  {enviandoRutinas && <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />}
                  Confirmar Envío
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
