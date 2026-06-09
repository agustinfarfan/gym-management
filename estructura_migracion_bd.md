# Estructura de Migración y Base de Datos

Este documento describe el proceso de migración de datos al subir archivos, así como la estructura exacta de las tablas de la base de datos de la aplicación.

---

## 1. Proceso Actual de Migración de Datos

El proceso de migración de datos se maneja a través del endpoint `POST /importacion/migrar`, el cual invoca a la función `process_import(file, db)` ubicada en `app.services.importacion_service`.

### Flujo Principal:
1. **Recepción del Archivo:** Se acepta un archivo en formato `.csv`, `.xls` o `.xlsx`.
2. **Lectura de Datos:** Usando la librería `pandas`, el archivo se convierte en DataFrames. Si es Excel, se procesa cada hoja por separado; si es CSV, se procesa como un único bloque llamado "Data".
3. **Estandarización:** Se pasan todos los nombres de columnas a minúsculas y se eliminan los espacios en blanco de los bordes para facilitar su mapeo.
4. **Procesamiento Fila por Fila:** Por cada hoja (o DataFrame) y cada fila, el sistema intenta identificar qué entidad se está importando basándose en el nombre de la hoja o en la presencia de ciertas columnas clave.
5. **Detección de Entidades y Lógica de Inserción/Actualización:**
    *   **Entrenadores** 
        *   *Condición:* Nombre de la hoja contiene "entrenadores" o columnas "rol" y "especialidades" presentes.
        *   *Lógica:* Busca el entrenador por `email`. Si existe, actualiza sus campos. Si no existe, crea un nuevo registro de Entrenador instanciando todos sus campos obligatorios de manera explícita (ya que no tienen valores por defecto a nivel de BD).
    *   **Socios**
        *   *Condición:* Nombre de la hoja contiene "socios" o columnas "estado_cuenta" o "dni" presentes (siempre que **no** esté la columna "monto", para evitar confundirlos con pagos).
        *   *Lógica:* Busca el socio por `email` o `dni`. Actualiza si existe, o lo crea. Para claves foráneas (plan, sucursal, profesor de cabecera), realiza búsquedas en la base de datos usando el nombre/email proporcionado para vincular el ID correcto.
    *   **Rutinas**
        *   *Condición:* Nombre de la hoja contiene "rutinas" o columnas "contenido" y "descripcion" presentes.
        *   *Lógica:* Busca el socio asociado por `dni` y el entrenador por `email`. Busca si ya existe la rutina usando el `socio_id` y el `nombre` de la rutina. Actualiza si existe, o la crea.
    *   **Pagos**
        *   *Condición:* Nombre de la hoja contiene "pagos" o columnas "monto" y "metodo_pago" presentes.
        *   *Lógica:* Busca el socio asociado por `dni`. Verifica si existe un pago duplicado (mismo socio, mismo monto y misma fecha exacta de pago). Si la fecha de vencimiento no se provee, se calcula sumando la cantidad de meses que dura el plan del socio. Actualiza el pago si lo encuentra duplicado, o crea uno nuevo.
6. **Manejo de Errores y Transacción:** 
    *   Si ocurre alguna excepción en una fila, se registra el error en un reporte en memoria pero el ciclo continúa.
    *   Al terminar todas las filas, si la lista de errores no está vacía, se realiza un **rollback general** en la base de datos (`db.rollback()`), descartando todos los cambios, y se devuelve un error HTTP 400 al usuario detallando qué filas fallaron.
    *   Si no hay errores, se hace un **commit** de la transacción (`db.commit()`), persistiendo todos los registros.
7. **Acciones Post-Migración:** Si el guardado fue exitoso, se llama a la función `sincronizar_estados_y_notificar(db)` para actualizar los estados automáticos de todos los socios (ej. si su cuenta pasa a estar "Al Día" o "Vencida" basado en los pagos) y finalmente se devuelve un reporte con las cantidades de registros insertados.

---

## 2. Estructura de la Base de Datos

A continuación, se detalla la composición de cada tabla en la base de datos, manteniendo el **orden exacto** de las columnas según están definidas en los modelos del backend de SQLAlchemy (`app/models/`). **No existen valores por defecto a nivel base de datos**, excepto para los campos de fecha de creación y actualización generados por el servidor.

### Tabla: `administradores`
Representa exclusivamente a los administradores generales del sistema.
1. `id` (Integer, Primary Key, Auto-incremental)
2. `nombre` (String 100, Not Null)
3. `apellido` (String 100, Not Null)
4. `email` (String 150, Unique, Not Null)
5. `password_hash` (String 255, Not Null)
6. `telefono` (String 20, Nullable)
7. `dni` (String 15, Unique, Nullable)
8. `rol` (String 20, Nullable)
9. `sucursal_id` (Integer, ForeignKey -> sucursales.id, Nullable)
10. `activo` (Boolean, Nullable)
11. `created_at` (DateTime, Default: Now)
12. `updated_at` (DateTime, Default: Now, On Update: Now)

