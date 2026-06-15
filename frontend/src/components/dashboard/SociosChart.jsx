import React from 'react';
import { ComposedChart, Bar, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

export default function SociosChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-gray-500 bg-surface-800 rounded-lg">
        No hay datos.
      </div>
    );
  }

  return (
    <div className="h-64 w-full bg-surface-800 p-4 rounded-lg border border-gray-700/50">
      <h3 className="text-sm font-bold text-gray-300 mb-4 uppercase tracking-wider">Socios</h3>
      <ResponsiveContainer width="100%" height="80%">
        <ComposedChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" vertical={false} />
          <XAxis 
            dataKey="mes" 
            stroke="#9ca3af" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false}
          />
          <YAxis 
            yAxisId="left"
            stroke="#9ca3af" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false} 
          />
          <YAxis 
            yAxisId="right"
            orientation="right"
            stroke="#9ca3af" 
            fontSize={10} 
            tickLine={false} 
            axisLine={false} 
          />
          <Tooltip 
            cursor={{fill: '#374151', opacity: 0.4}}
            contentStyle={{ backgroundColor: '#1f2937', borderColor: '#374151', color: '#f3f4f6', borderRadius: '0.5rem' }}
          />
          <Legend verticalAlign="top" height={36} wrapperStyle={{ fontSize: '10px', color: '#9ca3af' }}/>
          <Bar yAxisId="left" dataKey="activos" name="Socios Activos" fill="#6366f1" radius={[2, 2, 0, 0]} />
          <Line yAxisId="right" type="monotone" dataKey="nuevos" name="Socios Nuevos" stroke="#ffffff" strokeWidth={2} dot={{ r: 4, fill: '#ffffff' }} />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
