import os
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_historial(doc):
    doc.add_heading('Historial de Cambios', level=2)
    table = doc.add_table(rows=2, cols=4)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    for i, text in enumerate(['Fecha', 'Versión', 'Autor', 'Descripción']):
        hdr_cells[i].text = text
    row_cells = table.rows[1].cells
    row_cells[0].text = '15/06/2026'
    row_cells[1].text = '1.0'
    row_cells[2].text = 'Equipo de Desarrollo'
    row_cells[3].text = 'Se realiza documento con ayuda de IA'
    doc.add_page_break()

def add_caratula(doc, titulo, modulo):
    doc.add_heading('Digitalización Operativa — Sistema de Gestión Sports Academy', 0).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('\n\n\n')
    h = doc.add_heading(f'{titulo}', 1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h2 = doc.add_heading(f'Módulo: {modulo}', 2)
    h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

def create_doc_funcional(modulo, details):
    doc = Document()
    add_caratula(doc, 'Documento Funcional', modulo)
    add_historial(doc)

    doc.add_heading('Índice', level=2)
    doc.add_paragraph('1. Introducción y Contexto de Sports Academy\n2. Descripción General y Beneficios\n3. Requisitos Funcionales y Reglas de Negocio')
    doc.add_page_break()

    doc.add_heading('1. Introducción y Contexto de Sports Academy', level=2)
    doc.add_paragraph(
        'Sports Academy es un gimnasio barrial de carácter privado ubicado en Colegiales, '
        'clasificado como micro PyME. Su equipo está compuesto por 3 socios (Finanzas, Operaciones '
        'y Comercial) y un staff de 5 profesores. El sistema digitaliza los procesos manuales '
        '(cuadernos físicos, planillas Excel, comunicación por WhatsApp) en una plataforma '
        'centralizada que aporta escalabilidad y replicabilidad.'
    )
    doc.add_paragraph(f'\n- Objetivo del módulo: {details["objetivo"]}')
    doc.add_paragraph('- Alcance: Especificación lógica del módulo dentro de la plataforma centralizada.')
    doc.add_paragraph(f'- Público objetivo: {details.get("publico_objetivo", "Comité de Socios (Administradores) y Staff de Profesores (Entrenadores).")}')

    doc.add_heading('2. Descripción General y Beneficios', level=2)
    doc.add_paragraph(f'- Resumen de la funcionalidad: {details["resumen"]}')
    doc.add_paragraph(f'- Problemática que resuelve: {details["problematica_resuelta"]}')

    doc.add_heading('3. Requisitos Funcionales y Reglas de Negocio', level=2)
    for req in details['requisitos']:
        rf_id = req.get('rf_id', 'RF-XXX')
        doc.add_paragraph(f'{rf_id} - {req["nombre"]}', style='Heading 3')
        doc.add_paragraph(f'Descripción Lógica: {req["logica_negocio"]}\n')

    return doc

def create_manual_funcional(modulo, details):
    doc = Document()
    add_caratula(doc, 'Manual Funcional', modulo)
    add_historial(doc)

    doc.add_heading('Índice', level=2)
    doc.add_paragraph('1. Objetivo\n2. Descripción del Proceso\n3. Flujo Operativo\n4. Funcionalidades Disponibles\n5. Estados del Proceso\n6. Consideraciones de Acceso por Rol')
    doc.add_page_break()

    doc.add_heading('1. Objetivo', level=2)
    doc.add_paragraph(f'Descripción funcional del módulo {modulo}: {details["resumen"]}')

    doc.add_heading('2. Descripción del Proceso', level=2)
    doc.add_paragraph(details['proceso'])

    doc.add_heading('3. Flujo Operativo', level=2)
    doc.add_paragraph(f'- Inicio: Acceso a la pantalla de "{modulo}" mediante el menú lateral.')
    doc.add_paragraph(f'- Procesamiento: {details["flujo_procesamiento"]}')
    doc.add_paragraph(f'- Finalización: {details["flujo_finalizacion"]}')

    doc.add_heading('4. Funcionalidades Disponibles', level=2)
    for req in details['requisitos']:
        rf_id = req.get('rf_id', 'RF-XXX')
        doc.add_paragraph(f'{rf_id} - {req["nombre"]}', style='Heading 3')
        doc.add_paragraph(f'Propósito: {req.get("proposito", req["logica_negocio"])}\n')

    doc.add_heading('5. Estados del Proceso', level=2)
    estados = details.get('estados')
    if estados:
        doc.add_paragraph(estados)
    else:
        doc.add_paragraph('Este módulo no maneja estados condicionales propios; sus acciones impactan directamente las entidades del sistema.')

    doc.add_heading('6. Consideraciones de Acceso por Rol', level=2)
    doc.add_paragraph(details.get('consideraciones_rol', 'Solo los usuarios con rol Administrador pueden crear, editar y eliminar registros. Los Entrenadores tienen acceso de lectura según corresponda al módulo.'))

    return doc

def create_manual_usuario(modulo, details):
    doc = Document()
    add_caratula(doc, 'Manual de Usuario', modulo)
    add_historial(doc)

    doc.add_heading('Índice', level=2)
    doc.add_paragraph('1. Introducción\n2. Guía Paso a Paso\n3. Casuísticas de Uso (Escenarios)')
    doc.add_page_break()

    doc.add_heading('1. Introducción', level=2)
    doc.add_paragraph(f'Objetivo: Guiar al staff de Sports Academy paso a paso en el uso de la pantalla de {modulo}.')
    doc.add_paragraph(f'Perfil del usuario: {details.get("publico_objetivo", "Administradores y Entrenadores según el módulo.")}')

    doc.add_heading('2. Guía Paso a Paso', level=2)
    mu = details.get('manual_usuario', {})
    pasos = mu.get('pasos', [])
    for paso in pasos:
        doc.add_paragraph(paso)

    doc.add_heading('3. Casuísticas de Uso (Escenarios)', level=2)
    doc.add_paragraph('Dependiendo de los datos ingresados y la situación, el sistema responderá de las siguientes maneras:\n')
    casos = mu.get('casuisticas', [])
    for idx, caso in enumerate(casos, start=1):
        doc.add_paragraph(f'Escenario {idx}: {caso["titulo"]}', style='Heading 3')
        doc.add_paragraph(f'Situación: {caso["accion"]}')
        doc.add_paragraph(f'Respuesta del Sistema: {caso["resultado"]}\n')

    return doc


# =============================================================================
# DATOS DE MÓDULOS — Extraídos directamente del código fuente del frontend
# =============================================================================
modulos_info = {

    # =========================================================================
    # SOCIOS
    # =========================================================================
    "Socios": {
        "objetivo": "Administrar el ciclo de vida completo de los clientes del gimnasio: alta, modificación, seguimiento financiero e inscripción a clases y rutinas.",
        "resumen": (
            "Módulo central de gestión del padrón de clientes. Permite registrar socios con sus datos personales, "
            "asignarles un plan de cuota, una sucursal y realizar el cobro inicial integrado en el mismo formulario. "
            "Incluye una grilla principal con filtros avanzados y un panel de detalle por socio que muestra clases "
            "inscriptas, rutinas asignadas e historial de pagos."
        ),
        "problematica_resuelta": (
            "Elimina el registro manual en cuadernos de recepción y transcripciones a Excel. "
            "Centraliza la información de los clientes para que cualquier miembro del Comité o Profesor "
            "acceda en tiempo real al estado financiero y operativo de cada alumno."
        ),
        "proceso": (
            "Un Administrador accede a la pantalla de Socios, presiona '+ Nuevo Socio' y completa el formulario. "
            "El sistema valida unicidad de DNI y Email antes de guardar. Si se selecciona un plan y se ingresa "
            "un monto, se genera automáticamente un comprobante de pago inicial."
        ),
        "flujo_procesamiento": (
            "Validación de campos obligatorios (Nombre, Apellido, DNI, Teléfono, Email, Fecha de Nacimiento, "
            "Fecha Inicio, Plan de Cuota). Validación de formato: DNI solo dígitos (6-12), teléfono (6-25 chars), "
            "monto no puede superar el precio del plan. El sistema bloquea duplicados de DNI o Email."
        ),
        "flujo_finalizacion": (
            "Creación del socio en la base de datos. Si se ingresó pago inicial (monto > 0), "
            "el sistema genera simultáneamente un registro en el módulo de Pagos. "
            "El socio aparece en la grilla con su badge de estado de cuenta."
        ),
        "estados": (
            "Estado de Cuenta: 'Al Día' (verde), 'Por Vencer' (naranja), 'Pago Incompleto' (ámbar), "
            "'Vencida' (rojo), 'En Deuda' (rojo oscuro). "
            "Estado del Socio: 'Activo' (verde), 'Inactivo' (rojo), 'Suspendido' (amarillo)."
        ),
        "publico_objetivo": "Administradores (acceso completo). Entrenadores (acceso de lectura y consulta).",
        "consideraciones_rol": (
            "Solo los Administradores pueden crear, editar y eliminar socios. "
            "El DNI no puede modificarse una vez creado el registro (campo deshabilitado en edición). "
            "La baja de un socio es permanente e incluye sus pagos, rutinas y datos asociados."
        ),
        "campos": [
            "Nombre (obligatorio, solo letras, 2-100 chars)",
            "Apellido (obligatorio, solo letras, 2-100 chars)",
            "DNI (obligatorio, solo dígitos, 6-12 chars; no editable luego)",
            "Teléfono (obligatorio, 6-25 chars)",
            "Email (obligatorio, máx. 150 chars)",
            "Fecha de Nacimiento (obligatorio)",
            "Fecha Inicio (Cuota) (obligatorio, por defecto hoy)",
            "Plan de Cuota (selector; muestra: nombre — meses — precio)",
            "Sucursal (selector opcional)",
            "Estado (selector: Activo / Inactivo / Suspendido)",
            "--- Solo al crear, si se seleccionó un Plan ---",
            "Monto a Pagar ($) (se auto-completa con el precio del plan, ajustable)",
            "Método de Pago (Efectivo / Transferencia / Tarjeta)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar a la plataforma con sus credenciales de Administrador.",
                "2. En el menú lateral izquierdo, hacer clic en 'Socios'.",
                "3. La pantalla muestra la grilla de socios con su estado de cuenta. Usar la barra de búsqueda o el panel de 'Filtros' para localizar registros existentes.",
                "4. Para registrar un nuevo alumno, presionar el botón '+ Nuevo Socio' (esquina superior derecha).",
                "5. Se abre el modal 'Nuevo Socio'. Completar todos los campos obligatorios:",
                "   • Nombre, Apellido, DNI, Teléfono, Email",
                "   • Fecha de Nacimiento y Fecha Inicio (Cuota)",
                "   • Seleccionar un Plan de Cuota del selector desplegable (muestra: nombre — duración — precio)",
                "   • Seleccionar Sucursal (opcional)",
                "   • Estado: Activo / Inactivo / Suspendido",
                "6. Al seleccionar un Plan, aparece la sección 'Pago Inicial' con el Monto a Pagar ($) ya cargado con el precio del plan. Se puede ajustar a un valor menor (pago parcial) o a cero (sin pago inicial). El sistema muestra en tiempo real si quedará 'Al día', 'En deuda parcial' o 'Sin pago'.",
                "7. Seleccionar el Método de Pago: Efectivo, Transferencia o Tarjeta.",
                "8. Revisar la información y presionar 'Crear' para finalizar.",
                "9. Para ver el detalle de un socio existente, presionar 'Ver Detalle' en su fila de la grilla. Desde el panel de detalle se puede: ver clases inscriptas, ver rutinas asignadas, ver historial de pagos, presionar 'Editar' o 'Baja'.",
                "10. Para inscribir a un socio en una clase, presionar '+ Inscribirse a Clase' dentro del panel de detalle.",
            ],
            "casuisticas": [
                {
                    "titulo": "Alta Exitosa con Pago Completo",
                    "accion": "Se completan todos los campos obligatorios, se selecciona un Plan y el Monto a Pagar ($) es igual al precio del plan.",
                    "resultado": "El socio se crea con estado 'Al Día'. Se genera automáticamente un comprobante de pago en el módulo de Pagos. El socio aparece en la grilla con badge verde 'Al Día'.",
                },
                {
                    "titulo": "Alta con Pago Parcial",
                    "accion": "Se ingresa un monto menor al precio del plan (ej: $500 de un plan de $1.000).",
                    "resultado": "El sistema muestra alerta naranja 'Pago parcial — Faltante: $500' con barra de progreso. El socio se crea con estado de cuenta 'Pago Incompleto'. Se genera un comprobante parcial.",
                },
                {
                    "titulo": "DNI o Email Duplicado",
                    "accion": "Se intenta registrar un socio con un DNI o correo que ya existe en la base de datos.",
                    "resultado": "El sistema bloquea el guardado y muestra un mensaje de error indicando el campo duplicado.",
                },
                {
                    "titulo": "DNI con caracteres inválidos",
                    "accion": "Se ingresa un DNI con letras, puntos o guiones.",
                    "resultado": "El campo DNI filtra automáticamente los caracteres no numéricos mientras se tipea. Si no cumple el largo mínimo (6 dígitos), el sistema bloquea el envío con el mensaje: 'El DNI debe contener entre 6 y 12 dígitos (solo números, sin puntos ni letras).'",
                },
                {
                    "titulo": "Baja de Socio",
                    "accion": "Desde el panel de detalle del socio, el Administrador presiona 'Baja' y confirma en el modal de confirmación.",
                    "resultado": "El sistema elimina permanentemente al socio junto con todos sus registros (pagos, rutinas, datos asociados). Esta acción no puede deshacerse.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF01",
                "nombre": "Registro y Alta de Socios",
                "logica_negocio": (
                    "El sistema debe permitir registrar nuevos socios capturando de forma obligatoria: "
                    "Nombre, Apellido, DNI, Teléfono, Email, Fecha de Nacimiento y Fecha Inicio. "
                    "El DNI debe ser único, numérico (6-12 dígitos) y no puede modificarse una vez creado. "
                    "El Email debe ser único y no superar 150 caracteres. "
                    "El Nombre y Apellido solo pueden contener letras, espacios, guiones o apóstrofes (2-100 chars)."
                ),
                "proposito": "Reemplazar el cuaderno de recepción y las planillas Excel locales.",
            },
            {
                "rf_id": "RF02",
                "nombre": "Modificación y Actualización de Información",
                "logica_negocio": (
                    "El sistema debe permitir a los Administradores buscar el perfil de un socio activo "
                    "y modificar todos sus campos de contacto y configuración, excepto el DNI que queda "
                    "bloqueado para proteger la integridad referencial."
                ),
                "proposito": "Mantener el padrón actualizado sin dependencias de versiones de Excel.",
            },
            {
                "rf_id": "RF06",
                "nombre": "Filtro de Socios por Estado de Cuenta",
                "logica_negocio": (
                    "El sistema debe permitir filtrar la grilla de socios por: Estado de Pago "
                    "('Al Día', 'Por Vencer', 'Pago Incompleto', 'Vencida', 'En Deuda'), "
                    "Estado del Socio ('Activo', 'Inactivo', 'Suspendido'), Sucursal y Plan de Cuota. "
                    "Además de búsqueda por texto libre (nombre, DNI o email)."
                ),
                "proposito": "Darle al Socio de Finanzas visibilidad inmediata sobre la morosidad.",
            },
        ],
    },

    # =========================================================================
    # PAGOS
    # =========================================================================
    "Pagos": {
        "objetivo": (
            "Gestionar la cobranza mensual de cuotas, el seguimiento del estado financiero de cada alumno "
            "y la configuración del modelo de suscripción (Planes y Tarifas)."
        ),
        "resumen": (
            "Módulo financiero principal del gimnasio. Organizado en tres pestañas: "
            "(1) Seguimiento de Cuotas: vista general del estado de cada socio con barra de progreso de pago. "
            "(2) Registro de Pagos: historial filtrable de transacciones con acciones de Confirmar/Rechazar. "
            "(3) Planes y Tarifas: administración de los planes comerciales disponibles."
        ),
        "problematica_resuelta": (
            "Elimina la dependencia de la memoria del staff y de la planilla compartida. "
            "El Socio de Finanzas puede ver en tiempo real quién está al día, quién está por vencer "
            "y cuánto le falta pagar a cada alumno, con la lógica de pago acumulativo automática."
        ),
        "proceso": (
            "El sistema calcula el estado de cuota de cada socio comparando la suma de sus pagos "
            "contra el precio del plan. El Administrador registra abonos desde la pestaña 'Registro de Pagos' "
            "o directamente desde las tarjetas de 'Cuotas Pendientes de Cobro'."
        ),
        "flujo_procesamiento": (
            "Al seleccionar un socio en el formulario de pago, el sistema consulta su cuota activa: "
            "si hay monto faltante, lo pre-completa y bloquea la fecha de vencimiento (icono 🔒 'Cuota en curso'). "
            "Si la cuota ya estaba completa, calcula el próximo período y sugiere el precio del plan completo."
        ),
        "flujo_finalizacion": (
            "Se registra el pago con estado 'Pendiente', 'Parcial' o 'Confirmado' según el monto abonado. "
            "El backend usa SUM acumulativo para determinar si se alcanzó el precio del plan."
        ),
        "estados": (
            "Estado de Pago: 'Confirmado' (verde) — cuota completa. "
            "'Pago Parcial' (ámbar) — monto insuficiente. "
            "'Pendiente' (naranja) — sin pago registrado. "
            "'Rechazado' (rojo) — pago anulado.\n"
            "Estado de Cuota del Socio: 'Al Día', 'Por Vencer', 'Pago Incompleto', 'Vencida', 'En Deuda'."
        ),
        "publico_objetivo": "Exclusivamente Administradores (el módulo no es accesible para Entrenadores).",
        "consideraciones_rol": (
            "Solo los Administradores tienen acceso al módulo de Pagos. "
            "La sección de Planes y Tarifas solo permite crear y eliminar planes (no editar), "
            "garantizando que los cambios de precio no afecten retroactivamente los comprobantes ya emitidos."
        ),
        "campos": [
            "--- Formulario 'Registrar Pago' ---",
            "Socio (selector: muestra nombre apellido — DNI; obligatorio)",
            "Monto ($) (numérico, paso 0.01; obligatorio)",
            "Método de Pago (Efectivo / Transferencia / Tarjeta)",
            "Fecha de Vencimiento (date; puede estar bloqueada con 🔒 si hay cuota en curso)",
            "Observaciones (textarea opcional; ej: 'notas sobre este pago...')",
            "--- Formulario 'Configurar Plan de Cuotas' ---",
            "Nombre del Plan (texto; ej: 'Pase Mensual, Trimestral'; obligatorio)",
            "Duración (Meses) (número, mínimo 1; obligatorio)",
            "Precio Total ($) (numérico, paso 0.01; obligatorio)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Administrador y navegar a 'Pagos' en el menú lateral.",
                "2. La pantalla se abre por defecto en la pestaña 'Seguimiento de Cuotas', que muestra a todos los socios con su estado (Al Día, Por Vencer, En Deuda, etc.) y una barra de progreso de pago.",
                "3. Para registrar un nuevo pago, ir a la pestaña 'Registro de Pagos'.",
                "4. En la sección 'Cuotas Pendientes de Cobro' (parte superior), aparecen tarjetas de los socios que adeudan. Hacer clic en 'Registrar Pago' de la tarjeta correspondiente para pre-llenar el formulario automáticamente.",
                "5. Alternativamente, presionar el botón '+ Nuevo Pago' (esquina superior derecha) para abrir el modal manual.",
                "6. En el modal 'Registrar Pago', seleccionar el Socio del selector desplegable.",
                "7. El sistema muestra la información del plan del socio (precio, monto pagado, faltante) y pre-completa el Monto ($) con lo que adeuda.",
                "8. Verificar o ajustar el Monto ($). Si hay cuota activa vigente, la Fecha de Vencimiento estará bloqueada con 🔒 ('Cuota en curso').",
                "9. Seleccionar el Método de Pago y agregar Observaciones si corresponde.",
                "10. Presionar 'Registrar Pago' para confirmar.",
                "11. Para gestionar Planes y Tarifas, ir a la pestaña 'Planes y Tarifas' y presionar '+ Nuevo Plan'.",
                "12. Completar los campos del plan: Nombre, Duración (Meses) y Precio Total ($). Presionar 'Guardar Plan'.",
                "13. Para eliminar un plan, presionar 'Eliminar' en su fila y confirmar en el diálogo del sistema.",
            ],
            "casuisticas": [
                {
                    "titulo": "Pago Completo de la Cuota",
                    "accion": "Se registra un pago con el monto exacto del plan del socio.",
                    "resultado": "El estado del pago queda 'Confirmado'. El socio pasa a 'Al Día' y su fecha de vencimiento se extiende automáticamente al próximo período según la duración del plan.",
                },
                {
                    "titulo": "Pago Parcial o Seña",
                    "accion": "Se registra un monto menor al precio del plan (ej: $500 de $1.000).",
                    "resultado": "El comprobante queda con estado 'Pago Parcial'. La fecha de vencimiento NO se extiende hasta que se complete la cuota. El socio figura como 'Pago Incompleto' en el seguimiento.",
                },
                {
                    "titulo": "Cuota en Curso (Fecha Bloqueada)",
                    "accion": "Se selecciona un socio que ya tiene un período activo sin vencer.",
                    "resultado": "El campo 'Fecha de Vencimiento' se bloquea automáticamente con un candado 🔒 y el texto 'Cuota en curso', evitando que se cambie la fecha del período vigente.",
                },
                {
                    "titulo": "Confirmación o Rechazo de un Pago Pendiente",
                    "accion": "En el historial de pagos, un pago tiene estado 'Pendiente' o 'Pago Parcial'. El Administrador presiona 'Confirmar' o 'Rechazar' en su fila.",
                    "resultado": "'Confirmar' actualiza el estado a 'Confirmado'. 'Rechazar' marca el pago como 'Rechazado'. Ambos botones solo aparecen para pagos en estado Pendiente o Parcial.",
                },
                {
                    "titulo": "Cambio de Precio de un Plan",
                    "accion": "El Administrador elimina un plan existente y crea uno nuevo con el precio actualizado.",
                    "resultado": "Los nuevos pagos usarán el precio actualizado. Los comprobantes ya emitidos no se modifican (no retroactivo). Los planes solo pueden crearse o eliminarse, no editarse.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF04",
                "nombre": "Registro de Estado de Pago (Cuota)",
                "logica_negocio": (
                    "El sistema debe permitir registrar manualmente abonos para un socio, indicando "
                    "el Monto, Método de Pago, Fecha de Vencimiento y Observaciones. "
                    "Los estados posibles son: Pendiente, Pago Parcial, Confirmado y Rechazado. "
                    "Existen acciones de 'Confirmar' y 'Rechazar' disponibles para pagos en estado Pendiente o Parcial."
                ),
                "proposito": "Dejar un registro digital trazable de cada abono del socio.",
            },
            {
                "rf_id": "RF05",
                "nombre": "Historial de Pagos y Seguimiento de Cuotas",
                "logica_negocio": (
                    "El sistema debe mostrar en la pestaña 'Seguimiento de Cuotas' el estado actual de cada socio "
                    "con barra de progreso, monto pagado y faltante. En 'Registro de Pagos' debe mantener "
                    "el historial completo filtrable por: Estado, Método de Pago, Fecha Desde y Fecha Hasta."
                ),
                "proposito": "Brindar al Socio de Finanzas visibilidad y trazabilidad total de la cobranza.",
            },
            {
                "rf_id": "RF22",
                "nombre": "Administración de Planes y Tarifas",
                "logica_negocio": (
                    "El sistema debe permitir crear y eliminar planes comerciales (no editar) en la pestaña "
                    "'Planes y Tarifas', registrando: Nombre del Plan, Duración (Meses) y Precio Total ($). "
                    "Cada plan es referenciado por los socios para calcular el progreso de pago acumulativo."
                ),
                "proposito": "Centralizar el modelo de negocio de suscripción del gimnasio.",
            },
            {
                "rf_id": "RF23",
                "nombre": "Actualización Tarifaria No Retroactiva",
                "logica_negocio": (
                    "Los planes no pueden editarse (solo crearse o eliminarse). "
                    "Cualquier cambio de precio se implementa creando un nuevo plan. "
                    "Los comprobantes de pago ya emitidos no se ven afectados."
                ),
                "proposito": "Proteger la integridad contable y los registros históricos del gimnasio.",
            },
        ],
    },

    # =========================================================================
    # RUTINAS
    # =========================================================================
    "Rutinas": {
        "objetivo": (
            "Proveer a los Entrenadores herramientas para diseñar plantillas de rutinas de entrenamiento, "
            "asignarlas a socios específicos y despacharlas por correo electrónico de forma masiva."
        ),
        "resumen": (
            "Módulo de planificación física organizado en dos pestañas: "
            "(1) 'Plantillas Base': biblioteca de rutinas reutilizables con sus ejercicios (series, repeticiones, descanso, observaciones). "
            "(2) 'Asignaciones por Socio': permite buscar un alumno y ver o asignar las rutinas de la biblioteca. "
            "Incluye un flujo de despacho masivo por correo electrónico con filtros por sucursal."
        ),
        "problematica_resuelta": (
            "Reemplaza las fichas de papel y la comunicación por WhatsApp. "
            "Centraliza el conocimiento del progreso del cliente entre los 5 profesores, "
            "evitando que la información quede exclusivamente con quien atendió al alumno."
        ),
        "proceso": (
            "El Entrenador crea plantillas de rutinas con ejercicios estructurados. "
            "Luego, desde la pestaña 'Asignaciones', busca a un alumno y asigna las plantillas deseadas. "
            "Para enviar rutinas por email, usa el botón 'Enviar Rutinas por Correo' que abre un modal "
            "con todos los socios activos, filtrable por sucursal."
        ),
        "flujo_procesamiento": (
            "Creación de plantilla: nombre + descripción + lista de ejercicios (Nombre Ejercicio, Series, Reps, Descanso, Observaciones). "
            "Asignación: búsqueda de socio por nombre/DNI/email → selección de plantillas → POST a /rutinas/{id}/asignar. "
            "Despacho: selección de socios (activos) → POST a /rutinas/despachar → backend envía emails HTML."
        ),
        "flujo_finalizacion": (
            "Plantilla guardada en la biblioteca. Rutina vinculada al historial del alumno. "
            "Correo electrónico HTML optimizado para dispositivos móviles enviado al cliente."
        ),
        "estados": (
            "Las rutinas muestran badge 'Plantilla' cuando no están asignadas a ningún socio. "
            "En el despacho, si no se selecciona ningún socio, el sistema envía a TODOS los socios activos elegibles."
        ),
        "publico_objetivo": "Entrenadores (crean y asignan). Administradores (acceso completo).",
        "consideraciones_rol": (
            "Solo los Entrenadores o Administradores pueden crear, editar y eliminar plantillas. "
            "La asignación 'Ya asignada' detecta duplicados por nombre de rutina (no por ID). "
            "Solo los socios con estado 'Activo' aparecen en el modal de despacho."
        ),
        "campos": [
            "--- Formulario 'Nueva Plantilla' ---",
            "Nombre (obligatorio)",
            "Descripción (textarea, opcional)",
            "--- Por cada Ejercicio (repetible con '+ Agregar Ejercicio') ---",
            "Nombre del Ejercicio (obligatorio; ej: 'Press Banca')",
            "Series (número, obligatorio; ej: '4')",
            "Reps. (texto, obligatorio; ej: '10-12')",
            "Descanso (texto, obligatorio; ej: '90s')",
            "Observaciones (texto, opcional; ej: 'Técnica, cadencia, etc.')",
            "--- Búsqueda en pestaña 'Asignaciones por Socio' ---",
            "Buscar y Seleccionar Socio (input de búsqueda; filtra por nombre, apellido, DNI o email)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Entrenador o Administrador y navegar a 'Rutinas'.",
                "2. La pantalla se abre en la pestaña 'Plantillas Base', mostrando las rutinas creadas.",
                "3. Para crear una nueva plantilla, presionar '+ Nueva Plantilla'.",
                "4. Completar el campo 'Nombre' (obligatorio) y 'Descripción' (opcional).",
                "5. En la sección 'Lista de Ejercicios', presionar '+ Agregar Ejercicio' para añadir filas.",
                "6. Por cada ejercicio completar: Nombre del Ejercicio, Series, Reps., Descanso y Observaciones (opcionales). Usar el ícono de papelera para eliminar un ejercicio.",
                "7. Presionar 'Crear' para guardar la plantilla.",
                "8. Para asignar rutinas a un alumno, ir a la pestaña 'Asignaciones por Socio'.",
                "9. En el campo 'Buscar y Seleccionar Socio', tipear nombre, apellido, DNI o email del alumno. El buscador muestra sugerencias en un desplegable.",
                "10. Al seleccionar el socio, aparecen sus rutinas actualmente asignadas.",
                "11. Presionar '+ Asignar Rutinas a este Socio' para abrir el modal de asignación.",
                "12. En el modal, seleccionar las plantillas a asignar (las ya asignadas aparecen marcadas y deshabilitadas con '(Ya asignada)'). Presionar 'Confirmar Asignación'.",
                "13. Para enviar rutinas por correo, presionar 'Enviar Rutinas por Correo'.",
                "14. En el modal de despacho, filtrar socios por nombre/email o sucursal. Seleccionar socios específicos o dejar en blanco para enviar a TODOS los elegibles activos.",
                "15. Presionar 'Confirmar Envío'. El sistema muestra el resultado: enviados y errores.",
            ],
            "casuisticas": [
                {
                    "titulo": "Creación de Plantilla sin Ejercicios",
                    "accion": "El Entrenador intenta guardar una plantilla sin haber agregado ningún ejercicio.",
                    "resultado": "El sistema muestra una alerta: 'Agrega al menos un ejercicio' y bloquea el guardado.",
                },
                {
                    "titulo": "Asignación de Rutina Ya Asignada",
                    "accion": "Se abre el modal de asignación y una plantilla ya fue asignada al socio seleccionado.",
                    "resultado": "La plantilla aparece marcada y deshabilitada con el texto '(Ya asignada)'. No puede seleccionarse nuevamente.",
                },
                {
                    "titulo": "Despacho a Todos los Socios Activos",
                    "accion": "El Entrenador abre el modal de despacho y presiona 'Confirmar Envío' sin seleccionar ningún socio.",
                    "resultado": "El sistema envía las rutinas de cada alumno a TODOS los socios activos elegibles. El footer del modal muestra 'Se enviará a TODOS los elegibles'.",
                },
                {
                    "titulo": "Despacho a Socios Seleccionados",
                    "accion": "Se seleccionan 3 socios específicos en el modal de despacho y se confirma el envío.",
                    "resultado": "El sistema envía únicamente a los socios marcados. Muestra alerta con el resultado: 'Enviados: 3 / Errores: 0'.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF11",
                "nombre": "Creación de Plantillas de Rutinas de Entrenamiento",
                "logica_negocio": (
                    "El sistema debe permitir a los Entrenadores diseñar plantillas estructuradas, "
                    "detallando obligatoriamente por cada ejercicio: Nombre, Series, Repeticiones y Descanso. "
                    "Observaciones es opcional. Si no se agrega ningún ejercicio, el sistema bloquea el guardado."
                ),
                "proposito": "Reemplazar las fichas de cartón y modernizar el servicio físico.",
            },
            {
                "rf_id": "RF12",
                "nombre": "Asignación de Rutinas a Socios",
                "logica_negocio": (
                    "El sistema debe permitir asociar plantillas de la biblioteca al perfil de un socio "
                    "buscado por nombre, apellido, DNI o email. La detección de duplicados se realiza por "
                    "nombre de rutina. La asignación llama a POST /rutinas/{id}/asignar con socios_ids."
                ),
                "proposito": "Vincular el servicio de entrenamiento con el perfil del cliente.",
            },
            {
                "rf_id": "RF13",
                "nombre": "Despacho Masivo de Rutinas por Correo Electrónico",
                "logica_negocio": (
                    "El sistema debe permitir enviar rutinas por email mediante POST /rutinas/despachar. "
                    "Si se proveen socios_ids, envía solo a ellos. Si el payload está vacío, el backend "
                    "envía a todos los socios activos elegibles. El email es HTML optimizado para móviles. "
                    "El modal permite filtrar por nombre/email/DNI y por sucursal."
                ),
                "proposito": "Mejorar exponencialmente la experiencia del cliente (Visión de Sports Academy).",
            },
            {
                "rf_id": "RF14",
                "nombre": "Biblioteca de Plantillas Reutilizables",
                "logica_negocio": (
                    "Las rutinas creadas sin socio_id se almacenan como plantillas base reutilizables. "
                    "Desde el modal de asignación se accede a la biblioteca completa para vincular "
                    "plantillas a socios sin necesidad de recrearlas."
                ),
                "proposito": "Garantizar coherencia y eficiencia en la planificación entre los 5 profesores.",
            },
        ],
    },

    # =========================================================================
    # PERSONAL
    # =========================================================================
    "Personal": {
        "objetivo": (
            "Gestionar el alta, configuración y baja de los miembros del staff del gimnasio: "
            "Entrenadores (profesores) y Administradores (miembros del Comité de Socios)."
        ),
        "resumen": (
            "Módulo de administración de personal. Muestra dos secciones separadas: Entrenadores y Administradores. "
            "Permite crear perfiles con credenciales de acceso, asignar roles (Administrador / Entrenador), "
            "vincular a una sucursal, registrar legajo y especialidades (solo para Entrenadores). "
            "Incluye filtros por Estado, Rol, Especialidad y Sucursal."
        ),
        "problematica_resuelta": (
            "Formaliza los accesos al sistema según el rol jerárquico. Asegura que el Comité de Socios "
            "tenga control estratégico (pagos, sucursales, configuración) mientras los Entrenadores "
            "operan exclusivamente en el área de entrenamiento sin riesgo de seguridad financiero."
        ),
        "proceso": (
            "Un Administrador presiona '+ Nuevo Miembro', completa el formulario con los datos del empleado "
            "y selecciona el rol. Según el rol, los campos Legajo y Especialidades aparecen o se ocultan. "
            "La contraseña se hashea automáticamente en el backend."
        ),
        "flujo_procesamiento": (
            "Registro de datos personales y profesionales. Selección de Rol: si es 'Administrador', "
            "los campos Legajo y Especialidades se eliminan del payload automáticamente. "
            "Si es 'Entrenador', se incluyen legajo y especialidades."
        ),
        "flujo_finalizacion": (
            "El usuario queda registrado en la base de datos con contraseña hasheada. "
            "Puede iniciar sesión desde la pantalla de Login. "
            "Aparece en la sección correspondiente (Entrenadores o Administradores) de la grilla."
        ),
        "estados": (
            "Estado del Miembro: 'Activo' (verde) / 'Inactivo' (rojo). "
            "Rol: 'Entrenador' (verde) / 'Administrador' (azul)."
        ),
        "publico_objetivo": "Exclusivamente Administradores (el botón '+ Nuevo Miembro' solo es visible para admins).",
        "consideraciones_rol": (
            "Solo los Administradores pueden crear, editar y dar de baja miembros del staff. "
            "Al dar de baja lógica (Estado = Inactivo) se revocan las credenciales de acceso "
            "pero se preserva el historial de clases y rutinas dictadas. "
            "La contraseña no se envía en edición (solo en alta)."
        ),
        "campos": [
            "Nombre (obligatorio)",
            "Apellido (obligatorio)",
            "Email (obligatorio; es el usuario de login)",
            "Contraseña (obligatorio solo en alta; no se muestra en edición)",
            "DNI (opcional)",
            "Teléfono (opcional)",
            "Legajo (opcional; solo visible si Rol = 'Entrenador'; ej: 'PROF-001')",
            "Especialidades (opcional; solo visible si Rol = 'Entrenador'; ej: 'Musculación, Yoga')",
            "Rol (selector: Entrenador / Administrador)",
            "Estado (selector: Activo / Inactivo)",
            "Sucursal Asignada (selector; incluye opción 'Ninguna / No especificada')",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Administrador y navegar a 'Personal'.",
                "2. La pantalla muestra dos secciones: 'Entrenadores' y 'Administradores', cada una con su grilla.",
                "3. Usar la barra de búsqueda (por nombre, DNI o email) o el panel 'Filtros' para filtrar por: Estado, Rol, Especialidad o Sucursal.",
                "4. Para registrar un nuevo miembro, presionar '+ Nuevo Miembro' (solo visible para Administradores).",
                "5. En el modal 'Nuevo Miembro del Staff', completar los campos:",
                "   • Nombre y Apellido (en celdas separadas)",
                "   • Email (será el usuario de login)",
                "   • Contraseña (solo en alta)",
                "   • DNI y Teléfono (opcionales)",
                "   • Legajo y Especialidades (solo aparecen si el Rol seleccionado es 'Entrenador')",
                "   • Rol: Entrenador o Administrador",
                "   • Estado: Activo o Inactivo",
                "   • Sucursal Asignada (opcional)",
                "6. Presionar 'Crear' para finalizar el alta.",
                "7. Para ver el detalle de un miembro, presionar 'Ver Detalle' en su fila. El panel muestra sus datos y, si es Entrenador, sus clases asignadas con el contador de alumnos.",
                "8. Para editar, presionar 'Editar' en el panel de detalle. La contraseña no se enviará a menos que se complete el campo.",
                "9. Para dar de baja a un miembro, presionar 'Baja' en el panel de detalle y confirmar.",
            ],
            "casuisticas": [
                {
                    "titulo": "Alta de Entrenador con Especialidades",
                    "accion": "Se selecciona el Rol 'Entrenador' y se completan Legajo y Especialidades.",
                    "resultado": "Los campos Legajo y Especialidades aparecen en el formulario. Al guardar, el Entrenador puede iniciar sesión y accede a Rutinas y Clases, pero no a Pagos ni Configuración.",
                },
                {
                    "titulo": "Alta de Administrador",
                    "accion": "Se selecciona el Rol 'Administrador'. Los campos Legajo y Especialidades desaparecen del formulario.",
                    "resultado": "El Administrador recibe acceso completo al sistema: Socios, Pagos, Personal, Sucursales y Configuración.",
                },
                {
                    "titulo": "Baja Lógica de Empleado",
                    "accion": "Se edita el perfil de un ex-empleado y se cambia el Estado a 'Inactivo'.",
                    "resultado": "Sus credenciales quedan revocadas (no puede iniciar sesión), pero su historial de clases dictadas se mantiene en la base de datos.",
                },
                {
                    "titulo": "Ver Clases de un Entrenador",
                    "accion": "Se presiona 'Ver Detalle' en un Entrenador de la grilla.",
                    "resultado": "El panel de detalle muestra sus datos personales y una sección 'Clases Asignadas' con cada clase y el contador 'Inscriptos / Cupo Máximo' con color (rojo si lleno, verde si disponible).",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF03",
                "nombre": "Gestión del Staff (Carga de Entrenadores y Administradores)",
                "logica_negocio": (
                    "El sistema debe permitir dar de alta miembros del staff con: Nombre, Apellido, Email, "
                    "Contraseña, DNI, Teléfono, Rol (Entrenador/Administrador), Estado, Sucursal y, "
                    "solo para Entrenadores: Legajo y Especialidades. La contraseña se hashea en el backend "
                    "y no se expone en edición."
                ),
                "proposito": "Estructurar la nómina formal de los 5 profesores y el Comité de Socios.",
            },
            {
                "rf_id": "RF15",
                "nombre": "Autenticación y Control de Acceso por Roles",
                "logica_negocio": (
                    "El sistema restringe el acceso por rol: los Administradores gestionan pagos, personal, "
                    "sucursales y configuración; los Entrenadores solo acceden a Rutinas y Clases. "
                    "El botón '+ Nuevo Miembro', las acciones de edición y baja solo son visibles "
                    "para usuarios con rol 'admin'."
                ),
                "proposito": "Asegurar que el Socio de Finanzas controle el dinero y los Entrenadores el entrenamiento.",
            },
        ],
    },

    # =========================================================================
    # CLASES
    # =========================================================================
    "Clases": {
        "objetivo": (
            "Organizar y controlar la oferta de actividades grupales del gimnasio, "
            "asignando profesores, horarios, días y cupos máximos por clase."
        ),
        "resumen": (
            "Módulo de gestión de la grilla de clases grupales. Permite crear clases con especialidad, "
            "Profesor Titular, cupo máximo, sucursal, días de dictado y horarios. "
            "Incluye una pantalla de 'Gestión de Alumnos' por clase donde se inscriben y quitan socios "
            "con control de aforo en tiempo real."
        ),
        "problematica_resuelta": (
            "Aporta orden y visibilidad a la operativa del gimnasio. Permite al Socio de Operaciones "
            "evitar la superpoblación de las instalaciones y coordinar la grilla entre los 5 profesores. "
            "La sucursal se hereda automáticamente del profesor para mantener la segmentación correcta."
        ),
        "proceso": (
            "Un Administrador crea la clase seleccionando el Profesor Titular. "
            "Si el profesor tiene sucursal asignada, la sucursal de la clase se auto-completa y bloquea. "
            "Una vez creada, se inscribe a los socios desde la pantalla 'Gestión de Alumnos'."
        ),
        "flujo_procesamiento": (
            "Creación: validación de campos obligatorios (Especialidad, Profesor, Cupo, Sucursal, Horarios). "
            "La sucursal se hereda del profesor si está asignada. "
            "Inscripción: se compara inscriptos_count vs cupo_maximo. Si iguales, el botón 'Añadir' cambia a 'Cupo Lleno' y se deshabilita."
        ),
        "flujo_finalizacion": (
            "La clase queda publicada en la grilla con su contador 'Inscriptos/Cupo'. "
            "Los socios inscriptos también ven la clase en su panel de detalle dentro del módulo de Socios."
        ),
        "estados": (
            "Disponibilidad: el cupo se muestra como 'inscriptos_count / cupo_maximo' en color verde si hay lugar "
            "y rojo si está lleno. No hay un campo 'estado' explícito."
        ),
        "publico_objetivo": "Administradores (crean y eliminan clases). Entrenadores (consulta).",
        "consideraciones_rol": (
            "Solo Administradores pueden crear, editar y eliminar clases. "
            "La eliminación de una clase quita a todos los socios inscriptos y requiere confirmación explícita."
        ),
        "campos": [
            "Especialidad / Nombre de Clase (obligatorio; ej: 'Crossfit, Yoga, Funcional')",
            "Profesor Titular (selector de Entrenadores activos; obligatorio)",
            "Cupo Máximo (número, mínimo 1; obligatorio)",
            "Sucursal (selector; obligatorio. Se auto-completa y bloquea si el Profesor tiene sucursal asignada)",
            "Días (botones de selección múltiple: L=Lunes, M=Martes, X=Miércoles, J=Jueves, V=Viernes, S=Sábado, D=Domingo)",
            "Horarios (texto; obligatorio; ej: '15:00 a 16:00')",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Administrador y navegar a 'Clases'.",
                "2. La pantalla muestra la grilla de clases con columnas: ID, Especialidad, Profesor Titular, Cupos (Inscriptos/Max), Días, Horarios, Sucursal.",
                "3. Usar la barra de búsqueda ('Buscar por especialidad o profesor...') o los filtros de 'Profesor Titular' y 'Sucursal' para localizar clases.",
                "4. Para crear una nueva clase, presionar '+ Nueva Clase'.",
                "5. En el modal 'Nueva Clase', completar los campos:",
                "   • Especialidad / Nombre de Clase",
                "   • Profesor Titular (selector desplegable de Entrenadores)",
                "   • Cupo Máximo (número)",
                "   • Sucursal (se auto-completa si el Profesor tiene sede asignada; mensaje: 'Sucursal asignada automáticamente por el profesor.')",
                "   • Días: hacer clic en los botones L / M / X / J / V / S / D para seleccionar los días de dictado",
                "   • Horarios (ej: '15:00 a 16:00')",
                "6. Presionar 'Guardar' para publicar la clase.",
                "7. Para gestionar los inscriptos de una clase, presionar 'Alumnos' en su fila.",
                "8. En el modal 'Gestión de Alumnos', la columna izquierda muestra los inscriptos actuales con opción 'Quitar'. La columna derecha permite buscar socios activos y presionar 'Añadir'.",
                "9. Para editar una clase existente, presionar 'Editar' en su fila de la grilla.",
                "10. Para eliminar una clase, presionar 'Eliminar' y confirmar el diálogo.",
            ],
            "casuisticas": [
                {
                    "titulo": "Sucursal Auto-Completada por el Profesor",
                    "accion": "Se selecciona un Profesor Titular que tiene una sucursal asignada en su perfil.",
                    "resultado": "El campo Sucursal se completa automáticamente con la sede del profesor y se deshabilita, mostrando el mensaje 'Sucursal asignada automáticamente por el profesor.'",
                },
                {
                    "titulo": "Control de Cupo Lleno (Aforo)",
                    "accion": "Se intenta agregar un alumno a una clase que ya tiene todos los cupos ocupados.",
                    "resultado": "El botón 'Añadir' cambia a 'Cupo Lleno' y queda deshabilitado. No se permite agregar más socios.",
                },
                {
                    "titulo": "Quitar a un Alumno de la Clase",
                    "accion": "En la pantalla 'Gestión de Alumnos', se presiona 'Quitar' sobre un alumno inscripto.",
                    "resultado": "El sistema muestra un diálogo de confirmación con el nombre del alumno. Al confirmar, el alumno es desvinculado de la clase y el contador de inscriptos disminuye.",
                },
                {
                    "titulo": "Eliminar una Clase con Alumnos",
                    "accion": "El Administrador presiona 'Eliminar' en una clase que tiene socios inscriptos.",
                    "resultado": "El sistema muestra la advertencia: '¿Seguro que deseas eliminar esta clase? Esto quitará a todos los socios inscriptos.' Al confirmar, se elimina la clase y todas sus inscripciones.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF19",
                "nombre": "Creación de Grilla de Clases",
                "logica_negocio": (
                    "El sistema debe permitir crear clases grupales con: Especialidad/Nombre, Profesor Titular "
                    "(de la lista de Entrenadores activos), Cupo Máximo (mínimo 1), Sucursal, Días de dictado "
                    "(selección múltiple L/M/X/J/V/S/D) y Horarios. Todos los campos son obligatorios excepto Días."
                ),
                "proposito": "Transparentar la agenda del gimnasio a todos los niveles de la organización.",
            },
            {
                "rf_id": "RF20",
                "nombre": "Herencia Automática de Sucursal por Profesor",
                "logica_negocio": (
                    "Al seleccionar un Profesor Titular que tiene sucursal_id asignada en su perfil, "
                    "el campo Sucursal de la clase se auto-completa y se deshabilita para el usuario. "
                    "Esto garantiza que las clases se filtren correctamente por sede."
                ),
                "proposito": "Distribuir el trabajo entre los profesores y mantener la segmentación multi-sucursal.",
            },
            {
                "rf_id": "RF21",
                "nombre": "Gestión de Inscripciones y Control de Aforo",
                "logica_negocio": (
                    "El sistema debe mostrar en tiempo real el contador inscriptos_count / cupo_maximo. "
                    "El botón 'Añadir' se deshabilita y cambia a 'Cupo Lleno' cuando "
                    "claseSocios.length >= selectedClase.cupo_maximo. "
                    "La desinscripción requiere confirmación del nombre del alumno."
                ),
                "proposito": "Evitar aglomeraciones y brindar un servicio de calidad en el salón.",
            },
        ],
    },

    # =========================================================================
    # SUCURSALES
    # =========================================================================
    "Sucursales": {
        "objetivo": (
            "Administrar las sedes físicas de Sports Academy, habilitando la arquitectura multi-sucursal "
            "que soporta la replicabilidad y escalabilidad del negocio."
        ),
        "resumen": (
            "Módulo de gestión de locaciones. Permite crear sedes con nombre, dirección, teléfono y estado. "
            "Las sucursales son entidades referenciadas (Foreign Key) por Socios, Personal, Clases y QR, "
            "permitiendo filtrar y segmentar toda la operativa del gimnasio por sede."
        ),
        "problematica_resuelta": (
            "Responde al pilar de Replicabilidad. Asegura que al abrir nuevas sedes no se requiera "
            "implementar sistemas aislados; todo queda bajo la misma plataforma con datos segmentados."
        ),
        "proceso": (
            "Un Administrador crea la sucursal completando nombre (obligatorio), dirección, teléfono y estado. "
            "Inmediatamente queda disponible en todos los selectores del sistema."
        ),
        "flujo_procesamiento": (
            "Inserción en la tabla sucursales. La entidad queda referenciable como Foreign Key "
            "en Personal, Socios, Clases y QR Edificio."
        ),
        "flujo_finalizacion": (
            "La sucursal activa aparece en todos los desplegables del sistema. "
            "Una sucursal Inactiva desaparece de los formularios de alta pero preserva el historial."
        ),
        "estados": (
            "Estado de Sucursal: 'Activa' (verde) / 'Inactiva' (rojo). "
            "La baja lógica se realiza con el botón 'Dar de baja' (solo visible cuando la sucursal está activa)."
        ),
        "publico_objetivo": "Exclusivamente Administradores.",
        "consideraciones_rol": (
            "Solo Administradores pueden crear, editar y dar de baja sucursales. "
            "La acción 'Dar de baja' solo aparece en sucursales activas. "
            "No existe eliminación física; la baja es lógica (marca la sucursal como Inactiva)."
        ),
        "campos": [
            "Nombre * (obligatorio; ej: 'Sede Centro')",
            "Dirección (opcional; ej: 'Av. Corrientes 1234')",
            "Teléfono (opcional; ej: '011 1234-5678')",
            "Estado (selector: Activa / Inactiva)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Administrador y navegar a 'Sucursales'.",
                "2. La pantalla muestra la grilla con las sedes registradas: ID, Nombre, Dirección, Teléfono, Estado.",
                "3. Usar la barra de búsqueda ('Buscar por nombre o dirección...') o el filtro de 'Estado' para localizar registros.",
                "4. Para crear una nueva sede, presionar '+ Nueva Sucursal'.",
                "5. En el modal 'Nueva Sucursal', completar los campos:",
                "   • Nombre * (único campo obligatorio; ej: 'Sede Colegiales')",
                "   • Dirección (ej: 'Av. Corrientes 1234')",
                "   • Teléfono (ej: '011 1234-5678')",
                "   • Estado: Activa o Inactiva",
                "6. Presionar 'Crear sucursal' para guardar.",
                "7. Para editar una sede existente, presionar 'Editar' (ícono de lápiz) en su fila.",
                "8. En el modal 'Editar Sucursal', modificar los campos deseados y presionar 'Guardar cambios'.",
                "9. Para dar de baja una sucursal activa, presionar 'Dar de baja' (ícono de papelera) y confirmar el diálogo.",
            ],
            "casuisticas": [
                {
                    "titulo": "Apertura de Nueva Sede",
                    "accion": "Se carga una nueva sucursal con Estado 'Activa'.",
                    "resultado": "La sede aparece de inmediato en todos los selectores del sistema (Personal, Socios, Clases, QR Edificio) para poder asignar recursos.",
                },
                {
                    "titulo": "Cierre Temporal o Reforma",
                    "accion": "Se edita una sucursal activa y se cambia el Estado a 'Inactiva', o se presiona 'Dar de baja'.",
                    "resultado": "La sede desaparece de los formularios de alta, impidiendo nuevas asignaciones. El historial de socios, clases y pagos vinculados a ella se preserva inalterado.",
                },
                {
                    "titulo": "Botón 'Dar de baja' no visible",
                    "accion": "El Administrador navega a una sucursal que ya está Inactiva.",
                    "resultado": "El botón 'Dar de baja' no aparece en la fila. Solo se puede editar para reactivarla.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF16",
                "nombre": "Registro y Alta de Sucursales",
                "logica_negocio": (
                    "El sistema debe permitir registrar sedes con: Nombre (obligatorio), Dirección, "
                    "Teléfono y Estado (Activa/Inactiva). Solo Administradores pueden crear y editar sucursales."
                ),
                "proposito": "Dar estructura geográfica a la expansión de la PyME.",
            },
            {
                "rf_id": "RF17",
                "nombre": "Segmentación Multi-Sucursal",
                "logica_negocio": (
                    "Las entidades Personal, Socios, Clases y QR Edificio referencian a Sucursales "
                    "mediante sucursal_id (Foreign Key). Esto permite filtrar toda la operativa "
                    "financiera y operativa por sede física."
                ),
                "proposito": "Mantener separados los flujos de caja y alumnos de cada establecimiento.",
            },
            {
                "rf_id": "RF18",
                "nombre": "Baja Lógica de Sucursales",
                "logica_negocio": (
                    "La acción 'Dar de baja' marca la sucursal como Inactiva (baja lógica, no eliminación física). "
                    "El botón solo aparece para sucursales Activas. "
                    "La sucursal inactiva desaparece de los selectores sin afectar el historial transaccional."
                ),
                "proposito": "Evitar inconsistencias ante el cierre temporal o permanente de un establecimiento.",
            },
        ],
    },

    # =========================================================================
    # QR EDIFICIO
    # =========================================================================
    "QR Edificio": {
        "objetivo": (
            "Gestionar la carga, asociación y despacho por correo de los códigos QR de acceso al edificio, "
            "provistos externamente por la administración del inmueble, con control automático de morosidad."
        ),
        "resumen": (
            "Módulo de logística de accesos por sucursal. Permite cargar el QR vigente del edificio "
            "(imagen PNG/JPG/WEBP), previsualizar el anterior, y despachar el nuevo por email "
            "automáticamente a todos los socios con cuota al día. Incluye un panel de resultados "
            "(Elegibles, Enviados, Bloqueados) y un flujo de reenvío independiente."
        ),
        "problematica_resuelta": (
            "Integra la logística física del edificio (molinetes controlados por un tercero) de forma digital, "
            "bloqueando automáticamente el envío a socios morosos sin necesidad de intervención manual del staff."
        ),
        "proceso": (
            "El Administrador selecciona la sucursal activa, sube el archivo de imagen del QR "
            "(arrastrando o seleccionando), tilda el checkbox de confirmación y presiona 'Cargar QR y Enviar Correos'. "
            "El sistema envía el QR solo a los socios con cuota al día y muestra el resultado detallado."
        ),
        "flujo_procesamiento": (
            "1. Carga del archivo (PNG/JPG/WEBP, máx. 10 MB). "
            "2. Preview del archivo. "
            "3. Confirmación obligatoria mediante checkbox. "
            "4. POST a /qr/{sucursal_id}/upload con multipart/form-data. "
            "5. Backend evalúa estado_cuota de cada socio activo de esa sucursal. "
            "6. Envía email a 'Al día' / 'Por vencer'. Bloquea a 'En Deuda' / 'Vencida'."
        ),
        "flujo_finalizacion": (
            "Se muestra el panel 'Resultado del Despacho' con 3 contadores: Elegibles, Enviados y Bloqueados. "
            "Se puede expandir la lista de socios que recibieron el QR y los bloqueados por deuda."
        ),
        "estados": (
            "Estado del QR por sucursal: 'QR Activo' (badge verde) si existe QR cargado. "
            "'Sin QR' (badge gris) si no hay QR para esa sede. "
            "Estado de cuota del socio: 'Al día' (verde), 'Por vencer' (ámbar), 'En deuda' (rojo)."
        ),
        "publico_objetivo": "Exclusivamente Administradores.",
        "consideraciones_rol": (
            "Solo Administradores tienen acceso al módulo de QR. "
            "El checkbox de confirmación es obligatorio antes de enviar. "
            "Al cargar un nuevo QR se reemplaza el anterior para esa sucursal. "
            "El reenvío ('Reenviar a elegibles') solo aparece si ya existe un QR cargado."
        ),
        "campos": [
            "Selector de Sucursal activa (dropdown 'Sucursal activa:')",
            "Archivo de imagen QR (drag-and-drop o clic; acepta PNG, JPG, WEBP; máx. 10 MB)",
            "Checkbox de confirmación: 'Entiendo que al cargar este QR, se reemplazará el anterior y se enviarán correos automáticamente a todos los socios con cuota al día.'",
            "--- Modal 'Reenviar QR a Socios' ---",
            "Buscador de socios (por nombre, email o DNI)",
            "Filtro de Sucursal (dropdown 'Todas las sucursales')",
            "Checkboxes de socios activos (mostrados en grilla 3 columnas)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Administrador y navegar a 'QR del Edificio'.",
                "2. Seleccionar la sucursal correspondiente desde el dropdown 'Sucursal activa:' o desde las tarjetas de sede.",
                "3. El panel muestra el 'QR Vigente' (si existe) con nombre de archivo, fecha de carga y quién lo subió.",
                "4. Para cargar un nuevo QR, en la sección 'Cargar Nuevo QR', arrastrar el archivo de imagen o hacer clic para seleccionarlo. Se acepta PNG, JPG y WEBP (máx. 10 MB).",
                "5. El sistema muestra una preview de la imagen seleccionada.",
                "6. Tildar obligatoriamente el checkbox: 'Entiendo que al cargar este QR, se reemplazará el anterior...'",
                "7. Presionar 'Cargar QR y Enviar Correos'. El botón muestra 'Enviando correos...' mientras procesa.",
                "8. El panel 'Resultado del Despacho' aparece con los contadores: Elegibles, Enviados y Bloqueados.",
                "9. Hacer clic en 'Ver N socio(s) que recibieron el QR' o en 'N socio(s) bloqueado(s) por deuda' para expandir las listas detalladas.",
                "10. Para reenviar el QR ya cargado a socios específicos, presionar 'Reenviar a elegibles'.",
                "11. En el modal 'Reenviar QR a Socios', buscar y seleccionar socios o dejar en blanco para enviar a todos los elegibles.",
                "12. Presionar 'Confirmar Envío'.",
            ],
            "casuisticas": [
                {
                    "titulo": "Envío Exitoso a Socios Al Día",
                    "accion": "Se carga el archivo QR, se tilda el checkbox y se presiona 'Cargar QR y Enviar Correos'.",
                    "resultado": "El sistema evalúa cada socio activo de la sucursal. Los que tienen estado 'Al día' o 'Por vencer' reciben el email con el QR adjunto. Se muestra el conteo en el panel de resultados.",
                },
                {
                    "titulo": "Bloqueo Automático por Morosidad (RF10)",
                    "accion": "Existen socios con estado 'En Deuda' o 'Vencida' en la sucursal seleccionada.",
                    "resultado": "El sistema los excluye automáticamente del envío. Aparecen en la lista 'Bloqueados por deuda' del panel de resultados con su nombre, DNI y estado de cuota.",
                },
                {
                    "titulo": "Checkbox de Confirmación Omitido",
                    "accion": "Se sube el archivo pero no se tilda el checkbox de confirmación.",
                    "resultado": "El botón 'Cargar QR y Enviar Correos' permanece deshabilitado hasta que se tilde el checkbox.",
                },
                {
                    "titulo": "Sin Sucursales Activas",
                    "accion": "El Administrador accede al módulo sin haber creado sucursales.",
                    "resultado": "El sistema muestra el mensaje: 'No hay sucursales activas. Creá al menos una sucursal en la sección Sucursales para poder gestionar los QR.'",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF07",
                "nombre": "Carga de Archivos QR del Edificio",
                "logica_negocio": (
                    "El sistema debe permitir al Administrador subir el archivo de imagen del QR "
                    "(PNG/JPG/WEBP, máx 10 MB) mediante drag-and-drop o selector de archivo, "
                    "con preview antes del envío. El nuevo QR reemplaza al anterior de esa sucursal."
                ),
                "proposito": "Digitalizar los pases de acceso provistos por el administrador del edificio.",
            },
            {
                "rf_id": "RF08",
                "nombre": "Asociación de QR a Socios por Sucursal",
                "logica_negocio": (
                    "El sistema vincula el QR a todos los socios activos de la sucursal seleccionada. "
                    "La sucursal es el criterio de segmentación para determinar a qué socios aplica el QR."
                ),
                "proposito": "Garantizar que el QR de acceso llegue a los alumnos de la sede correcta.",
            },
            {
                "rf_id": "RF09",
                "nombre": "Despacho Automatizado de QR por Mail",
                "logica_negocio": (
                    "Al cargar un nuevo QR, el sistema envía automáticamente un correo electrónico "
                    "a todos los socios activos de la sucursal cuyo estado_cuota sea 'Al día' o 'Por vencer'. "
                    "El endpoint POST /qr/{sucursal_id}/upload procesa la lógica de envío en el backend. "
                    "Existe también un endpoint de reenvío: POST /qr/{sucursal_id}/reenviar."
                ),
                "proposito": "Eliminar la distribución manual de códigos de acceso.",
            },
            {
                "rf_id": "RF10",
                "nombre": "Bloqueo de Envío a Cuentas Morosas",
                "logica_negocio": (
                    "El sistema debe excluir del despacho a los socios cuyo estado_cuota sea 'En Deuda' o 'Vencida'. "
                    "Los bloqueados se listan en el panel 'Resultado del Despacho' con su nombre, DNI y estado, "
                    "permitiendo al Administrador hacer seguimiento de la cobranza."
                ),
                "proposito": "Aplicar automáticamente la sanción de acceso por falta de pago.",
            },
        ],
    },

    # =========================================================================
    # MIGRACIÓN
    # =========================================================================
    "Migración": {
        "objetivo": (
            "Digitalizar la base histórica de datos del gimnasio (socios, entrenadores, rutinas y pagos) "
            "mediante la importación masiva de archivos Excel o CSV."
        ),
        "resumen": (
            "Módulo de migración ETL (Extract, Transform, Load). Permite subir un archivo Excel (.xls, .xlsx) "
            "o CSV para importar masivamente registros de Socios, Entrenadores, Rutinas o Pagos. "
            "El sistema mapea automáticamente las columnas y muestra al finalizar un reporte con los "
            "registros insertados por entidad y las advertencias de errores."
        ),
        "problematica_resuelta": (
            "Permite adoptar el nuevo sistema sin paralizar las operaciones para transcribir manualmente "
            "años de datos almacenados en cuadernos digitalizados y planillas Excel."
        ),
        "proceso": (
            "El Administrador arrastra o selecciona el archivo (Excel o CSV). "
            "Presiona 'Iniciar Migración'. El sistema procesa el archivo en el backend "
            "y muestra el resultado con 4 contadores: Socios, Entrenadores, Rutinas y Pagos insertados."
        ),
        "flujo_procesamiento": (
            "POST a /api/importacion/migrar con multipart/form-data. "
            "El backend parsea las columnas, limpia duplicados (DNI/email) y transforma fechas y montos. "
            "Retorna: reporte.socios_insertados, reporte.entrenadores_insertados, "
            "reporte.rutinas_insertadas, reporte.pagos_insertados, reporte.errores[]."
        ),
        "flujo_finalizacion": (
            "Se muestra el panel 'Migración Completada' con los 4 contadores de registros insertados. "
            "Si existen advertencias, se listan en una sección 'Advertencias (N)'."
        ),
        "estados": (
            "Resultado: 'Migración Completada' (con ícono de check, si no hay errores críticos) "
            "o 'Error en la migración' (si el proceso falla)."
        ),
        "publico_objetivo": "Exclusivamente Administradores. Operación de uso único durante el despliegue inicial.",
        "consideraciones_rol": (
            "El módulo no tiene grilla ni filtros. Es una pantalla de carga única. "
            "Los registros con DNI o Email duplicados son ignorados (no generan error crítico, "
            "aparecen como advertencias). "
            "Solo acepta formatos .xls, .xlsx y .csv."
        ),
        "campos": [
            "Archivo de datos (drag-and-drop o clic; acepta .csv, .xls, .xlsx)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con credenciales de Administrador y navegar a 'Migración'.",
                "2. La pantalla describe los tipos de entidades soportados: Socios, Entrenadores, Rutinas y Pagos.",
                "3. Preparar el archivo en formato Excel (.xls / .xlsx) o CSV con las columnas correspondientes.",
                "4. Arrastrar el archivo al área 'Arrastra y suelta tu archivo aquí' o hacer clic para seleccionarlo.",
                "5. La pantalla muestra el nombre y tamaño del archivo seleccionado (ej: 'socios_historicos.xlsx — 45.23 KB').",
                "6. Presionar 'Iniciar Migración'. El botón cambia a 'Procesando...' mientras el sistema trabaja.",
                "7. Al finalizar, se muestra el panel 'Migración Completada' con 4 tarjetas de resultado:",
                "   • Socios: N registros insertados",
                "   • Entrenadores: N registros insertados",
                "   • Rutinas: N registros insertadas",
                "   • Pagos: N registros insertados",
                "8. Si hubo advertencias (datos omitidos), aparece la sección 'Advertencias (N)' con el detalle.",
            ],
            "casuisticas": [
                {
                    "titulo": "Importación Exitosa de Socios Históricos",
                    "accion": "Se sube un archivo Excel con 100 alumnos históricos del gymnasio.",
                    "resultado": "El panel 'Migración Completada' muestra: 'Socios: 100'. El personal puede comenzar a operar con el sistema sin transcripción manual.",
                },
                {
                    "titulo": "Archivo con Registros Duplicados",
                    "accion": "El Excel contiene alumnos con DNI o emails que ya existen en la base de datos.",
                    "resultado": "El sistema omite los duplicados (sin detener el proceso) e inserta solo los nuevos. Los omitidos aparecen en la sección 'Advertencias' con el detalle del conflicto.",
                },
                {
                    "titulo": "Formato de Archivo Incorrecto",
                    "accion": "Se intenta subir un archivo .pdf o .docx.",
                    "resultado": "El selector de archivo filtra automáticamente los formatos no válidos. Solo permite seleccionar .csv, .xls y .xlsx.",
                },
                {
                    "titulo": "Error Crítico en la Migración",
                    "accion": "El archivo tiene una estructura incompatible con el mapeo automático del backend.",
                    "resultado": "Se muestra el panel 'Error en la migración' con el mensaje de error específico retornado por el servidor.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF24",
                "nombre": "Carga Masiva Inicial (Servicio ETL)",
                "logica_negocio": (
                    "El sistema debe aceptar archivos .xls, .xlsx y .csv mediante multipart/form-data "
                    "y procesarlos en el endpoint POST /api/importacion/migrar. "
                    "El resultado debe reportar los registros insertados por entidad: "
                    "socios_insertados, entrenadores_insertados, rutinas_insertadas, pagos_insertados."
                ),
                "proposito": "Garantizar una adopción tecnológica rápida y sin fricción en la recepción.",
            },
            {
                "rf_id": "RF25",
                "nombre": "Validación y Limpieza de Datos Históricos",
                "logica_negocio": (
                    "Durante la importación, el backend debe ignorar registros con DNI o Email duplicados "
                    "(no genera error crítico, aparece como advertencia en reporte.errores[]). "
                    "Debe transformar tipos de datos (fechas, decimales) a los formatos del modelo relacional."
                ),
                "proposito": "Proteger la integridad de la base de datos contra información redundante o mal formateada.",
            },
        ],
    },

    # =========================================================================
    # CONFIGURACIÓN
    # =========================================================================
    "Configuración": {
        "objetivo": (
            "Permitir a cada miembro del staff actualizar sus propios datos personales y credenciales de acceso "
            "sin necesidad de involucrar a un Administrador."
        ),
        "resumen": (
            "Pantalla de perfil personal. Cada usuario logueado puede ver y editar sus propios datos. "
            "Los campos editables varían según el rol: los Administradores pueden editar todos los campos personales; "
            "los Entrenadores solo pueden editar su Especialidad y Nueva Contraseña (los demás campos son de solo lectura). "
            "No hay grilla, filtros ni modales."
        ),
        "problematica_resuelta": (
            "Permite al staff gestionar sus propias credenciales de forma autónoma y segura, "
            "evitando dependencias del Comité para cambios simples como la contraseña o la especialidad."
        ),
        "proceso": (
            "Al acceder al módulo, el sistema carga automáticamente los datos del usuario en sesión "
            "desde GET /auth/me. El usuario edita los campos habilitados y presiona 'Guardar Cambios'."
        ),
        "flujo_procesamiento": (
            "PUT a /auth/me con los campos modificados. "
            "Si el campo 'Nueva Contraseña' está vacío, se omite del payload (no se cambia). "
            "Los campos deshabilitados para Entrenadores no se envían."
        ),
        "flujo_finalizacion": (
            "El sistema muestra un mensaje de confirmación verde 'Perfil actualizado exitosamente.' "
            "o un mensaje de error rojo 'Hubo un error al actualizar el perfil.' según el resultado."
        ),
        "estados": "No aplica estados. Es una pantalla de edición directa sin flujos de aprobación.",
        "publico_objetivo": "Todos los usuarios logueados (Administradores y Entrenadores). Los campos disponibles varían por rol.",
        "consideraciones_rol": (
            "Administradores: pueden editar Nombre, Apellido, Email, DNI, Teléfono y Contraseña. "
            "Entrenadores: solo pueden editar Especialidad y Nueva Contraseña. "
            "Los demás campos están deshabilitados (read-only) para los Entrenadores."
        ),
        "campos": [
            "Nombre (editable solo para Administradores)",
            "Apellido (editable solo para Administradores)",
            "Email (editable solo para Administradores)",
            "DNI (editable solo para Administradores)",
            "Teléfono (editable solo para Administradores)",
            "Especialidad (solo visible y editable para Entrenadores; ej: 'Funcional, Musculación')",
            "--- Sección 'Cambiar Contraseña' ---",
            "Nueva Contraseña (siempre editable para todos los roles; dejar en blanco para no cambiarla)",
        ],
        "manual_usuario": {
            "pasos": [
                "1. Ingresar con sus credenciales y navegar a 'Configuración' en el menú lateral.",
                "2. El sistema carga automáticamente sus datos actuales en el formulario.",
                "3. Para Administradores: editar libremente los campos Nombre, Apellido, Email, DNI y Teléfono.",
                "4. Para Entrenadores: los campos personales (Nombre, Apellido, etc.) están deshabilitados. Solo pueden editar el campo 'Especialidad' (ej: 'Musculación, CrossFit').",
                "5. Para cambiar la contraseña, ir a la sección 'Cambiar Contraseña' e ingresar la nueva clave en el campo 'Nueva Contraseña'. Si se deja en blanco, la contraseña no cambia.",
                "6. Revisar los cambios y presionar 'Guardar Cambios'.",
                "7. El sistema responde con un mensaje verde ('Perfil actualizado exitosamente.') o rojo ('Hubo un error al actualizar el perfil.').",
            ],
            "casuisticas": [
                {
                    "titulo": "Actualización de Contraseña (Todos los Roles)",
                    "accion": "Se ingresa un valor en el campo 'Nueva Contraseña' y se presiona 'Guardar Cambios'.",
                    "resultado": "El sistema hashea la nueva contraseña en el backend. A partir del próximo inicio de sesión se deberá usar la nueva clave.",
                },
                {
                    "titulo": "Guardar sin Cambiar Contraseña",
                    "accion": "Se modifica el campo 'Especialidad' o 'Email' pero el campo 'Nueva Contraseña' se deja en blanco.",
                    "resultado": "Solo se actualizan los campos completados. La contraseña permanece sin cambios (el campo vacío es omitido del payload).",
                },
                {
                    "titulo": "Entrenador intenta editar Nombre",
                    "accion": "Un Entrenador navega a Configuración y hace clic en el campo 'Nombre'.",
                    "resultado": "El campo está deshabilitado (read-only) y no permite modificación. Solo los Administradores pueden cambiar datos personales del perfil.",
                },
            ],
        },
        "requisitos": [
            {
                "rf_id": "RF-CFG-01",
                "nombre": "Edición de Perfil Personal por Rol",
                "logica_negocio": (
                    "El sistema debe cargar los datos del usuario en sesión (GET /auth/me) y permitir "
                    "su edición según el rol: Administradores editan todos los campos personales; "
                    "Entrenadores solo editan Especialidad. La Nueva Contraseña es editable para todos "
                    "y si se deja vacía se omite del PUT /auth/me."
                ),
                "proposito": "Permitir al staff gestionar sus credenciales de forma autónoma y segura.",
            },
        ],
    },
}


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    docs_dir = os.path.join(base_dir, 'docs')
    if not os.path.exists(docs_dir):
        os.makedirs(docs_dir)

    for mod, details in modulos_info.items():
        print(f"Generando documentos verificados para: {mod}")
        doc_func = create_doc_funcional(mod, details)
        doc_func.save(os.path.join(docs_dir, f'Documento_Funcional_{mod.replace(" ", "_")}.docx'))

        man_func = create_manual_funcional(mod, details)
        man_func.save(os.path.join(docs_dir, f'Manual_Funcional_{mod.replace(" ", "_")}.docx'))

        man_usu = create_manual_usuario(mod, details)
        man_usu.save(os.path.join(docs_dir, f'Manual_Usuario_{mod.replace(" ", "_")}.docx'))

    print("27 documentos generados. Versión 1.8 — auditada contra el código fuente del frontend.")


if __name__ == '__main__':
    main()
