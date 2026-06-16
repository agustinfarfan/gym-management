import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import DataTable from '../components/DataTable';
import { Pencil, Trash2, AlertTriangle, CreditCard, CheckCircle2, SlidersHorizontal, ChevronDown, ChevronUp } from 'lucide-react';

const estadoBadge = (estado) => {
  const map = { activo: 'badge-success', inactivo: 'badge-danger', suspendido: 'badge-warning' };
  return <span className={map[estado?.toLowerCase()] || 'badge-info'}>{estado}</span>;
};

const estadoCuentaBadge = (estado) => {
  const e = estado?.toLowerCase() || '';
  if (e === 'al día' || e === 'al_dia') return <span className="badge-success">Al Día</span>;
  if (e === 'por vencer' || e === 'por_vencer') return <span className="badge-warning">Por Vencer</span>;
  if (e === 'vencida' || e === 'vencido') return <span className="badge-danger">Vencida</span>;
  if (e === 'pago incompleto' || e === 'pago_incompleto') return <span className="badge-info bg-orange-500/20 text-orange-400 border border-orange-500/30">Pago Incompleto</span>;
  if (e === 'en deuda' || e === 'en_deuda') return <span className="badge-danger bg-red-500/20 text-red-400 border border-red-500/30">En Deuda</span>;
  return <span className="badge-info">{estado || 'N/A'}</span>;
};

const emptyForm = { nombre: '', apellido: '', email: '', telefono: '', dni: '', fecha_nacimiento: '', fecha_inicio: '', sucursal_id: '', estado: 'activo', plan_id: '', monto_pago_inicial: '', metodo_pago: 'efectivo' };

