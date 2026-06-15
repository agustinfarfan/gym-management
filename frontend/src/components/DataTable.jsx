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
                <th key={col.key} className="px-5 py-3.5 text-left text-xs font-semibold text-gray-400 uppercase tracking-wider">
                  {col.label}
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
            {data.map((row, i) => (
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
