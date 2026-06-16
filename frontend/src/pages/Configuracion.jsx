import { useState, useEffect } from 'react';
import api from '../api/axiosConfig';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

export default function Configuracion() {
  const { user } = useAuth();
  const { theme, setTheme } = useTheme();
  const [form, setForm] = useState({
    nombre: '', apellido: '', email: '', telefono: '', dni: '', password: '', especialidades: ''
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  const isAdmin = user?.rol === 'admin';

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const res = await api.get('/auth/me');
        setForm({
          nombre: res.data.nombre || '',
          apellido: res.data.apellido || '',
          email: res.data.email || '',
          telefono: res.data.telefono || '',
          dni: res.data.dni || '',
          password: '',
          especialidades: res.data.especialidades || ''
        });
      } catch (err) {
        console.error('Error cargando perfil:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchProfile();
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    try {
      // Send only fields that are allowed to be updated. Empty password means no change.
      const payload = { ...form };
      if (!payload.password) delete payload.password;
      
      await api.put('/auth/me', payload);
      setMessage('Perfil actualizado exitosamente.');
      setForm(prev => ({ ...prev, password: '' })); // clear password field
    } catch (err) {
      console.error(err);
      setMessage('Hubo un error al actualizar el perfil.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <div className="p-8 text-center text-gray-400">Cargando perfil...</div>;

  return (
    <div className="animate-fade-in max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">Configuración de Perfil</h1>
        <p className="text-gray-500 mt-1">Modifica tus datos personales y credenciales.</p>
      </div>

      {message && (
        <div className={`p-4 mb-6 rounded-xl border ${message.includes('error') ? 'bg-red-500/10 border-red-500/30 text-red-400' : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'}`}>
          {message}
        </div>
      )}

      <div className="card p-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Nombre</label>
              <input
                name="nombre"
                className="input-field"
                value={form.nombre}
                onChange={handleChange}
                disabled={!isAdmin}
              />
            </div>
            <div>
              <label className="label">Apellido</label>
              <input
                name="apellido"
                className="input-field"
                value={form.apellido}
                onChange={handleChange}
                disabled={!isAdmin}
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Email</label>
              <input
                name="email"
                type="email"
                className="input-field"
                value={form.email}
                onChange={handleChange}
                disabled={!isAdmin}
              />
            </div>
            <div>
              <label className="label">DNI</label>
              <input
                name="dni"
                className="input-field"
                value={form.dni}
                onChange={handleChange}
                disabled={!isAdmin}
              />
            </div>
          </div>

          <div>
            <label className="label">Teléfono</label>
            <input
              name="telefono"
              className="input-field"
              value={form.telefono}
              onChange={handleChange}
              disabled={!isAdmin}
            />
          </div>

          {!isAdmin && (
            <div>
              <label className="label">Especialidad</label>
              <input
                name="especialidades"
                className="input-field"
                value={form.especialidades}
                onChange={handleChange}
                placeholder="Ej: Funcional, Musculación"
              />
            </div>
          )}

          <div className="border-t border-gray-700/50 my-6 pt-6">
            <h3 className="text-lg font-medium text-gray-200 mb-4">Cambiar Contraseña</h3>
            <label className="label">Nueva Contraseña</label>
            <input
              name="password"
              type="password"
              className="input-field"
              value={form.password}
              onChange={handleChange}
              placeholder="Dejar en blanco para no cambiarla"
            />
          </div>

          <div className="flex justify-end pt-4">
            <button
              type="submit"
              disabled={saving}
              className="btn-primary"
            >
              {saving ? 'Guardando...' : 'Guardar Cambios'}
            </button>
          </div>
        </form>
      </div>

      <div className="card p-6 mt-8">
        <h3 className="text-xl font-semibold text-gray-100 mb-6">Preferencias de Interfaz</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          <div 
            onClick={() => setTheme('zinc')}
            className={`border-2 rounded-xl p-4 cursor-pointer transition-all ${
              theme === 'zinc' 
                ? 'border-primary-500 bg-primary-500/10' 
                : 'border-gray-700 hover:border-primary-500/50'
            }`}
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="w-6 h-6 rounded-full bg-[#09090b] border border-gray-600"></div>
              <h4 className="font-semibold text-gray-200">Minimalista (Zinc)</h4>
            </div>
            <p className="text-sm text-gray-500">Un modo oscuro ultra-limpio. Grises puros que hacen que el neón resalte al máximo.</p>
          </div>

          <div 
            onClick={() => setTheme('tinted')}
            className={`border-2 rounded-xl p-4 cursor-pointer transition-all ${
              theme === 'tinted' 
                ? 'border-primary-500 bg-primary-500/10' 
                : 'border-gray-700 hover:border-primary-500/50'
            }`}
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="w-6 h-6 rounded-full bg-[#151a0d] border border-[#3a4033]"></div>
              <h4 className="font-semibold text-gray-200">Orgánico (Verdoso)</h4>
            </div>
            <p className="text-sm text-gray-500">Los fondos tienen un sutil toque cálido/verdoso que se funde perfectamente con el verde lima.</p>
          </div>

        </div>
      </div>

    </div>
  );
}
