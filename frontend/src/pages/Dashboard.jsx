import { useEffect, useState } from 'react';
import api from '../api/axiosConfig';
import { useAuth } from '../context/AuthContext';
import { Users, TrendingUp, DollarSign, Activity, AlertTriangle } from 'lucide-react';
import KPICard from '../components/dashboard/KPICard';
import EstadoCuotaChart from '../components/dashboard/EstadoCuotaChart';
import SociosChart from '../components/dashboard/SociosChart';
import FacturacionChart from '../components/dashboard/FacturacionChart';

export default function Dashboard() {
  const { user } = useAuth();
  
  const [kpis, setKpis] = useState(null);
  const [chartsData, setChartsData] = useState(null);
  const [sucursales, setSucursales] = useState([]);
  
  // Filters
  const [selectedSucursal, setSelectedSucursal] = useState('');
  const [selectedMes, setSelectedMes] = useState(''); // YYYY-MM format
  
  const [loading, setLoading] = useState(true);

  // Load Sucursales for the filter
  useEffect(() => {
    const fetchSucursales = async () => {
      try {
        const res = await api.get('/sucursales/');
        setSucursales(res.data);
      } catch (error) {
        console.error("Error fetching sucursales:", error);
      }
    };
    fetchSucursales();
  }, []);

  // Fetch Dashboard Data
  useEffect(() => {
    let intervalId;
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        const params = {};
        if (selectedSucursal) params.sucursal_id = selectedSucursal;
        if (selectedMes) params.mes = selectedMes;

        const [kpisRes, chartsRes] = await Promise.all([
          api.get('/api/dashboard/kpis', { params }),
          api.get('/api/dashboard/charts', { params })
        ]);

        if (kpisRes.data) setKpis(kpisRes.data);
        if (chartsRes.data) setChartsData(chartsRes.data);

      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchDashboardData();
    intervalId = setInterval(fetchDashboardData, 10000); // Polling every 10s
    
    return () => clearInterval(intervalId);
  }, [selectedSucursal, selectedMes]);

  // Generate last 12 months for the month selector
  const generateMonthOptions = () => {
    const options = [];
    const today = new Date();
    for (let i = 0; i < 12; i++) {
      const d = new Date(today.getFullYear(), today.getMonth() - i, 1);
      const val = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
      const label = d.toLocaleDateString('es-AR', { month: 'long', year: 'numeric' });
      options.push({ value: val, label: label.charAt(0).toUpperCase() + label.slice(1) });
    }
    return options;
  };

  const SimpleCard = ({ value, label, subtitle }) => (
    <div className="bg-surface-800 border border-surface-700/50 p-4 rounded-lg flex flex-col justify-center items-center text-center">
      <div className="text-3xl font-bold text-primary-400 mb-1">{value}</div>
      <div className="text-xs text-surface-200">{label}</div>
      {subtitle && <div className="text-[10px] text-surface-700 mt-1">{subtitle}</div>}
    </div>
  );

  return (
    <div className="animate-fade-in pb-10">
      
      {/* Top Filters */}
      <div className="flex flex-col md:flex-row justify-center gap-6 mb-6">
        <div className="flex flex-col items-center">
          <label className="text-primary-400 font-bold text-sm mb-1">Sucursal</label>
          <select 
            className="input-field w-48 text-center"
            value={selectedSucursal}
            onChange={(e) => setSelectedSucursal(e.target.value)}
          >
            <option value="">Todas</option>
            {sucursales.map(s => (
              <option key={s.id} value={s.id}>{s.nombre}</option>
            ))}
          </select>
        </div>
        <div className="flex flex-col items-center">
          <label className="text-primary-400 font-bold text-sm mb-1">Mes</label>
          <select 
            className="input-field w-48 text-center"
            value={selectedMes}
            onChange={(e) => setSelectedMes(e.target.value)}
          >
            <option value="">Todos</option>
            {generateMonthOptions().map(o => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
      </div>

      {loading && !kpis && (
         <div className="flex justify-center items-center h-64">
           <div className="w-12 h-12 border-4 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
         </div>
      )}

      {kpis && chartsData && (
        <div className="flex flex-col gap-4">
          
          {/* Main Grid: Left Cards | Center Chart | Right Cards */}
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            
            {/* Left Column Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-1 gap-4">
              <SimpleCard 
                value={`${kpis.aumento_fact_mom > 0 ? '+' : ''}${kpis.aumento_fact_mom.toLocaleString('es-AR')}%`} 
                label="Aumento Fact. MoM %" 
              />
              <SimpleCard 
                value={`${kpis.crec_neto_socios > 0 ? '+' : ''}${kpis.crec_neto_socios}`} 
                label="Crec. Neto Socios del Mes" 
              />
              <SimpleCard 
                value={kpis.total_socios} 
                label="Total Socios" 
              />
              <SimpleCard 
                value={`$${kpis.ltv.toLocaleString('es-AR', {maximumFractionDigits:0})}`} 
                label="Life time value" 
              />
            </div>

            {/* Center Chart */}
            <div className="col-span-1 lg:col-span-2">
              <EstadoCuotaChart data={chartsData.estado_cuotas} />
            </div>

            {/* Right Column Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-1 gap-4">
              <SimpleCard 
                value={`$${kpis.cuota_promedio.toLocaleString('es-AR', {maximumFractionDigits:0})}`} 
                label="Cuota Promedio" 
              />
              <SimpleCard 
                value={kpis.cuotas_impagas} 
                label="Cuotas Impagas" 
              />
              <SimpleCard 
                value={`${kpis.tasa_morosidad.toLocaleString('es-AR')}%`} 
                label="Tasa de Morosidad" 
              />
              <SimpleCard 
                value={`$${(kpis.mrr_esperado / 1000000).toLocaleString('es-AR', {maximumFractionDigits:2})} mill.`} 
                label="MRR Esperado" 
              />
            </div>
          </div>

          {/* Bottom Grid: Socios Chart | Facturación Chart */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-2">
            <SociosChart data={chartsData.socios_evolucion} />
            <FacturacionChart data={chartsData.facturacion_evolucion} />
          </div>

        </div>
      )}
    </div>
  );
}
