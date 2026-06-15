import React from 'react';

export default function KPICard({ title, value, icon: Icon, colorClass = "text-primary-400" }) {
  return (
    <div className="card border border-gray-700/50 flex flex-col justify-between p-5 transition-all hover:scale-[1.02] hover:shadow-lg hover:shadow-primary-500/10">
      <div className="flex items-start justify-between mb-2">
        <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider">{title}</h3>
        {Icon && <div className={`p-2 rounded-lg bg-surface-700/50 ${colorClass}`}><Icon className="w-5 h-5" /></div>}
      </div>
      <div className="flex items-end justify-between">
        <p className={`text-3xl font-bold ${colorClass}`}>{value}</p>
      </div>
    </div>
  );
}
