# Prompt de Mejores Prácticas y Calidad de Código (OKR)

Este documento complementa el `prompt_for_coding.md` con un enfoque estricto en la calidad de código, refactorización y estándares exigidos por el equipo de arquitectura (Lead Developer feedback).

## Atrictamente no ejecutar comandos de Git

## 1. Filosofía de Desarrollo
- **Separación de Responsabilidades (SoC):** La lógica de transformación o parseo de datos debe estar separada de la lógica de negocio y de la UI.
- **Principio DRY (Don't Repeat Yourself):** Si una lógica, validación o bloque de código se repite más de dos veces, **debe** extraerse a un método o componente reutilizable.
- **Unificación de Funcionalidades Similares:** Si dos métodos realizan tareas estructuralmente casi idénticas (ej. sincronizar datos totales vs. filtrados), **deben** unificarse en un único método parametrizado. Evitar la creación de métodos "espejo" que clonen la lógica algorítmica.
- **Programación Defensiva:** Anticipar nulos y errores de formato sin romper el flujo de la aplicación.
- **Legibilidad sobre Celeridad:** El código se lee muchas más veces de las que se escribe.
- **Limpieza de Código:** No dejar bloques de código vacíos (ej. `if` o `catch` sin contenido ni comentario). Si un bloque vacío es intencional, debe documentarse el porqué.
- **Eliminación de Código Muerto:** Métodos, variables o imports que no se utilicen en ningún lugar del código **deben** eliminarse. No dejes funciones "por si acaso"; el control de versiones permite recuperarlas si son necesarias en el futuro.
- **Responsabilidad Única en Métodos (SRP):** Si un método realiza múltiples tareas distintas (ej. inicializar providers, poblar controladores, resolver permisos y cargar datos en background), **debe** descomponerse en métodos privados especializados, de modo que cada uno tenga una única responsabilidad clara. Aplicar tanto en Java como en Dart/Flutter.
- **Límite de Líneas por Archivo:** Ningún archivo de código fuente debe superar las **500 líneas**. Si un archivo crece más allá de ese umbral, es una señal clara de que acumula demasiadas responsabilidades y **debe** dividirse en archivos más pequeños y especializados (ej. extraer widgets a su propio archivo, separar clases de parseo, etc.). Esta regla aplica tanto a archivos `.dart` como `.java`.

## 2. Java (Backend - API & Gateway)

### Manejo de Nulos y Opcionales
- **Evitar retornos `null`:** Para métodos de búsqueda o parseo, devolver `Optional<T>`.
- **Patrón Try-Parse:** Implementar métodos `tryParse...` que retornen `Optional` y métodos `get...OrDefault` para simplificar el uso en servicios.
- **Validación Temprana:** Realizar comprobaciones rápidas (ej. `String.startsWith`, `isEmpty`) antes de entrar en bloques pesados de procesamiento o bucles.

### Manejo de Excepciones y Logging
- **Preservar el Stack Trace:** Al loguear un error dentro de un bloque `catch`, siempre pasar el objeto de la excepción como último argumento para que el logger imprima el stack trace completo.
    - *Incorrecto:* `LOG.error("Error: {}", e.getMessage());`
    - *Correcto:* `LOG.error("Error: {}", e.getMessage(), e);`
- **Nivel de Log adecuado:** Utilizar el nivel correcto de acuerdo al propósito del mensaje. No usar `log.warn` para trazas de rendimiento, depuración de caché ni flujos normales de ejecución:
    - `log.debug` → Trazas de performance (`[PERF]`, tiempos de ejecución), operaciones de caché (hit/miss/clear), detalle paso a paso de flujos normales, búsqueda de usuarios, diagnósticos de mapeo.
    - `log.info` → Eventos operacionales significativos (inicio/fin de procesos batch, resultados de operaciones mayores).
    - `log.warn` → Situaciones inesperadas pero recuperables: errores en bloques `catch`, entidades no encontradas que afectan funcionalidad, llamadas externas fallidas, fallbacks activados por error, tokens no disponibles.
    - `log.error` → Errores no recuperables que impiden completar la operación.

### Optimización de Lógica
- **Validaciones Centralizadas:** Si una validación de campos se repite en múltiples métodos de un servicio (ej. `create` y `update`), extraerla a un método privado (ej. `validarCamposTipoLogro(dto)`) para evitar duplicidad.
- **No Hardcode:** Definir constantes `static final` para límites, configuraciones o valores de reglas de negocio en lugar de usar literales directos en el código.
    - **Strings de estado de dominio** (ej. `"pendiente"`, `"accepted"`, `"declined"`) **deben** centralizarse en una clase de constantes dedicada (ej. `EstadoColaborador`) con métodos helper de comparación (ej. `isPendiente(estado)`, `isAccepted(estado)`) que acepten variantes bilingües y sean case-insensitive. Nunca comparar directamente con literales de estado dispersos por el código.
- **Comparación Defensiva de Strings:** Preferir `equalsIgnoreCase` sobre `.equals()` al comparar strings de estado o clasificación, para evitar fallos silenciosos por diferencias de casing. Consolidar la lógica de comparación en métodos helper cuando existan variantes bilingües del mismo estado.
- **Eficiencia en Procesamiento:** 
    - Si una validación afecta a todos los elementos de una lista, intenta resolverla fuera del bucle o usa "fast-fail".
    - **PROHIBIDO realizar consultas a base de datos dentro de bucles o métodos de ordenamiento (`sort`).** Recuperar toda la información necesaria en una sola consulta previa y procesar en memoria.
- **Inyección de Dependencias:** Mantener los servicios limpios. Si un servicio crece mucho, delegar lógica de utilidad a componentes especializados.
- **Responsabilidad Única (SRP):** Evitar métodos que realicen demasiadas tareas. Si un método supera las 50-60 líneas, descomponer en métodos privados especializados (ej: `prepareData`, `executeFilter`, `formatResult`).

### Filtros y Gestión de Jerarquías
- **Visibilidad-Primero:** Los filtros de negocio (por equipo, por fecha, etc.) deben ejecutarse siempre sobre el conjunto de datos que el usuario ya tiene permitido ver según sus roles. Nunca omitir la capa de permisos subyacente.
- **Seguridad en Recursividad:** En estructuras jerárquicas (árboles), implementar salvaguardas contra recursividad infinita (Stack Overflow). Validar que un elemento no sea padre de sí mismo y considerar límites de profundidad si la estructura es propensa a ciclos. **Importante:** Unificar la validación de profundidad en un helper y dejar una traza de log (`debugPrint` en Flutter o `LOG` en Java) cuando se alcance el límite para facilitar el diagnóstico.
- **Validación de Entidades:** Siempre validar que las entidades o parámetros de entrada en métodos de servicio no sean `null` antes de procesarlos.
- **Lógica de Promoción:** Al filtrar estructuras de árbol, si un nodo intermedio es descartado pero tiene descendientes que cumplen el filtro, estos deben ser "promocionados" a niveles superiores para evitar la pérdida de información y asegurar la integridad jerárquica.
- **Consolidación de Verificaciones:** Reutilizar métodos de utilidad para validaciones comunes (ej: pertenencia a equipos, estados de colaboradores) para asegurar que un cambio en la regla de negocio se refleje en todo el sistema.

## 3. Flutter / Dart (UI)

### Seguridad de Tipos y Null Safety
- **PROHIBIDO el operador `!`:** No utilices la aserción forzada (`variable!`). Es una fuente común de errores "Null check operator used on a null value".
- **Alternativas Seguras:**
    - Usar operadores de cohesión nula: `variable ?? defaultValue`.
    - Navegación segura: `variable?.property`.
    - Desestructuración: `if (variable != null) { ... }`.
- **Usar `trim()` al validar strings vacíos/no vacíos:** Al verificar si un `String?` tiene contenido significativo, siempre aplicar `.trim()` antes de comprobar `.isEmpty` / `.isNotEmpty`. Esto evita considerar como válida una cadena que solo contiene espacios en blanco.
    - *Incorrecto:* `mensajeReinvitacion?.isNotEmpty == true`
    - *Correcto:* `mensajeReinvitacion != null && mensajeReinvitacion!.trim().isNotEmpty`
    - *Alternativa null-safe:* `(mensajeReinvitacion ?? '').trim().isNotEmpty`

### Estilos y Recursos Centralizados
- **Cero Colores Hardcodeados:** Nunca uses `Color(0xFF...)` directamente en los Widgets.
    - Usa `ColorApp.nombreDelColor` definido en `lib/res/data/colors.dart`.
    - Si un color se usa en más de un lugar, debe estar en la clase de constantes.
- **Tipografía y Estilos de Texto:** Preferir el uso de `Styles.nombreDelEstilo` de `lib/res/data/styles.dart` o el `Theme.of(context).textTheme` del sistema.

### Estructura de Widgets y Limpieza
- **Reutilización de Lógica de UI:** Si ves lógica similar en bloques `if/else` (ej. creación de iconos o paddings), extráela a un método helper (ej. `_obtenerIconoDelItem(item)`) para evitar duplicidad de código.
- **Validación de Formularios:** Centralizar actualizaciones de estado de validación repetitivas en métodos específicos del Provider o del Page para no repetir bloques de `updateFieldState` o listeners idénticos.
- **Rendimiento en Listas:** Para listas extensas (ej. más de 50-100 elementos), utilizar `ListView.builder` en lugar de `ListView` estándar para permitir el renderizado perezoso (lazy rendering) y evitar problemas de memoria.
- **Ciclo de Vida y Asincronía:** 
    - Evitar disparar peticiones asíncronas en `initState` usando solo `addPostFrameCallback` sin manejo de estado. 
    - Preferir el uso de `FutureBuilder` o gestionar explícitamente el estado de carga (`loading`). 
    - Siempre verificar `if (!mounted) return;` después de una operación `async` antes de usar el `BuildContext`.
    - **Gestión de Ciclo de Vida en Providers Persistentes:** Cuando un Provider es persistente (vive más que la página) y posee `Controllers` (ej. `MultiSelectController`), **preferir** reinicializarlos (`new Controller()`) en lugar de llamar a `dispose()`. Esto evita errores 'used after disposed' si los widgets hijos aún intentan acceder al controller durante su fase de desmontaje.
- **Evitar "Valores Mágicos" (Hardcodeados):** 
    - No uses números o strings directamente para reglas de negocio o validaciones (ej: `if (value.length > 350)`).
    - **Dimensiones y breakpoints responsivos** (ej. `width > 800`, porcentajes como `0.35`) **deben** definirse como constantes en la clase `Dimens` (`lib/res/data/dimens.dart`). Usar la categoría adecuada: `bp` para breakpoints (ej. `bpSideSheet`), `s...Percent` para porcentajes responsivos (ej. `s35Percent`).
    - **Strings de estado de dominio** (ej. `'pendiente'`, `'aceptado'`, `'rechazado'`) **deben** definirse como constantes en `constants.dart` (ej: `estadoColaboradorPendiente`). Nunca usar literales de estado directamente en providers, widgets o modelos.
    - Usa constantes centralizadas en `constants.dart` o dentro de la clase correspondiente.
    - **Sincronización de Identificadores:** Al guardar datos con IDs críticos (UUIDs), asegurar que tanto el campo visual (`tipo.text`) como la variable de código (`codeTipo`) estén sincronizados. Priorizar siempre variables dedicadas para IDs para evitar fallos por datos residuales.
- **Helpers de Formateo y Parsing:** 
    - La lógica para formatear fechas, monedas o porcentajes no debe estar "inlined" en el método `build`.
    - Centralizar el parseo de datos externos (ej. colores en hex) en funciones de utilidad robustas que incluyan manejo de errores (`try-catch`) y valores por defecto seguros.
- **Widgets Pequeños:** Si un Widget tiene demasiada lógica de UI o profundidad de árbol, extráelo a un Widget privado en el mismo archivo o a un archivo independiente.
- **Inmutabilidad y Clonación de Colecciones:** Al realizar copias superficiales (shallow copies) of objetos que contienen listas o colecciones anidadas, **debe** clonarse explícitamente la colección (ej: `List.from(original)`) para evitar que modificaciones en la estructura de la copia afecten accidentalmente a la fuente original por referencia compartida.
- **Búsqueda Insensible a Diacríticos (Acentos):** Para asegurar una buena experiencia de usuario, las búsquedas deben ser insensibles a acentos y caracteres especiales comunes (ej: "café" debe encontrar "cafe" y viceversa). Utilizar la utilidad `Util.normalizeString` para comparar textos normalizados.
- **Manejo de Errores en Pruebas Unitarias:** PROHIBIDO silenciar excepciones en los archivos de prueba (ej: `catch (_){}`). Como mínimo, registrar el error con `print` o `debugPrint` para facilitar el diagnóstico de fallos en el entorno de CI o local.
- **Secuencias de Estado Repetidas:** Si una secuencia de `setState` con la misma lógica (ej. salir de modo edición + delay + ocultar overlay) se usa en múltiples callbacks o métodos (cancelar, guardar, post-reporte, etc.), **debe** extraerse a un método privado reutilizable (ej. `_finalizeEditAndRefresh()`) para evitar código duplicado y garantizar comportamiento consistente ante futuros cambios.

## 4. Revisión de Código (Checklist para la IA)
Antes de entregar un cambio, asegúrate de:
1.  [ ] ¿He evitado el uso de `!` en Dart y manejado los nulos de forma segura?
2.  [ ] ¿He aplicado el **principio DRY** y unificado métodos con lógica similar para evitar redundancia funcional?
3.  [ ] ¿He implementado búsquedas insensibles a acentos usando `Util.normalizeString`?
4.  [ ] ¿He clonado las colecciones anidadas al copiar objetos para evitar efectos secundarios por referencia?
5.  [ ] ¿He evitado silenciar errores en los tests y proporcionado trazabilidad?
6.  [ ] ¿He movido los colores y estilos hardcodeados a `ColorApp` o `Styles`?
7.  [ ] ¿He definido los strings de estado de dominio como constantes en `constants.dart` en lugar de literales?
8.  [ ] ¿He usado `trim()` al validar si un `String?` tiene contenido significativo?
9.  [ ] ¿He usado `Optional` en Java para valores que pueden faltar?
10. [ ] ¿He centralizado los estados de dominio en clases de constantes con helpers (ej. `EstadoColaborador.isPendiente()`) tanto en Java como en Dart?
11. [ ] ¿He usado `equalsIgnoreCase` en Java para comparaciones de strings de estado y clasificación?
12. [ ] ¿He verificado que no existan consultas a DB dentro de bucles o comparadores?
13. [ ] ¿He implementado guardas contra recursividad infinita en métodos de árbol/jerarquía?
14. [ ] ¿He usado `ListView.builder` para listas potencialmente grandes?
15. [ ] ¿He verificado `mounted` antes de usar el contexto tras un `await` en Flutter?
16. [ ] ¿He asegurado que los IDs críticos (UUIDs) y sus campos de texto estén sincronizados en el guardado?
17. [ ] ¿He utilizado reinicialización de controllers en lugar de `dispose` en Providers persistentes para evitar crashes?
18. [ ] ¿He formateado el código con `dart format` o el formateador de Java?
19. [ ] ¿He eliminado métodos, variables e imports que no se usen (código muerto)?
20. [ ] ¿He verificado que los métodos largos (>50 líneas) estén descompuestos en métodos privados con responsabilidad única?
21. [ ] ¿He definido breakpoints y dimensiones responsivas como constantes en `Dimens` en lugar de literales numéricos?
22. [ ] ¿He verificado que los niveles de log (`debug`/`info`/`warn`/`error`) son apropiados y no se usa `log.warn` para trazas de diagnóstico o rendimiento?
23. [ ] ¿El archivo de código fuente tiene 500 líneas o menos? Si supera ese límite, ¿he extraído clases, widgets o utilidades a archivos separados?

---
*Basado en los lineamientos técnicos de Eduardo Estévez (Lead Dev).*
