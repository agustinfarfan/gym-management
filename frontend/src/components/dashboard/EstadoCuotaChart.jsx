import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

export default function EstadoCuotaChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-gray-500 bg-surface-800 rounded-lg">
        No hay datos.
      </div>
    );
  }

  // Primary app color mapping based on state for subtle variations if needed, or uniform
  const getColor = (name) => {
    switch (name) {
      case "Al día": return "#d6ff00"; // primary-500
      case "Vencida": return "#ef4444"; // red-500
      case "En Deuda": return "#f97316"; // orange-500
      case "Pago Incompleto": return "#eab308"; // yellow-500
      case "Por vencer": return "#3b82f6"; // blue-500
      default: return "#d6ff00";
    }
  };

  return (
    <div className="h-full min-h-[300px] w-full bg-surface-800 p-4 rounded-lg border border-gray-700/50 flex flex-col">
      <h3 className="text-sm font-bold text-gray-300 mb-4 uppercase tracking-wider">Estado cuota de los socios</h3>
      <div className="flex-grow w-full h-full">
        <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgb(var(--surface-700))" vertical={false} />
          <XAxis 
            dataKey="name" 
            stroke="rgb(var(--surface-200))" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false}
          />
          <YAxis 
            stroke="rgb(var(--surface-200))" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false} 
            allowDecimals={false}
          />
          <Tooltip 
            cursor={{fill: 'rgb(var(--surface-700))', opacity: 0.4}}
            contentStyle={{ backgroundColor: 'rgb(var(--surface-800))', borderColor: 'rgb(var(--surface-700))', color: 'rgb(var(--surface-50))', borderRadius: '0.5rem' }}
            itemStyle={{ color: 'rgb(var(--surface-50))' }}
          />
          <Bar dataKey="count" radius={[4, 4, 0, 0]}>
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={getColor(entry.name)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      </div>
    </div>
  );
}
