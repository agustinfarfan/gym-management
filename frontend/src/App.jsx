import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import ProtectedRoute from './components/ProtectedRoute';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Socios from './pages/Socios';
import Pagos from './pages/Pagos';
import Rutinas from './pages/Rutinas';
import Personal from './pages/Personal';
import QREdificio from './pages/QREdificio';
import Migracion from './pages/Migracion';
import Configuracion from './pages/Configuracion';
import Sucursales from './pages/Sucursales';
import Clases from './pages/Clases';

export default function App() {
  return (
    <AuthProvider>
      <ThemeProvider>
        <BrowserRouter>
        <Routes>
          {/* Ruta pública */}
          <Route path="/login" element={<Login />} />

          {/* Rutas protegidas */}
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Dashboard />} />
            <Route path="/socios" element={<Socios />} />
            <Route path="/pagos" element={<ProtectedRoute allowedRoles={['admin']}><Pagos /></ProtectedRoute>} />
            <Route path="/rutinas" element={<Rutinas />} />
            <Route path="/personal" element={<ProtectedRoute allowedRoles={['admin']}><Personal /></ProtectedRoute>} />
            <Route path="/clases" element={<Clases />} />
            <Route path="/qr-edificio" element={<ProtectedRoute allowedRoles={['admin']}><QREdificio /></ProtectedRoute>} />
            <Route path="/migracion" element={<ProtectedRoute allowedRoles={['admin']}><Migracion /></ProtectedRoute>} />
            <Route path="/configuracion" element={<Configuracion />} />
            <Route path="/sucursales" element={<ProtectedRoute allowedRoles={['admin']}><Sucursales /></ProtectedRoute>} />
          </Route>
        </Routes>
      </BrowserRouter>
      </ThemeProvider>
    </AuthProvider>
  );
}
