import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

export default function EvolucionPagosChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-gray-500 border border-gray-700/50 rounded-lg bg-surface-800">
        No hay datos suficientes para graficar.
      </div>
    );
  }

  return (
    <div className="h-80 w-full border border-gray-700/50 rounded-lg bg-surface-800 p-4">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <defs>
            <linearGradient id="colorCobrado" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#10b981" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
            </linearGradient>
            <linearGradient id="colorPendiente" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgb(var(--surface-700))" vertical={false} />
          <XAxis 
            dataKey="mes" 
            stroke="rgb(var(--surface-200))" 
            fontSize={12} 
            tickLine={false} 
            axisLine={false}
          />
          <YAxis 
            stroke="rgb(var(--surface-200))" 
            fontSize={12} 
            tickLine={false} 
            axisLine={false} 
            tickFormatter={(value) => `$${value}`}
          />
          <Tooltip 
            contentStyle={{ backgroundColor: 'rgb(var(--surface-800))', borderColor: 'rgb(var(--surface-700))', color: 'rgb(var(--surface-50))', borderRadius: '0.5rem' }}
            itemStyle={{ color: 'rgb(var(--surface-50))' }}
            formatter={(value) => [`$${value}`, '']}
          />
          <Legend verticalAlign="top" height={36} wrapperStyle={{ fontSize: '12px', color: 'rgb(var(--surface-200))' }}/>
          <Area 
            type="monotone" 
            dataKey="cobrado" 
            name="Cobrado" 
            stroke="#10b981" 
            strokeWidth={2}
            fillOpacity={1} 
            fill="url(#colorCobrado)" 
          />
          <Area 
            type="monotone" 
            dataKey="pendiente" 
            name="Pendiente" 
            stroke="#ef4444" 
            strokeWidth={2}
            fillOpacity={1} 
            fill="url(#colorPendiente)" 
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
