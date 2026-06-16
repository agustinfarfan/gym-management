import { useState, useMemo } from 'react';

/**
 * Tabla genérica reutilizable con soporte de acciones por fila.
 *
 * Props:
 *   columns  - [{ key, label, render? }]
 *   data     - array de objetos
 *   actions  - (row) => JSX con botones de acción
 *   loading  - boolean
 *   emptyMsg - string
 */
export default function DataTable({ columns = [], data = [], actions, loading, emptyMsg = 'No hay datos' }) {
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });

  const sortedData = useMemo(() => {
    if (!sortConfig.key) return data;

    const column = columns.find(c => c.key === sortConfig.key);

    return [...data].sort((a, b) => {
      let valA = column?.sortValue ? column.sortValue(a) : a[sortConfig.key];
      let valB = column?.sortValue ? column.sortValue(b) : b[sortConfig.key];

      if (valA == null) valA = '';
      if (valB == null) valB = '';

      let result;

      if (typeof valA === 'number' && typeof valB === 'number') {
        result = sortConfig.direction === 'asc'
          ? valA - valB
          : valB - valA;
      } else {
        const strA = String(valA).trim();
        const strB = String(valB).trim();

        result = sortConfig.direction === 'asc'
          ? strA.localeCompare(strB, undefined, {
            numeric: true,
            sensitivity: 'base'
          })
          : strB.localeCompare(strA, undefined, {
            numeric: true,
            sensitivity: 'base'
          });
      }

      // Desempate por ID
      if (result === 0) {
        return (a.id ?? 0) - (b.id ?? 0);
      }

      return result;
    });
  }, [data, sortConfig]);

  const handleSort = (key) => {
    let direction = 'asc';
    if (sortConfig.key === key && sortConfig.direction === 'asc') {
      direction = 'desc';
    }
    setSortConfig({ key, direction });
  };

  if (loading) {
    return (
      <div className="card flex items-center justify-center py-12">
        <div className="w-6 h-6 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
        <span className="ml-3 text-gray-400 text-sm">Cargando...</span>
      </div>
    );
  }

  if (!data.length) {
    return (
      <div className="card text-center py-12">
        <p className="text-gray-500">{emptyMsg}</p>
      </div>
    );
  }

  console.log(columns);
  console.log(sortedData);


  return (
    <div className="card overflow-hidden p-0">
      <div className="bg-surface-800/30 px-5 py-3 border-b border-gray-700/50 flex justify-end items-center">
        <span className="text-sm text-gray-400">
          Mostrando <strong className="text-gray-200">{data.length}</strong> resultado{data.length !== 1 ? 's' : ''}
        </span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-700/50">
              {columns.map((col) => (
                <th
                  key={col.key}
                  className="px-5 py-3.5 text-left text-xs font-semibold text-gray-400 uppercase tracking-wider cursor-pointer hover:bg-surface-700/50 transition-colors select-none"
                  onClick={() => handleSort(col.key)}
                >
                  <div className="flex items-center space-x-1">
                    <span>{col.label}</span>
                    {sortConfig.key === col.key && (
                      <span className="text-primary-500 ml-1">
                        {sortConfig.direction === 'asc' ? '↑' : '↓'}
                      </span>
                    )}
                  </div>
                </th>
              ))}
              {actions && (
                <th className="px-5 py-3.5 text-right text-xs font-semibold text-gray-400 uppercase tracking-wider">
                  Acciones
                </th>
              )}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700/30">
            {sortedData.map((row, i) => (
              <tr key={row.id || i} className="hover:bg-surface-700/30 transition-colors duration-150">
                {columns.map((col) => (
                  <td key={col.key} className="px-5 py-3.5 text-sm text-gray-300 whitespace-nowrap">
                    {col.render ? col.render(row) : row[col.key]}
                  </td>
                ))}
                {actions && (
                  <td className="px-5 py-3.5 text-right space-x-2">
                    {actions(row)}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
