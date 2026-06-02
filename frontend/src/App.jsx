import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Socios from './pages/Socios';
import Pagos from './pages/Pagos';
import Rutinas from './pages/Rutinas';
import Entrenadores from './pages/Entrenadores';
import QREdificio from './pages/QREdificio';

export default function App() {
  return (
    <AuthProvider>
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
            <Route path="/pagos" element={<Pagos />} />
            <Route path="/rutinas" element={<Rutinas />} />
            <Route path="/entrenadores" element={<Entrenadores />} />
            <Route path="/qr-edificio" element={<QREdificio />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