### Tabla: `entrenadores`
Representa exclusivamente a los entrenadores del gimnasio.
1. `id` (Integer, Primary Key, Auto-incremental)
2. `nombre` (String 100, Not Null)
3. `apellido` (String 100, Not Null)
4. `email` (String 150, Unique, Not Null)
5. `password_hash` (String 255, Not Null)
6. `telefono` (String 20, Nullable)
7. `dni` (String 15, Unique, Nullable)
8. `legajo` (String 50, Nullable)
9. `especialidades` (String 255, Nullable)
10. `sucursal_id` (Integer, ForeignKey -> sucursales.id, Nullable)
11. `activo` (Boolean, Nullable)
12. `created_at` (DateTime, Default: Now)
13. `updated_at` (DateTime, Default: Now, On Update: Now)

### Tabla: `historial_estado_cuenta`
Registro histórico de los estados de cuenta de los socios mes a mes.
1. `id` (Integer, Primary Key, Auto-incremental)
2. `socio_id` (Integer, ForeignKey -> socios.id, Not Null)
3. `mes` (Integer, Not Null)
4. `anio` (Integer, Not Null)
5. `estado` (String 20, Not Null)
6. `observaciones` (Text, Nullable)
7. `fecha_registro` (DateTime, Default: Now)

### Tabla: `historial_socios`
Registro de los socios que fueron dados de baja (para fines históricos y de auditoría).
1. `id` (Integer, Primary Key, Auto-incremental)
2. `socio_id_original` (Integer, Not Null)
3. `nombre` (String 100, Not Null)
4. `apellido` (String 100, Not Null)
5. `email` (String 150, Not Null)
6. `dni` (String 15, Not Null)
7. `fecha_alta_original` (DateTime, Nullable)
8. `fecha_baja` (DateTime, Default: Now)
9. `motivo_baja` (String 200, Nullable)

### Tabla: `pagos`
1. `id` (Integer, Primary Key, Auto-incremental)
2. `socio_id` (Integer, ForeignKey -> socios.id, Not Null)
3. `monto` (Numeric 10,2, Not Null)
4. `fecha_pago` (DateTime, Default: Now)
5. `fecha_vencimiento` (Date, Nullable)
6. `estado` (String 20, Nullable)
7. `metodo_pago` (String 30, Nullable)
8. `observaciones` (Text, Nullable)
9. `sucursal_id` (Integer, ForeignKey -> sucursales.id, Nullable)
10. `created_at` (DateTime, Default: Now)
11. `updated_at` (DateTime, Default: Now, On Update: Now)

### Tabla: `planes`
1. `id` (Integer, Primary Key, Auto-incremental)
2. `nombre` (String 100, Not Null)
3. `meses` (Integer, Not Null)
4. `precio` (Float, Not Null)
5. `estado` (String 20, Nullable)

### Tabla: `qr_edificio`
Único registro que almacena la información del código QR vigente para acceder al edificio.
1. `id` (Integer, Primary Key, Auto-incremental)
2. `ruta_archivo` (String 500, Not Null)
3. `nombre_original` (String 255, Not Null)
4. `subido_por` (String 150, Nullable)
5. `fecha_subida` (DateTime, Default: Now, On Update: Now)
6. `created_at` (DateTime, Default: Now)
7. `updated_at` (DateTime, Default: Now, On Update: Now)

### Tabla: `rutinas`
1. `id` (Integer, Primary Key, Auto-incremental)
2. `socio_id` (Integer, ForeignKey -> socios.id, Nullable)
3. `entrenador_id` (Integer, ForeignKey -> entrenadores.id, Nullable)
4. `nombre` (String 150, Not Null)
5. `descripcion` (Text, Nullable)
6. `fecha_inicio` (Date, Nullable)
7. `fecha_fin` (Date, Nullable)
8. `estado` (String 20, Nullable)
9. `contenido` (Text, Nullable)
10. `created_at` (DateTime, Default: Now)
11. `updated_at` (DateTime, Default: Now, On Update: Now)

### Tabla: `socios`
1. `id` (Integer, Primary Key, Auto-incremental)
2. `nombre` (String 100, Not Null)
3. `apellido` (String 100, Not Null)
4. `email` (String 150, Unique, Not Null)
5. `telefono` (String 20, Nullable)
6. `dni` (String 15, Unique, Not Null)
7. `fecha_nacimiento` (Date, Nullable)
8. `fecha_inicio` (Date, Nullable)
9. `fecha_alta` (DateTime, Default: Now)
10. `estado` (String 20, Nullable)
11. `estado_cuenta` (String 20, Nullable)
12. `plan_id` (Integer, ForeignKey -> planes.id, Nullable)
13. `sucursal_id` (Integer, ForeignKey -> sucursales.id, Nullable)
14. `profesor_id` (Integer, ForeignKey -> entrenadores.id, Nullable)
15. `created_at` (DateTime, Default: Now)
16. `updated_at` (DateTime, Default: Now, On Update: Now)

### Tabla: `sucursales`
1. `id` (Integer, Primary Key, Auto-incremental)
2. `nombre` (String 100, Not Null)
3. `direccion` (String 255, Nullable)
4. `telefono` (String 20, Nullable)
5. `activo` (Boolean, Nullable)
6. `created_at` (DateTime, Default: Now)
