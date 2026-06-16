import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { LayoutDashboard, Users, CreditCard, Dumbbell, UserCog, Building2, Smartphone, FolderSync, Settings, BicepsFlexed, LogOut, ClipboardList } from 'lucide-react';
import Logo from '../assets/sport-academy-logo-2.svg';

const navItems = [
  { to: '/', label: 'Dashboard', icon: <LayoutDashboard className="w-5 h-5" /> },
  { to: '/socios', label: 'Socios', icon: <Users className="w-5 h-5" /> },
  { to: '/pagos', label: 'Pagos', icon: <CreditCard className="w-5 h-5" /> },
  { to: '/rutinas', label: 'Rutinas', icon: <Dumbbell className="w-5 h-5" /> },
  { to: '/personal', label: 'Personal', icon: <UserCog className="w-5 h-5" /> },
  { to: '/clases', label: 'Clases', icon: <ClipboardList className="w-5 h-5" /> },
  { to: '/sucursales', label: 'Sucursales', icon: <Building2 className="w-5 h-5" />, adminOnly: true },
  { to: '/qr-edificio', label: 'QR Edificio', icon: <Smartphone className="w-5 h-5" /> },
  { to: '/migracion', label: 'Migración', icon: <FolderSync className="w-5 h-5" /> },
  { to: '/configuracion', label: 'Configuración', icon: <Settings className="w-5 h-5" /> },
];

export default function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="fixed left-0 top-0 h-screen w-64 bg-surface-800/80 backdrop-blur-md border-r border-gray-700/50 flex flex-col z-40">
      {/* Logo */}
      <div className="p-6 border-b border-gray-700/50">
        <h1 className="text-lg font-bold text-transparent flex items-center gap-2">
          <div
            className="w-10 h-10 bg-primary-400"
            style={{
              WebkitMask: `url(${Logo}) no-repeat center / contain`,
              mask: `url(${Logo}) no-repeat center / contain`,
            }}
          />
          <span className="bg-gradient-to-r from-primary-400 to-primary-300 bg-clip-text">Sports Academy</span>
        </h1>
        <p className="text-xs text-gray-500 mt-1">Sistema de Gestión</p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
        {navItems
          .filter(item => {
            if (item.adminOnly && user?.rol !== 'admin') return false;
            if (user?.rol !== 'admin' && ['/pagos', '/personal', '/qr-edificio', '/migracion'].includes(item.to)) {
              return false;
            }
            return true;
          })
          .map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${isActive
                  ? 'bg-primary-600/20 text-primary-300 border border-primary-500/30'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-surface-700/50'
                }`
              }
            >
              <span className="text-lg flex items-center justify-center">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
      </nav>

      {/* User */}
      <div className="p-4 border-t border-gray-700/50">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-primary-600/30 flex items-center justify-center text-sm text-primary-300 font-semibold">
            {user?.email?.[0]?.toUpperCase() || 'A'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-200 truncate">{user?.email}</p>
            <p className="text-xs text-gray-500 capitalize">{user?.rol}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="w-full text-left text-sm text-gray-400 hover:text-red-400 transition-colors px-2 py-1.5 rounded hover:bg-red-500/10 flex items-center gap-2"
        >
          <LogOut className="w-4 h-4" /> Cerrar sesión
        </button>
      </div>
    </aside>
  );
}
