import { useEffect, useState } from 'react';
import api from '../api/axiosConfig';
import { useAuth } from '../context/AuthContext';
import { Users, CreditCard, UserCog, Dumbbell, ClipboardList } from 'lucide-react';

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState({ socios: 0, pagos: 0, entrenadores: 0, misAlumnos: 0, plantillas: 0 });
  const [cuotas, setCuotas] = useState([]);
  const [loadingCuotas, setLoadingCuotas] = useState(true);
  const [clasesAsignadas, setClasesAsignadas] = useState([]);

  useEffect(() => {
    let intervalId;
    const fetchStats = async () => {
      try {
        const reqs = [
          api.get('/socios/', { params: { t: Date.now() } }).catch(() => ({ data: [] })),
          api.get('/socios/estado-cuotas', { params: { t: Date.now() } }).catch(() => ({ data: [] }))
        ];

        if (user?.rol === 'admin') {
          reqs.push(api.get('/pagos/', { params: { t: Date.now() } }).catch(() => ({ data: [] })));
          reqs.push(api.get('/admin/', { params: { t: Date.now() } }).catch(() => ({ data: [] })));
        } else {
          reqs.push(api.get('/rutinas/plantillas', { params: { t: Date.now() } }).catch(() => ({ data: [] })));
          reqs.push(api.get('/clases/', { params: { t: Date.now() } }).catch(() => ({ data: [] })));
        }

        const responses = await Promise.all(reqs);
        
        const sociosData = responses[0].data || [];
        const cuotasData = responses[1].data || [];
        
        let pagosDelMes = [];
        let entrenadoresActivos = 0;
        let plantillasCount = 0;

        if (user?.rol === 'admin') {
          const pagosData = responses[2].data || [];
          const adminData = responses[3].data || [];
          
          const today = new Date();
          pagosDelMes = pagosData.filter(p => {
            if (!p.fecha_pago) return false;
            const pDate = new Date(p.fecha_pago.includes('T') ? p.fecha_pago : p.fecha_pago + 'T00:00:00');
            return pDate.getMonth() === today.getMonth() && pDate.getFullYear() === today.getFullYear();
          });
          entrenadoresActivos = adminData.filter(a => a.activo).length;
        } else {
          const plantillasData = responses[2].data || [];
          plantillasCount = plantillasData.length;
          const clasesData = responses[3]?.data || [];
          setClasesAsignadas(clasesData.filter(c => c.profesor_id === user?.id));
        }

        setStats({
          socios: sociosData.filter(s => s.estado === 'activo').length,
          pagos: pagosDelMes.length,
          entrenadores: entrenadoresActivos,
          misAlumnos: sociosData.filter(s => s.profesor_id === user?.id).length,
          plantillas: plantillasCount,
        });
        
        // Sort cuotas: en_deuda first, then vencido, then pago_incompleto, then por_vencer, then al_dia
        let sortedCuotas = cuotasData.sort((a, b) => {
          const order = { en_deuda: 0, vencido: 1, pago_incompleto: 2, por_vencer: 3, al_dia: 4 };
          const aOrder = order[a.estado_cuota] !== undefined ? order[a.estado_cuota] : 99;
          const bOrder = order[b.estado_cuota] !== undefined ? order[b.estado_cuota] : 99;
          return aOrder - bOrder;
        });
        
        if (user?.rol !== 'admin') {
           // Solo ver estado de cuotas de mis propios alumnos
           sortedCuotas = sortedCuotas.filter(c => {
              const s = sociosData.find(socio => socio.id === c.id);
              return s && s.profesor_id === user?.id;
           });
        }
        
        setCuotas(sortedCuotas);
      } catch (error) {
        console.error('Error fetching dashboard stats:', error);
      } finally {
        setLoadingCuotas(false);
      }
    };
    
    // Carga inicial
    fetchStats();
    
    // Polling en tiempo real (cada 2 segundos)
    intervalId = setInterval(fetchStats, 2000);
    
    return () => clearInterval(intervalId);
  }, []);

  const adminCards = [
    { label: 'Socios Activos',  value: stats.socios,       icon: <Users className="w-8 h-8" />, color: 'from-primary-600 to-primary-400' },
    { label: 'Pagos del Mes', value: stats.pagos,      icon: <CreditCard className="w-8 h-8" />, color: 'from-emerald-600 to-emerald-400' },
    { label: 'Personal Activo',     value: stats.entrenadores, icon: <UserCog className="w-8 h-8" />, color: 'from-amber-600 to-amber-400' },
  ];

  const entrenadorCards = [
    { label: 'Socios Activos (Gimnasio)',  value: stats.socios,       icon: <Users className="w-8 h-8" />, color: 'from-primary-600 to-primary-400' },
    { label: 'Mis Alumnos', value: stats.misAlumnos,      icon: <Dumbbell className="w-8 h-8" />, color: 'from-emerald-600 to-emerald-400' },
    { label: 'Plantillas de Rutinas',     value: stats.plantillas, icon: <ClipboardList className="w-8 h-8" />, color: 'from-amber-600 to-amber-400' },
  ];

  const cards = user?.rol === 'admin' ? adminCards : entrenadorCards;

  const getProgressColor = (pct) => {
    if (pct >= 100) return 'from-emerald-500 to-emerald-400';
    if (pct >= 50) return 'from-amber-500 to-yellow-400';
    return 'from-red-500 to-orange-400';
  };

  return (
    <div className="animate-fade-in">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">Dashboard</h1>
        <p className="text-gray-500 mt-1">Resumen general del sistema</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {cards.map((card) => (
          <div key={card.label} className="card group hover:scale-[1.02] transition-transform duration-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400 font-medium">{card.label}</p>
                <p className={`text-3xl font-bold mt-2 bg-gradient-to-r ${card.color} bg-clip-text text-transparent`}>
                  {card.value}
                </p>
              </div>
              <div className="flex items-center justify-center opacity-60 group-hover:opacity-100 transition-opacity">
                {card.icon}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Mis Clases Asignadas (Entrenador) */}
      {user?.rol !== 'admin' && (
        <div className="mt-8 mb-8 animate-fade-in" style={{ animationDelay: '0.1s' }}>
          <h2 className="text-xl font-bold text-gray-100 mb-4">Mis Clases Asignadas</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {clasesAsignadas.length === 0 ? (
              <p className="text-gray-500 italic col-span-full">No tienes clases asignadas.</p>
            ) : (
              clasesAsignadas.map(c => (
                <div key={c.id} className="card p-4 flex flex-col justify-between border border-gray-700/50 hover:border-primary-500/50 transition-colors">
                  <div>
                    <h3 className="font-bold text-lg text-gray-200">{c.especialidad}</h3>
                    <p className="text-gray-400 text-sm mt-1">Alumnos inscriptos:</p>
                  </div>
                  <div className="mt-3 flex items-center justify-between">
                    <span className={`text-xl font-bold ${c.inscriptos_count >= c.cupo_maximo ? 'text-red-400' : 'text-emerald-400'}`}>
                      {c.inscriptos_count} / {c.cupo_maximo}
                    </span>
                    {c.inscriptos_count >= c.cupo_maximo && (
                      <span className="badge-danger text-xs">Cupo Lleno</span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Seguimiento de Cuotas */}
      <div className="mt-8 mb-8 animate-fade-in" style={{ animationDelay: '0.1s' }}>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-100">{user?.rol === 'admin' ? 'Seguimiento de Cuotas (Socios Activos)' : 'Seguimiento de Cuotas (Mis Alumnos)'}</h2>
        </div>
        <div className="card overflow-hidden p-0 border-gray-700/50">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-surface-900/50 border-b border-gray-700/50">
                  <th className="p-4 text-sm font-semibold text-gray-300">Socio</th>
                  <th className="p-4 text-sm font-semibold text-gray-300">Vencimiento</th>
                  <th className="p-4 text-sm font-semibold text-gray-300">Estado</th>
                  <th className="p-4 text-sm font-semibold text-gray-300 min-w-[220px]">Progreso de Pago</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700/50">
                {loadingCuotas ? (
                  <tr><td colSpan="4" className="p-8 text-center"><div className="w-6 h-6 mx-auto border-2 border-primary-500 border-t-transparent rounded-full animate-spin" /></td></tr>
                ) : cuotas.length === 0 ? (
                  <tr><td colSpan="4" className="p-8 text-center text-gray-500">No hay socios registrados para el seguimiento</td></tr>
                ) : (
                  cuotas.map((c) => {
                    const pct = c.porcentaje_pagado || 0;
                    return (
                      <tr key={c.id} className="hover:bg-surface-700/30 transition-colors">
                        <td className="p-4 font-medium text-gray-200">{c.nombre} {c.apellido}</td>
                        <td className="p-4 text-gray-400">
                          {c.fecha_vencimiento_actual ? new Date(c.fecha_vencimiento_actual.includes('T') ? c.fecha_vencimiento_actual : c.fecha_vencimiento_actual + 'T00:00:00').toLocaleDateString('es-AR') : '-'}
                        </td>
                        <td className="p-4">
                          {c.estado_cuota === 'al_dia' && <span className="badge-success">Al Día</span>}
                          {c.estado_cuota === 'pago_incompleto' && <span className="bg-orange-500/20 text-orange-400 text-xs font-bold px-2 py-1 rounded-full border border-orange-500/30">Pago Incompleto</span>}
                          {c.estado_cuota === 'por_vencer' && <span className="badge-warning">Por Vencer</span>}
                          {c.estado_cuota === 'vencido' && <span className="badge-danger">Vencida</span>}
                          {c.estado_cuota === 'en_deuda' && <span className="badge-danger bg-red-500/20 text-red-400 border border-red-500/30">En Deuda</span>}
                        </td>
                        <td className="p-4">
                          {c.plan_precio > 0 ? (
                            <div className="space-y-1">
                              <div className="flex items-center gap-2">
                                <div className="flex-1 bg-surface-700 rounded-full h-2.5 overflow-hidden">
                                  <div
                                    className={`bg-gradient-to-r ${getProgressColor(pct)} h-2.5 rounded-full transition-all duration-700 ease-out`}
                                    style={{ width: `${Math.min(pct, 100)}%` }}
                                  />
                                </div>
                                <span className={`text-xs font-bold min-w-[38px] text-right ${pct >= 100 ? 'text-emerald-400' : pct >= 50 ? 'text-amber-400' : 'text-red-400'}`}>
                                  {pct}%
                                </span>
                              </div>
                              {c.monto_faltante > 0 && (
                                <p className="text-xs text-red-400">Falta: ${Number(c.monto_faltante).toLocaleString('es-AR', { minimumFractionDigits: 2 })}</p>
                              )}
                            </div>
                          ) : (
                            <span className="text-gray-600 text-xs italic">Sin plan</span>
                          )}
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
