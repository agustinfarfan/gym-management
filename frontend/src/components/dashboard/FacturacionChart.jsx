import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function FacturacionChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-gray-500 bg-surface-800 rounded-lg">
        No hay datos.
      </div>
    );
  }

  return (
    <div className="h-64 w-full bg-surface-800 p-4 rounded-lg border border-gray-700/50">
      <h3 className="text-sm font-bold text-gray-300 mb-4 uppercase tracking-wider">Facturación</h3>
      <ResponsiveContainer width="100%" height="80%">
        <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgb(var(--surface-700))" vertical={false} />
          <XAxis 
            dataKey="mes" 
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
            tickFormatter={(val) => `${val} mill.`}
          />
          <Tooltip 
            cursor={{fill: 'rgb(var(--surface-700))', opacity: 0.4}}
            contentStyle={{ backgroundColor: 'rgb(var(--surface-800))', borderColor: 'rgb(var(--surface-700))', color: 'rgb(var(--surface-50))', borderRadius: '0.5rem' }}
            itemStyle={{ color: 'rgb(var(--surface-50))' }}
            formatter={(value) => [`${value.toFixed(2)} mill.`, 'Total']}
          />
          <Bar dataKey="total" fill="#d6ff00" radius={[2, 2, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