export default function Socios() {
  const [socios, setSocios] = useState([]);
  const [planes, setPlanes] = useState([]);
  const [sucursales, setSucursales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState(null);
  const [search, setSearch] = useState('');
  const [estadoCuentaFilter, setEstadoCuentaFilter] = useState('');
  const [estadoFilter, setEstadoFilter] = useState('');
  const [sucursalFilter, setSucursalFilter] = useState('');
  const [planFilter, setPlanFilter] = useState('');
  const [showFilters, setShowFilters] = useState(false);

  // Clases state
  const [showClasesModal, setShowClasesModal] = useState(false);
  const [availableClases, setAvailableClases] = useState([]);
  const [clasesSearch, setClasesSearch] = useState('');

  const fetchSocios = async () => {
    setLoading(true);
    try {
      const params = {};
      if (search) params.search = search;
      if (estadoCuentaFilter) params.estado_cuenta = estadoCuentaFilter;
      if (estadoFilter) params.estado = estadoFilter;
      if (sucursalFilter) params.sucursal_id = sucursalFilter;
      if (planFilter) params.plan_id = planFilter;
      const res = await api.get('/socios/', { params });
      setSocios(res.data);
    } catch { /* handle */ }
    setLoading(false);
  };

  const fetchPlanes = async () => {
    try {
      const res = await api.get('/planes/');
      setPlanes(res.data);
    } catch { /* handle */ }
  };

  const fetchSucursales = async () => {
    try {
      const res = await api.get('/sucursales/');
      setSucursales(res.data);
    } catch { /* handle */ }
  };

  useEffect(() => { fetchSocios(); }, [search, estadoCuentaFilter, estadoFilter, sucursalFilter, planFilter]);
  useEffect(() => { fetchPlanes(); fetchSucursales(); }, []);

  const openCreate = () => { setEditing(null); setForm(emptyForm); setError(null); setShowModal(true); };
  const openEdit = (socio) => {
    setEditing(socio);
    setForm({
      nombre: socio.nombre, apellido: socio.apellido, email: socio.email,
      telefono: socio.telefono || '', dni: socio.dni,
      fecha_nacimiento: socio.fecha_nacimiento || '',
      fecha_inicio: socio.fecha_inicio || '',
      sucursal_id: socio.sucursal_id || '',
      estado: socio.estado || 'activo',
      plan_id: socio.plan_id || '',
      monto_pago_inicial: '',
      metodo_pago: 'efectivo',
    });
    setError(null);
    setShowModal(true);
  };

  const handlePlanChange = (planId) => {
    const plan = planes.find(p => p.id === Number(planId));
    setForm({
      ...form,
      plan_id: planId,
      monto_pago_inicial: plan ? plan.precio : '',
    });
  };

  const selectedPlan = planes.find(p => p.id === Number(form.plan_id));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    // Limpieza de espacios
    const nombreVal = form.nombre.trim();
    const apellidoVal = form.apellido.trim();
    const dniVal = form.dni.trim();
    const telefonoVal = form.telefono.trim();
    const emailVal = form.email.trim();

    // Validar nombre
    if (nombreVal.length < 2 || nombreVal.length > 100) {
      setError("El nombre debe tener entre 2 y 100 caracteres.");
      return;
    }
    if (!/^[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ\s'-]+$/.test(nombreVal)) {
      setError("El nombre solo puede contener letras, espacios, guiones o apóstrofes.");
      return;
    }

    // Validar apellido
    if (apellidoVal.length < 2 || apellidoVal.length > 100) {
      setError("El apellido debe tener entre 2 y 100 caracteres.");
      return;
    }
    if (!/^[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ\s'-]+$/.test(apellidoVal)) {
      setError("El apellido solo puede contener letras, espacios, guiones o apóstrofes.");
      return;
    }

    // Validar DNI (solo si es nuevo socio, en edición está deshabilitado)
    if (!editing) {
      if (!/^\d{6,12}$/.test(dniVal)) {
        setError("El DNI debe contener entre 6 y 12 dígitos (solo números, sin puntos ni letras).");
        return;
      }
    }

    // Validar teléfono
    if (!/^[+\s()0-9-]{6,25}$/.test(telefonoVal)) {
      setError("El teléfono debe tener entre 6 y 25 caracteres (solo números, espacios, guiones, paréntesis o '+').");
      return;
    }

    // Validar email
    if (emailVal.length > 150) {
      setError("El correo electrónico no puede superar los 150 caracteres.");
      return;
    }

    // Validar monto de pago inicial (solo en creación y si hay un plan seleccionado)
    if (!editing && form.plan_id && selectedPlan) {
      const pInicialStr = form.monto_pago_inicial !== undefined && form.monto_pago_inicial !== null ? form.monto_pago_inicial.toString().trim() : "";
      if (pInicialStr !== "") {
        if (!/^\d+(\.\d+)?$/.test(pInicialStr)) {
          setError("El monto de pago inicial debe ser un número válido (sin letras).");
          return;
        }
        const pInicialVal = Number(pInicialStr);
        if (pInicialVal < 0) {
          setError("El monto de pago inicial no puede ser negativo.");
          return;
        }
        if (pInicialVal > selectedPlan.precio) {
          setError(`El monto de pago inicial ($${pInicialVal}) no puede superar el precio del plan ($${selectedPlan.precio}).`);
          return;
        }
      }
    }

    const payload = {
      ...form,
      nombre: nombreVal,
      apellido: apellidoVal,
      dni: dniVal,
      telefono: telefonoVal,
      email: emailVal,
      sucursal_id: form.sucursal_id ? Number(form.sucursal_id) : null
    };

    if (!payload.fecha_nacimiento) delete payload.fecha_nacimiento;
    if (!payload.fecha_inicio) delete payload.fecha_inicio;

    if (editing) {
      // En edición no enviamos campos de pago
      delete payload.monto_pago_inicial;
      delete payload.metodo_pago;
      payload.plan_id = payload.plan_id ? Number(payload.plan_id) : null;
    } else {
      // En creación
      payload.plan_id = payload.plan_id ? Number(payload.plan_id) : null;
      payload.monto_pago_inicial = payload.monto_pago_inicial ? Number(payload.monto_pago_inicial) : null;
      if (!payload.monto_pago_inicial && payload.monto_pago_inicial !== 0) delete payload.monto_pago_inicial;
    }

    try {
      if (editing) {
        await api.put(`/socios/${editing.id}`, payload);
      } else {
        await api.post('/socios/', payload);
      }
      setShowModal(false);
      fetchSocios();
    } catch (err) {
      const backendError = err.response?.data?.detail;
      if (Array.isArray(backendError)) {
        // Errores de validación de Pydantic
        setError(backendError.map(e => `${e.loc[e.loc.length - 1]}: ${e.msg}`).join(" | "));
      } else if (typeof backendError === 'string') {
        setError(backendError);
      } else {
        setError("Ocurrió un error al registrar el socio. Intente de nuevo.");
      }
    }
  };

  // Estado para el modal de confirmación de baja
  const [confirmBaja, setConfirmBaja] = useState(null); // socio object or null
  const [deletingId, setDeletingId] = useState(null); // para spinner en botón

  const handleDelete = async () => {
    if (!confirmBaja) return;
    setDeletingId(confirmBaja.id);
    try {
      await api.delete(`/socios/${confirmBaja.id}`);
      setConfirmBaja(null);
      fetchSocios();
    } catch (err) {
      alert('Error al dar de baja al socio. Intente nuevamente.');
    }
    setDeletingId(null);
  };

  const [profileSocio, setProfileSocio] = useState(null);
  const [socioPagos, setSocioPagos] = useState([]);
  const [loadingPagos, setLoadingPagos] = useState(false);
  const [allPagosLoaded, setAllPagosLoaded] = useState(false);

  const [socioRutinas, setSocioRutinas] = useState([]);
  const [loadingRutinas, setLoadingRutinas] = useState(false);

  const openProfile = async (socio) => {
    setProfileSocio(socio);
    setSocioPagos([]);
    setSocioRutinas([]);
    setAllPagosLoaded(false);
    setLoadingPagos(true);
    setLoadingRutinas(true);
    try {
      const [resPagos, resRutinas] = await Promise.all([
        api.get(`/pagos/?socio_id=${socio.id}&limit=10`),
        api.get(`/rutinas/socio/${socio.id}`)
      ]);
      setSocioPagos(resPagos.data);
      if (resPagos.data.length < 10) setAllPagosLoaded(true);
      setSocioRutinas(resRutinas.data);
    } catch { /* handle */ }
    setLoadingPagos(false);
    setLoadingRutinas(false);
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

  // Helper para mostrar montos parciales
  const getPagoInfo = (monto, plan) => {
    if (!plan) return null;
    const diff = plan.precio - Number(monto);
    if (diff > 0) return { faltante: diff, completo: false };
    return { faltante: 0, completo: true };
  };

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'nombre', label: 'Nombre', render: (r) => `${r.nombre} ${r.apellido}` },
    { key: 'dni', label: 'DNI' },
    { key: 'email', label: 'Email' },
    { key: 'telefono', label: 'Teléfono' },
    {
      key: 'sucursal', label: 'Sucursal', render: (r) => {
        if (!r.sucursal_id) return <span className="text-gray-500 italic">Sin sucursal</span>;
        const s = sucursales.find(s => s.id === r.sucursal_id);
        return s ? s.nombre : 'Desconocida';
      },
      sortValue: (r) => {
        if (!r.sucursal_id) return '';

        const s = sucursales.find(s => s.id === r.sucursal_id);
        return s ? s.nombre : 'Desconocida';
      }
    },
    { key: 'estado_cuenta', label: 'Cuenta', render: (r) => estadoCuentaBadge(r.estado_cuenta) },
    { key: 'estado', label: 'Socio', render: (r) => estadoBadge(r.estado) },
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

        {/* Filters */}
        <div className="mb-6 flex flex-col gap-4">
          <div className="flex gap-2">
            <input
              type="text" placeholder="Buscar por nombre, DNI o email..."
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
              <label className="label text-xs">Estado de Pago</label>
              <select
                className="input-field"
                value={estadoCuentaFilter}
                onChange={(e) => setEstadoCuentaFilter(e.target.value)}
              >
                <option value="">Todos los Estados</option>
                <option value="Al día">Al Día</option>
                <option value="Por vencer">Por Vencer</option>
                <option value="Pago Incompleto">Pago Incompleto</option>
                <option value="Vencida">Vencida</option>
                <option value="En Deuda">En Deuda</option>
              </select>
            </div>
            <div>
              <label className="label text-xs">Estado de Socio</label>
              <select
                className="input-field"
                value={estadoFilter}
                onChange={(e) => setEstadoFilter(e.target.value)}
              >
                <option value="">Todos (Estado Socio)</option>
                <option value="activo">Activo</option>
                <option value="inactivo">Inactivo</option>
                <option value="suspendido">Suspendido</option>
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
            <div>
              <label className="label text-xs">Plan de Cuota</label>
              <select
                className="input-field"
                value={planFilter}
                onChange={(e) => setPlanFilter(e.target.value)}
              >
                <option value="">Todos los Planes</option>
                {planes.map(p => <option key={p.id} value={p.id}>{p.nombre}</option>)}
              </select>
            </div>

            {(search || estadoCuentaFilter || estadoFilter || sucursalFilter || planFilter) && (
              <div className="col-span-1 sm:col-span-2 md:col-span-4 flex justify-end">
                <button
                  onClick={() => { setSearch(''); setEstadoCuentaFilter(''); setEstadoFilter(''); setSucursalFilter(''); setPlanFilter(''); }}
                  className="text-red-400 hover:bg-red-500/10 px-4 py-2 rounded-lg border border-red-500/20 text-sm whitespace-nowrap transition-colors flex items-center gap-2"
                >
                  <Trash2 className="w-4 h-4" /> Limpiar Filtros
                </button>
              </div>
            )}
          </div>
        </div>

        <DataTable
          columns={columns} data={socios} loading={loading}
          emptyMsg="No se encontraron socios"
          actions={(row) => (
            <button onClick={() => openProfile(row)} className="btn-secondary py-1 px-3 text-sm">Ver Detalle</button>
          )}
        />

      </div>

      {/* Profile Modal */}
      {profileSocio && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-2xl p-6 animate-fade-in max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="text-2xl font-bold text-gray-100">
                  Detalle de Socio: {profileSocio.nombre} {profileSocio.apellido}
                </h2>
                <div className="flex items-center gap-3 mt-2">
                  <span className="text-gray-400 text-sm">ID: {profileSocio.id}</span>
                  {estadoBadge(profileSocio.estado)}
                  {estadoCuentaBadge(profileSocio.estado_cuenta)}
                </div>
              </div>
              <button onClick={() => setProfileSocio(null)} className="text-gray-400 hover:text-white">&times;</button>
            </div>

            {/* Datos del Socio */}
            <div className="bg-surface-800/80 border border-gray-700/50 rounded-lg p-5 mb-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold text-gray-200">Información Personal</h3>
                <div className="flex gap-2">
                  <button onClick={() => { setProfileSocio(null); openEdit(profileSocio); }} className="btn-secondary py-1 px-3 text-sm flex items-center gap-1"><Pencil className="w-4 h-4" /> Editar</button>
                  <button onClick={() => { setProfileSocio(null); setConfirmBaja(profileSocio); }} className="bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20 py-1 px-3 rounded text-sm transition-colors flex items-center gap-1"><Trash2 className="w-4 h-4" /> Baja</button>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div><span className="text-gray-500 block mb-0.5">DNI</span> <span className="text-gray-200">{profileSocio.dni}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Email</span> <span className="text-gray-200">{profileSocio.email}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Teléfono</span> <span className="text-gray-200">{profileSocio.telefono}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Nacimiento</span> <span className="text-gray-200">{profileSocio.fecha_nacimiento ? new Date(profileSocio.fecha_nacimiento.includes('T') ? profileSocio.fecha_nacimiento : profileSocio.fecha_nacimiento + 'T00:00:00').toLocaleDateString() : 'N/A'}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Sucursal</span> <span className="text-gray-200">{profileSocio.sucursal_id ? (sucursales.find(s => s.id === profileSocio.sucursal_id)?.nombre || 'Desconocida') : 'Sin asignar'}</span></div>
                <div><span className="text-gray-500 block mb-0.5">Plan actual</span> <span className="text-gray-200">{profileSocio.plan_id ? (planes.find(p => p.id === profileSocio.plan_id)?.nombre || 'Desconocido') : 'Sin plan'}</span></div>
              </div>
            </div>

            {/* Clases Inscriptas */}
            <div className="bg-surface-800/80 border border-gray-700/50 rounded-lg p-5 mb-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold text-gray-200">Clases Inscriptas</h3>
                <button onClick={() => {
                  api.get('/clases/').then(res => setAvailableClases(res.data));
                  setShowClasesModal(true);
                }} className="btn-primary py-1 px-3 text-sm">+ Inscribirse a Clase</button>
              </div>

              {!profileSocio.clases || profileSocio.clases.length === 0 ? (
                <p className="text-gray-500 italic">No está inscripto a ninguna clase.</p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {profileSocio.clases.map(c => (
                    <div key={c.id} className="bg-surface-700 p-3 rounded flex justify-between items-center border border-gray-600/50">
                      <div>
                        <p className="font-medium text-gray-200">{c.especialidad}</p>
                        <p className="text-xs text-gray-400">Prof: {c.profesor ? c.profesor.nombre + ' ' + c.profesor.apellido : 'N/A'}</p>
                      </div>
                      <button
                        onClick={async () => {
                          if (!confirm("¿Seguro que deseas salir de esta clase?")) return;
                          try {
                            await api.delete(`/clases/${c.id}/socios/${profileSocio.id}`);
                            fetchSocios();
                            setProfileSocio({ ...profileSocio, clases: profileSocio.clases.filter(cl => cl.id !== c.id) });
                          } catch (e) { alert("Error al salir de la clase"); }
                        }}
                        className="bg-red-500/10 text-red-400 hover:bg-red-500/20 px-2 py-1 rounded text-xs transition-colors border border-red-500/20"
                      >
                        Salir
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Rutinas Asignadas */}
            <div className="bg-surface-800/80 border border-gray-700/50 rounded-lg p-5 mb-6">
              <h3 className="text-lg font-semibold text-gray-200 mb-4">Rutinas Asignadas</h3>

              {loadingRutinas ? (
                <p className="text-gray-400">Cargando rutinas...</p>
              ) : socioRutinas.length === 0 ? (
                <p className="text-gray-500 italic">No tiene rutinas asignadas.</p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {socioRutinas.map(r => (
                    <div key={r.id} className="bg-surface-700 p-3 rounded flex flex-col border border-gray-600/50">
                      <div className="flex justify-between items-start mb-1">
                        <span className="font-medium text-gray-200">{r.nombre}</span>
                        <span className={`text-xs px-2 py-0.5 rounded ${r.estado === 'activa' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-gray-500/20 text-gray-400'}`}>
                          {r.estado}
                        </span>
                      </div>
                      {r.descripcion && <p className="text-xs text-gray-400 line-clamp-2">{r.descripcion}</p>}
                    </div>
                  ))}
                </div>
              )}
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
                        {p.observaciones && <p className="text-xs text-amber-400 mt-1">{p.observaciones}</p>}
                      </div>
                      <div>
                        <span className={`px-2 py-1 text-xs rounded-full ${p.estado === 'confirmado' ? 'bg-green-500/20 text-green-400' :
                          p.estado === 'rechazado' ? 'bg-red-500/20 text-red-400' :
                            p.estado === 'parcial' ? 'bg-orange-500/20 text-orange-400' :
                              'bg-yellow-500/20 text-yellow-400'
                          }`}>
                          {p.estado === 'parcial' ? 'Pago Parcial' : p.estado}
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

      {/* Edit/Create Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
          <div className="card w-full max-w-lg p-5 animate-fade-in max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold text-gray-100 mb-4">
              {editing ? 'Editar Socio' : 'Nuevo Socio'}
            </h2>
            {error && (
              <div className="bg-red-500/10 border border-red-500/20 text-red-400 text-sm rounded-lg p-3 mb-4 animate-fade-in flex items-start gap-2">
                <span className="mt-0.5"><AlertTriangle className="w-4 h-4" /></span>
                <span>{error}</span>
              </div>
            )}
            <form onSubmit={handleSubmit} className="space-y-3">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="label !mb-0">Nombre</label>
                    <span className={`text-xs tabular-nums ${form.nombre.length >= 100 ? 'text-red-400' : form.nombre.length >= 80 ? 'text-amber-400' : 'text-gray-500'}`}>
                      {form.nombre.length} / 100
                    </span>
                  </div>
                  <input
                    className="input-field"
                    value={form.nombre}
                    onChange={(e) => setForm({ ...form, nombre: e.target.value.replace(/[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ\s'-]/g, '') })}
                    maxLength={100}
                    required
                  />
                </div>
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="label !mb-0">Apellido</label>
                    <span className={`text-xs tabular-nums ${form.apellido.length >= 100 ? 'text-red-400' : form.apellido.length >= 80 ? 'text-amber-400' : 'text-gray-500'}`}>
                      {form.apellido.length} / 100
                    </span>
                  </div>
                  <input
                    className="input-field"
                    value={form.apellido}
                    onChange={(e) => setForm({ ...form, apellido: e.target.value.replace(/[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ\s'-]/g, '') })}
                    maxLength={100}
                    required
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="label !mb-0">DNI</label>
                    <span className={`text-xs tabular-nums ${form.dni.length >= 12 ? 'text-red-400' : form.dni.length >= 6 ? 'text-emerald-400' : 'text-gray-500'}`}>
                      {form.dni.length} / 12
                    </span>
                  </div>
                  <input
                    className="input-field"
                    value={form.dni}
                    onChange={(e) => setForm({ ...form, dni: e.target.value.replace(/\D/g, '') })}
                    maxLength={12}
                    required
                    disabled={!!editing}
                  />
                </div>
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="label !mb-0">Teléfono</label>
                    <span className={`text-xs tabular-nums ${form.telefono.length >= 25 ? 'text-red-400' : form.telefono.length >= 20 ? 'text-amber-400' : 'text-gray-500'}`}>
                      {form.telefono.length} / 25
                    </span>
                  </div>
                  <input
                    className="input-field"
                    value={form.telefono}
                    onChange={(e) => setForm({ ...form, telefono: e.target.value.replace(/[^0-9+\s()-]/g, '') })}
                    maxLength={25}
                    required
                  />
                </div>
              </div>
              <div>
                <div className="flex justify-between items-center mb-1">
                  <label className="label !mb-0">Email</label>
                  <span className={`text-xs tabular-nums ${form.email.length >= 150 ? 'text-red-400' : form.email.length >= 120 ? 'text-amber-400' : 'text-gray-500'}`}>
                    {form.email.length} / 150
                  </span>
                </div>
                <input
                  type="email"
                  className="input-field"
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  maxLength={150}
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Fecha de Nacimiento</label>
                  <input type="date" className="input-field" value={form.fecha_nacimiento} onChange={(e) => setForm({ ...form, fecha_nacimiento: e.target.value })} required />
                </div>
                <div>
                  <label className="label">Fecha Inicio (Cuota)</label>
                  <input type="date" className="input-field" value={form.fecha_inicio} onChange={(e) => setForm({ ...form, fecha_inicio: e.target.value })} required />
                </div>
              </div>

              {/* Plan de Cuota y Sucursal */}
              <div className="border-t border-gray-700/50 pt-3 mt-1 grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Plan de Cuota</label>
                  <select className="input-field" value={form.plan_id} onChange={(e) => handlePlanChange(e.target.value)} required>
                    <option value="">Seleccionar plan...</option>
                    {planes.map((p) => <option key={p.id} value={p.id}>{p.nombre} — {p.meses} mes(es) — ${Number(p.precio).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</option>)}
                  </select>
                </div>
                <div>
                  <label className="label">Sucursal</label>
                  <select className="input-field" value={form.sucursal_id} onChange={(e) => setForm({ ...form, sucursal_id: e.target.value })}>
                    <option value="">Sin asignar / Opcional</option>
                    {sucursales.map((s) => <option key={s.id} value={s.id}>{s.nombre}</option>)}
                  </select>
                </div>
              </div>

              {/* Pago Inicial — solo en creación y con plan seleccionado */}
              {!editing && form.plan_id && selectedPlan && (
                <div className="bg-surface-800/50 border border-gray-700/50 rounded-lg p-4 space-y-3">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-semibold text-gray-200 flex items-center gap-2"><CreditCard className="w-4 h-4" /> Pago Inicial</h3>
                    <span className="text-xs text-gray-400">Precio del plan: <span className="text-primary-400 font-semibold">${Number(selectedPlan.precio).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span></span>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="label">Monto a Pagar ($)</label>
                      <input
                        type="number" step="0.01" min="0" max={selectedPlan.precio}
                        className="input-field"
                        value={form.monto_pago_inicial}
                        onChange={(e) => {
                          const val = e.target.value;
                          if (val !== '' && Number(val) > selectedPlan.precio) {
                            setForm({ ...form, monto_pago_inicial: selectedPlan.precio.toString() });
                          } else {
                            setForm({ ...form, monto_pago_inicial: val });
                          }
                        }}
                        placeholder="0.00"
                      />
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

                  {/* Indicador de estado del pago */}
                  {(() => {
                    const monto = Number(form.monto_pago_inicial) || 0;
                    const precio = selectedPlan.precio;
                    if (monto <= 0) {
                      return (
                        <div className="flex items-center gap-2 text-sm bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
                          <span className="text-red-400 flex items-center gap-2"><AlertTriangle className="w-4 h-4" /> Sin pago: el socio quedará en deuda por ${Number(precio).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span>
                        </div>
                      );
                    } else if (monto < precio) {
                      const faltante = precio - monto;
                      const pctPaid = Math.round(monto / precio * 100);
                      return (
                        <div className="space-y-2">
                          <div className="flex items-center gap-2 text-sm bg-orange-500/10 border border-orange-500/20 rounded-lg px-3 py-2">
                            <span className="text-orange-400 flex items-center gap-2"><AlertTriangle className="w-4 h-4" /> Pago parcial — Faltante: ${Number(faltante).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</span>
                          </div>
                          <div className="w-full bg-surface-700 rounded-full h-2">
                            <div className="bg-gradient-to-r from-orange-500 to-amber-400 h-2 rounded-full transition-all duration-500" style={{ width: `${pctPaid}%` }}></div>
                          </div>
                          <p className="text-xs text-gray-500 text-right">{pctPaid}% abonado</p>
                        </div>
                      );
                    } else {
                      return (
                        <div className="flex items-center gap-2 text-sm bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-2">
                          <span className="text-emerald-400 flex items-center gap-2"><CheckCircle2 className="w-4 h-4" /> Cuota completa — El socio quedará al día</span>
                        </div>
                      );
                    }
                  })()}
                </div>
              )}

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

      {/* Modal Confirmación de Baja */}
      {confirmBaja && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-[110] p-4">
          <div className="card w-full max-w-md p-6 animate-fade-in border border-red-500/30">
            {/* Header */}
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 rounded-full bg-red-500/20 flex items-center justify-center flex-shrink-0">
                <AlertTriangle className="w-6 h-6 text-red-500" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-100">Confirmar Baja de Socio</h2>
                <p className="text-sm text-gray-400">Esta acción no se puede deshacer</p>
              </div>
            </div>

            {/* Socio Info */}
            <div className="bg-surface-800/80 border border-gray-700/50 rounded-lg p-4 mb-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-red-500/10 flex items-center justify-center">
                  <span className="text-lg font-bold text-red-400">
                    {confirmBaja.nombre?.charAt(0)}{confirmBaja.apellido?.charAt(0)}
                  </span>
                </div>
                <div>
                  <p className="font-semibold text-gray-100">{confirmBaja.nombre} {confirmBaja.apellido}</p>
                  <p className="text-sm text-gray-400">DNI: {confirmBaja.dni} · {confirmBaja.email}</p>
                </div>
              </div>
            </div>

            {/* Warning */}
            <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 mb-5">
              <p className="text-sm text-red-300 leading-relaxed">
                Al confirmar, se eliminará <span className="font-bold">permanentemente</span> al socio junto con <span className="font-bold">todos sus registros</span>: pagos, rutinas y cualquier dato asociado.
              </p>
            </div>

            {/* Actions */}
            <div className="flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setConfirmBaja(null)}
                className="btn-secondary"
                disabled={!!deletingId}
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleDelete}
                disabled={!!deletingId}
                className="px-4 py-2 rounded-lg text-sm font-semibold bg-red-600 hover:bg-red-500 text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {deletingId ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    Eliminando...
                  </>
                ) : (
                  'Confirmar Baja'
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal Inscripción a Clases */}
      {showClasesModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-[110] p-4">
          <div className="card w-full max-w-2xl p-6 animate-fade-in border border-gray-700/50">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-bold text-gray-100">Clases Disponibles</h2>
              <button onClick={() => setShowClasesModal(false)} className="text-gray-400 hover:text-white text-xl">&times;</button>
            </div>

            <div className="mb-4">
              <input
                type="text" placeholder="Filtrar por especialidad o profesor..."
                value={clasesSearch} onChange={(e) => setClasesSearch(e.target.value)}
                className="input-field w-full"
              />
            </div>

            <div className="max-h-[60vh] overflow-y-auto space-y-3 pr-2">
              {availableClases
                .filter(c =>
                  c.especialidad.toLowerCase().includes(clasesSearch.toLowerCase()) ||
                  (c.profesor && c.profesor.nombre.toLowerCase().includes(clasesSearch.toLowerCase()))
                )
                .map(c => {
                  const isFull = c.inscriptos_count >= c.cupo_maximo;
                  const alreadyIn = profileSocio.clases?.some(cl => cl.id === c.id);

                  return (
                    <div key={c.id} className="bg-surface-700/80 p-4 rounded-lg flex justify-between items-center border border-gray-600/50 hover:border-primary-500/30 transition-colors">
                      <div>
                        <h3 className="text-lg font-bold text-gray-100">{c.especialidad}</h3>
                        <p className="text-sm text-gray-400 mt-1">
                          Profesor: <span className="text-gray-300">{c.profesor ? c.profesor.nombre + ' ' + c.profesor.apellido : 'N/A'}</span>
                        </p>
                        <p className="text-sm mt-1">
                          Cupo: <span className={isFull ? 'text-red-400 font-bold' : 'text-emerald-400'}>{c.inscriptos_count} / {c.cupo_maximo}</span>
                        </p>
                      </div>
                      <div>
                        {alreadyIn ? (
                          <span className="bg-primary-500/20 text-primary-400 px-3 py-1 rounded text-sm border border-primary-500/30">Ya Inscripto</span>
                        ) : (
                          <button
                            disabled={isFull}
                            onClick={async () => {
                              try {
                                await api.post(`/clases/${c.id}/socios/${profileSocio.id}`);
                                fetchSocios();
                                setProfileSocio({ ...profileSocio, clases: [...(profileSocio.clases || []), c] });
                                setShowClasesModal(false);
                              } catch (e) {
                                alert(e.response?.data?.detail || "Error al inscribirse a la clase");
                              }
                            }}
                            className={`px-4 py-2 rounded text-sm font-semibold transition-colors ${isFull ? 'bg-gray-600 text-gray-400 cursor-not-allowed' : 'btn-primary'
                              }`}
                          >
                            Unirme
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}

              {availableClases.length === 0 && !loading && (
                <p className="text-center text-gray-500 py-8">No hay clases registradas.</p>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
