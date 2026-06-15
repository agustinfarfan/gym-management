import React, { useState, useRef } from 'react';

const Migracion = () => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      // Usar proxy o URL completa si no hay proxy configurado
      const response = await fetch("http://localhost:8000/api/importacion/migrar", {
        method: "POST",
        body: formData,
        // Si tienes token, añádelo aquí
        // headers: { "Authorization": `Bearer ${token}` }
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail?.mensaje || data.detail || "Error al migrar los datos");
      }

      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-surface-900 dark:text-surface-50">Migración de Datos</h1>
      </div>

      <div className="bg-white dark:bg-surface-800 rounded-xl shadow-sm border border-surface-200 dark:border-surface-700 p-6 mb-8">
        <p className="text-surface-700 dark:text-surface-200 mb-6">
          Sube un archivo Excel (.xls, .xlsx) o CSV para importar Socios, Entrenadores, Rutinas o Pagos de forma masiva.
          El sistema intentará mapear automáticamente las columnas o las hojas según los formatos soportados.
        </p>

        <form onSubmit={handleSubmit}>
          <div 
            className="border-2 border-dashed border-primary-300 dark:border-primary-500/50 rounded-xl p-10 text-center hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-colors cursor-pointer"
            onDragOver={handleDragOver}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              accept=".csv, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, application/vnd.ms-excel"
              onChange={handleFileChange}
            />
            
            <svg className="w-12 h-12 mx-auto text-primary-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" /></svg>
            
            {file ? (
              <div>
                <p className="text-lg font-medium text-surface-800 dark:text-surface-200">{file.name}</p>
                <p className="text-sm text-surface-700 dark:text-surface-200 mt-1">{(file.size / 1024).toFixed(2)} KB</p>
              </div>
            ) : (
              <div>
                <p className="text-lg font-medium text-surface-800 dark:text-surface-200">Arrastra y suelta tu archivo aquí</p>
                <p className="text-sm text-surface-700 dark:text-surface-200 mt-1">o haz clic para seleccionar</p>
              </div>
            )}
          </div>

          <div className="mt-6 flex justify-end">
            <button
              type="submit"
              disabled={!file || loading}
              className="px-6 py-2 bg-primary-600 hover:bg-primary-700 text-surface-900 font-bold rounded-lg shadow-sm transition-colors disabled:opacity-50 flex items-center"
            >
              {loading ? (
                <>
                  <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-surface-900" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                  Procesando...
                </>
              ) : (
                'Iniciar Migración'
              )}
            </button>
          </div>
        </form>
      </div>

      {error && (
        <div className="bg-red-50 dark:bg-red-900/20 border-l-4 border-red-500 p-4 rounded-md mb-8">
          <div className="flex">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor"><path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" /></svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800 dark:text-red-200">Error en la migración</h3>
              <div className="mt-2 text-sm text-red-700 dark:text-red-300">
                <p>{error}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {result && result.reporte && (
        <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-xl p-6">
          <div className="flex items-center mb-4">
            <svg className="h-6 w-6 text-green-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
            <h3 className="text-lg font-medium text-green-800 dark:text-green-300">Migración Completada</h3>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white dark:bg-surface-800 p-4 rounded-lg border border-surface-200 dark:border-surface-700 text-center">
              <p className="text-3xl font-bold text-primary-600 dark:text-primary-400">{result.reporte.socios_insertados}</p>
              <p className="text-sm text-surface-700 dark:text-surface-200">Socios</p>
            </div>
            <div className="bg-white dark:bg-surface-800 p-4 rounded-lg border border-surface-200 dark:border-surface-700 text-center">
              <p className="text-3xl font-bold text-primary-600 dark:text-primary-400">{result.reporte.entrenadores_insertados}</p>
              <p className="text-sm text-surface-700 dark:text-surface-200">Entrenadores</p>
            </div>
            <div className="bg-white dark:bg-surface-800 p-4 rounded-lg border border-surface-200 dark:border-surface-700 text-center">
              <p className="text-3xl font-bold text-primary-600 dark:text-primary-400">{result.reporte.rutinas_insertadas}</p>
              <p className="text-sm text-surface-700 dark:text-surface-200">Rutinas</p>
            </div>
            <div className="bg-white dark:bg-surface-800 p-4 rounded-lg border border-surface-200 dark:border-surface-700 text-center">
              <p className="text-3xl font-bold text-primary-600 dark:text-primary-400">{result.reporte.pagos_insertados}</p>
              <p className="text-sm text-surface-700 dark:text-surface-200">Pagos</p>
            </div>
          </div>

          {result.reporte.errores && result.reporte.errores.length > 0 && (
            <div className="mt-6">
              <h4 className="text-md font-medium text-amber-800 dark:text-amber-400 mb-2">Advertencias ({result.reporte.errores.length})</h4>
              <ul className="list-disc pl-5 text-sm text-amber-700 dark:text-amber-300 max-h-40 overflow-y-auto">
                {result.reporte.errores.map((err, i) => (
                  <li key={i}>{err}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default Migracion;
