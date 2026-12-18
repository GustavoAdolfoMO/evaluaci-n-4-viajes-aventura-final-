# Evidencias del uso de inteligencia artificial

## Contexto y fuentes revisadas

En esta iteración Codex leyó los tres proyectos del Escritorio. También se revisaron por su contenido los siguientes documentos reales:

- `Agencia de Viajes evaluacion 4/documentos_evaluacion/TI3021_U4_ES_GUIA.docx`, guía oficial del sistema, producto grupal y defensa individual.
- `Agencia de Viajes evaluacion 4/documentos_evaluacion/Rubrica ES4 Grupal.docx` y `Rubrica ES4 Individual.docx`.
- `Agencia de Viajes evaluacion 4/documentos_evaluacion/Plantilla Informe ES4 Viajes Aventura.docx`.
- `EVA4ViajesAventura/Viajes_Aventura/documentacion/informe_tecnico.docx` y documentación de requerimientos, seguridad, trazabilidad y defensa.
- `Downloads/documentacion para trabajo eva 4 .pdf`, páginas 1–4, RF-01 a RF-10 y RNF-01 a RNF-06.
- [Fragmentos de los ocho archivos de referencia](REUTILIZACION_DE_CODIGO.md), con procedencia, comparación y comprobación.

La guía exige revisar técnicamente las sugerencias de IA durante el desarrollo. Esta evidencia corresponde al trabajo de Codex. El análisis crítico, las modificaciones y la defensa personal se completan por el estudiante.

## Comparación de líneas del código ejecutable

Se cuentan líneas físicas, incluidos comentarios y líneas en blanco, excluyendo pruebas, documentación y dependencias.

| Versión | Clases | SQLite | Seguridad | Interfaz | Total |
|---|---:|---:|---:|---:|---:|
| EVA4 original | 315 | 1.045 | 98 | 591 | 2.049 |
| Portable anterior | 314 | 1.138 (incluye seguridad) | integrada | 582 | 2.034 |
| Final | 342 | 987 | 118 | 551 | 1.998 |

La versión final tiene 51 líneas menos que la EVA4 original y 36 menos que la portable. La reducción incluye la eliminación de 79 líneas del cargador de demostración original. El módulo de seguridad y la jerarquía de usuarios aumentan para incorporar explicaciones y protección de claves.

## Problemas, propuestas y decisiones comprobables

| Aspecto | Antes | Propuesta aplicada por Codex | Ventaja y límite | Evidencia |
|---|---|---|---|---|
| Login propio EVA3 | Diccionario volátil y sobrescritura de alias | Reutilizar getpass, encode y bcrypt, con alias único en SQLite, confirmación y tres intentos | Conserva cuentas; el límite es por procedimiento, no un bloqueo persistente | 01–05, 26 y terminal |
| POO de usuario | En pooecotech, contraseña temporal en atributo y permiso fijo | Usuario hereda Persona, encapsula la huella y tiene métodos de verificación y permiso. El rol se relee desde SQLite | Identidad y acceso explícitos; exige actualizar UML | 06, 07, 29 |
| Seguridad portable | PBKDF2 y clave de máscara en segunda SQLite | bcrypt con costo 12 y Fernet (separación de módulos según PDF) | Bibliotecas oficiales recuperan su función; requiere instalar dos dependencias | 05, 22, 28, 29 |
| Clave Fernet original | Variable de entorno con clave configurada manualmente | Archivo privado persistente fuera del proyecto, generado solo si no existe y no hay folios. Comprueba un token al abrir | Facilita reinicio; pérdida de clave impide recuperación. La custodia de archivos sigue siendo responsabilidad local | 28 y terminal |
| Cobros | Dos opciones (abono y pago total), un mismo método SQLite | Un menú de pago que acepta monto o Enter para saldo completo | Interfaz más corta; se conserva la comprobación de saldo dentro de la transacción | 15, 16, 24 y terminal |
| Asignar agentes | Consulta con agrupación por pendientes y orden por carga | Seleccionar primer agente registrado por ID para solicitudes de clientes; las creadas por agente conservan su asignación | Consulta sencilla, aunque no distribuye automáticamente el trabajo | 07, 27 |
| Administradores | El administrador podía crear otros administradores | Solo el administrador inicial, creado localmente. Registro privilegiado posterior limitado al agente | Reduce escalada y simplifica el menú; recuperación de cuenta administrativa queda fuera del alcance | 06, 27 |
| Catálogo | Búsqueda de paquetes adicional, búsqueda nombre o #ID en portable | Listado de paquetes y búsqueda por nombre de destino. ID sigue disponible en consultas internas y acciones de actualización/venta | Menos opciones, operaciones CRUD conservadas | 09, 12 y terminal |
| Finanzas | Menú separado de margen estimado | En el detalle de reserva confirmada del administrador se muestra margen; pagos y comisiones conservan consultas | Unifica vistas; margen es un estimado comercial, no una contabilidad completa | 16 |
| Demostración | Argumentos --crear-demo y --demo, cargador automático de cuentas y reservas ficticias | Eliminar el cargador y crear datos mediante el programa normal o la suite aislada | Un punto de ejecución; requiere registrar los ejemplos para el video | Terminal, 01–29 |
| Documentos | Pasaje podía vencer el mismo día del regreso | Todos los documentos vencen estrictamente después del regreso; pasaje también cubre la salida | Aplica el texto del RF-09 del PDF | 20–22 |
| Persistencia | SQLite con integridad y transacciones (EVA4 con IA) | Conservar claves foráneas, parámetros, historial congelado y BEGIN IMMEDIATE | Evita pérdidas por reintento y sobreventa; la aplicación opera localmente | 08–25 |

No se migraron cuentas o folios de las versiones anteriores. Se utiliza una nueva base. La biblioteca original bcrypt permite hash con salt y factor de trabajo; a partir de bcrypt 5 se comprueba el máximo de 72 bytes UTF-8. Fernet cifra y autentica datos recuperables. Fuentes: [bcrypt 5.0.0](https://pypi.org/project/bcrypt/5.0.0/), [Fernet 51.0.0](https://cryptography.io/en/51.0.0/fernet/) y [instalación de cryptography](https://cryptography.io/en/51.0.0/installation/).

## Trazabilidad y actualizaciones pendientes de los modelos originales

Los archivos originales continúan como evidencia histórica. Los siguientes ajustes se necesitan en una eventual edición del informe grupal y sus modelos para describir la versión final.

| Requerimiento / decisión | Informe y documentación que deben revisarse | Diagrama que debe revisarse |
|---|---|---|
| RF-01, RF-11, RNF-07: administrador inicial único; registro posterior de agentes | Secciones 1, 4.1, 5.1–5.2; requerimientos, matriz, pruebas y defensa | bpmn_autenticacion.drawio, casos_de_uso.drawio: retirar alta de otro administrador |
| RF-05: asignar agente de menor ID | Secciones 1, 2.1 y 4.2; RF-05 y su aceptación | bpmn_reservas.drawio: reemplazar decisión de carga por elección determinista |
| RF-06: registrar abonos y saldo desde una opción | Secciones 2.1, 2.2 y 4.3; RF-06 | bpmn_reservas.drawio, casos_de_uso.drawio: un caso de entrada, confirmar al cubrir saldo |
| RF-09: fecha estrictamente posterior para todos | Secciones 1, 2.1, 4.1; matriz y casos de prueba | bpmn_reservas.drawio: condición de vigencia; UML: método Documento.vigente_para |
| RF-12 y RF-04: simplificar búsqueda en interfaz | Secciones 2.2 y 4.3; criterios de búsqueda y pruebas | casos_de_uso.drawio: consultas agrupadas por catálogo |
| RF-16: margen en detalle de reserva | Secciones 1 y 4.3; RF-16 y su criterio de aceptación | casos_de_uso.drawio: integrar consulta estimada al caso de detalle |
| RNF-01: bcrypt y Fernet con clave externa persistente | Secciones 5.1–5.2 y 6; análisis de seguridad | bpmn_autenticacion.drawio: validación bcrypt; diagrama de clases: Usuario y flujo de credenciales |
| RNF-03, RNF-05: Usuario intermedio y cuatro módulos en español | Secciones 2.3, 4.1, 4.2 y 5; matriz y guía de defensa | diagrama_clases.puml y diagrama_clases.drawio: Persona → Usuario → Administrador/AgenteVentas/Cliente, incluir validación y permiso |
| RNF-09: eliminar modo demo | Secciones 4.2 y 6; requisitos, README y pruebas | Eliminar el flujo de demostración si se representa. Las 20 tablas operativas permanecen; modelo_base_datos.drawio conserva sus relaciones |

RNF-01 del PDF (p. 4) menciona SHA-256 con salt. Se adopta bcrypt por indicación expresa del estudiante y por continuidad con la versión EVA4 documentada; por tanto debe justificarse la desviación ante el docente. RNF-03 menciona el método `calcular_precio_final()`; se conserva el contrato polimórfico `calcular_precio()` que ya utiliza el informe original. RNF-05 prescribe cuatro módulos por responsabilidad; los nombres fueron traducidos según la consigna.

## Evidencia técnica y criterios de evaluación

| Criterio | Evidencia de la implementación | Tarea personal pendiente |
|---|---|---|
| 4.1.1.G.1/G.2/G.3 y 4.1.1.I.4 | Guía, PDF, requerimientos previos y correspondencias de la sección anterior. | Acordar el alcance actualizado con el equipo y explicar la necesidad atendida. |
| 4.1.2.G.5/G.6/G.7 y 4.1.2.I.8 | Plan de ajustes a BPMN, casos de uso y UML, clases implementadas. | Actualizar copias del informe y modelos grupales, revisar trazabilidad. |
| 4.1.3.G.9/G.10/G.11 y 4.1.3.I.12 | Backlogs previos y cambios identificados. | Registrar roles, sprints y entregas reales del equipo. |
| 4.1.4.G.13/G.14/G.15 | Encapsulamiento en Persona/Usuario/Destino/Documento, herencia de roles, abstracción y polimorfismo en ServicioTuristico, composición en PaqueteTuristico. CRUD y SQLite probados. | Explicar código y correspondencia con UML. |
| **4.1.4.I.16** | Fragmentos comparados, propuestas y pruebas de Codex, retirada del modo demo y simplificación de menús. | Evaluar críticamente la propuesta, probarla y registrar un ajuste personal con justificación. |
| 4.1.5.G.17/G.18 | bcrypt, getpass, alias único, validación, tres intentos y autorización comprobados. | Demostrar acceso y rechazo en terminal. |
| **4.1.5.I.19** | bcrypt protege credenciales; Fernet protege folios; acceso limitado a agente asignado; clave separada. | Explicar diferencia entre hash y cifrado, custodia de clave y límites. |
| **4.1.5.I.20** | Pruebas de clave ausente/equivocada, token alterado, salt, SQL parametrizado, rollback y autorización. | Analizar riesgos, decidir mejora o descarte y acreditar su propia validación. |

Las pruebas son evidencia técnica. La calificación de los criterios y la demostración de aportes personales requieren valoración del docente.

## Registro pendiente para mi defensa individual

Completar con resultados y decisiones propias, después de realizar la actividad.

| Campo | Registro personal del estudiante |
|---|---|
| Fecha y versión revisada | Pendiente |
| Fragmento que comprendí y expliqué | Pendiente |
| Propuesta de Codex que acepté, modifiqué o descarté | Pendiente |
| Problema observado por mí | Pendiente |
| Archivo y líneas modificadas personalmente | Pendiente |
| Justificación técnica personal | Pendiente |
| Prueba que ejecuté y resultado real | Pendiente |
| Evidencia del video o captura | Pendiente |

Para preparar el video, se puede comparar el login de REF-01 con seguridad.py, mostrar el objeto Usuario de REF-05 y ejecutar un login correcto/incorrecto. A continuación, probar el bloqueo de cupos, el pago parcial y total y el rechazo de un documento vencido. La explicación y las decisiones deben corresponder al trabajo real del estudiante.

## Resultados de verificación

[Resultados reales y salida de pruebas](RESULTADOS_PRUEBAS.md). La ejecución automatizada terminó con 29 pruebas aprobadas y la prueba en una pseudoterminal completó el alta inicial, tres roles, CRUD, reserva, pago, documentación y reinicio. Las pruebas utilizaron bases temporales y valores ficticios.

## Prompt utilizado (texto proporcionado por el estudiante)

```text
Actúa como desarrollador de Python y profesor de Programación
Orientada a Objetos Seguro.

Necesito simplificar y mejorar mi proyecto académico Viajes
Aventura para la Evaluación Sumativa 4 de INACAP.

El objetivo principal es reutilizar código de mis evaluaciones
anteriores, mejorarlo mediante IA y documentar ese proceso
para demostrarlo en mi defensa individual mediante un video.

1. PROYECTOS DE REFERENCIA

Revisa los siguientes proyectos ubicados en mi Escritorio:

- EVA4ViajesAventura
- Eva3EcoTech
- pooecotech

Revisa también la guía oficial, la rúbrica grupal, la rúbrica
individual, el informe técnico y el PDF complementario de
requerimientos de Viajes Aventura.

No modifiques ni elimines los archivos originales.

2. REUTILIZACIÓN DE CÓDIGO

Utiliza como referencia los siguientes archivos reales:

Eva3EcoTech/programas_propios/login_con_bycript.py

Reutiliza:
- getpass.
- Conversión de contraseñas mediante encode().
- bcrypt.gensalt().
- bcrypt.hashpw().
- bcrypt.checkpw().
- Lógica de registro e inicio de sesión.

Eva3EcoTech/PROGRAMA_ENTREGADO_EVA3/programa_general.py

Reutiliza:
- Conexión con SQLite.
- Registro persistente de usuarios.
- Consultas SQL parametrizadas.
- Validación de credenciales.
- Manejo de menús y cierre de sesión.

pooecotech/clases/persona.py

Reutiliza el diseño de la clase Persona, adaptando sus
atributos al contexto de la agencia de viajes.

pooecotech/clases/empleado.py

Reutiliza la estructura de herencia, constructores y super().

pooecotech/clases/usuario.py

Reutiliza el diseño orientado a objetos para representar
usuarios y validar contraseñas.

pooecotech/clases/administrador.py

Reutiliza la estructura de permisos y menús administrativos.

pooecotech/base_de_datos/conexion.py

Reutiliza:
- pathlib.
- sqlite3.connect().
- Creación automática de tablas.
- PRAGMA foreign_keys = ON.
- Consultas parametrizadas.
- commit() y manejo de conexiones.

EVA4ViajesAventura/Viajes_Aventura/security.py

Reutiliza la implementación existente de Fernet para
proteger los folios y datos recuperables de los documentos
de pasajeros.

Antes de reutilizar cada fragmento, verifica su procedencia,
comprueba su funcionamiento y explica las modificaciones.

No copies funciones completas que no sean necesarias.
No atribuyas al estudiante código generado anteriormente
por IA como si fuera de autoría exclusivamente propia.

3. CREAR UNA NUEVA VERSIÓN

Crea una carpeta llamada Viajes_Aventura_Final dentro de
EVA4ViajesAventura.

Organiza el proyecto de la siguiente manera:

Viajes_Aventura_Final/
    clases.py
    base_datos.py
    seguridad.py
    programa_general.py
    requirements.txt
    README.md
    evidencias/

La aplicación debe tener un único punto de ejecución:

python programa_general.py

Mantén seguridad.py como módulo pequeño e independiente para
conservar la separación de responsabilidades indicada en
la documentación de evaluación.

La base de datos debe crearse automáticamente.

4. FUNCIONALIDADES OBLIGATORIAS

Conserva los tres perfiles:
- Administrador.
- Agente de ventas.
- Cliente.

Mantén las funcionalidades exigidas por la guía, la rúbrica
y los requerimientos complementarios:

- Registro e inicio de sesión.
- CRUD de destinos.
- Gestión de paquetes turísticos.
- Gestión de proveedores y servicios.
- Disponibilidad y control de cupos.
- Creación e historial de reservas.
- Pagos y comisiones.
- Validación de documentos.
- Liquidación de sueldos.
- Persistencia en SQLite.

5. SIMPLIFICACIÓN

Elimina o simplifica las funcionalidades adicionales que
no sean necesarias para cumplir la evaluación.

Revisa especialmente:
- Modos de demostración especiales.
- Código duplicado.
- Menús innecesariamente extensos.
- Filtros y búsquedas complejas.
- Asignación automática compleja de agentes.
- Creación innecesaria de múltiples administradores.
- Informes financieros adicionales.
- Funciones que realizan operaciones similares.

Unifica el registro de abonos y pagos completos.

No elimines controles de seguridad, integridad de datos
ni funcionalidades exigidas.

Si se modifica un requerimiento previamente documentado,
identifica qué partes del informe y diagramas deben actualizarse.

6. PROGRAMACIÓN ORIENTADA A OBJETOS

Aplica claramente:
- Encapsulamiento.
- Herencia.
- Polimorfismo.
- Abstracción.
- Composición.

Utiliza nombres en español para clases, métodos y variables.

Prioriza estructuras simples que pueda comprender y explicar
durante una evaluación oral.

7. SEGURIDAD

Utiliza bcrypt para las contraseñas, conservando el algoritmo
de mi programa de login anterior.

No reemplaces bcrypt por PBKDF2 o SHA-256.

Utiliza Fernet de la biblioteca cryptography para cifrar y
descifrar los datos sensibles que necesitan recuperarse,
como los folios de los documentos.

Implementa:
- Salt automático mediante bcrypt.
- Validación de contraseñas mediante checkpw().
- Ocultamiento de contraseñas mediante getpass.
- Validación de usuarios duplicados.
- Validación de entradas.
- Control de permisos según el rol.
- Tres intentos por procedimiento de inicio de sesión.
- Consultas SQL parametrizadas.

No almacenes contraseñas en texto plano.

No incluyas la clave Fernet directamente en el código ni
en el repositorio de GitHub.

Conserva una gestión segura y persistente de la clave
Fernet para que los datos puedan recuperarse después de
cerrar el programa.

Incluye bcrypt y cryptography en requirements.txt.

Verifica sus instrucciones y requisitos en la documentación
oficial de las bibliotecas.

8. COMENTARIOS PEDAGÓGICOS

Comenta el código en español, explicando:

- Qué responsabilidad tiene cada clase.
- Qué hace cada método importante.
- Cómo funciona __init__.
- Cómo funciona self.
- Cómo funciona super().
- Dónde se aplica cada pilar de la POO.
- Cómo funciona la conexión a SQLite.
- Cómo funcionan las consultas SQL y operaciones CRUD.
- Cómo funciona bcrypt.
- Qué es un salt.
- Cómo se verifica una contraseña.
- Cómo funciona Fernet.
- Cómo se controlan los permisos.
- Cómo se manejan las excepciones.

Identifica mediante comentarios los fragmentos reutilizados
de mis programas anteriores y las mejoras realizadas con IA.

Evita comentarios innecesarios o redundantes.

9. EVIDENCIAS DE REUTILIZACIÓN DE CÓDIGO

Dentro de la carpeta evidencias, crea:

REUTILIZACION_DE_CODIGO.md

Para cada fragmento reutilizado registra:

- Proyecto de origen.
- Archivo original.
- Clase o método original.
- Fragmento original.
- Fragmento adaptado.
- Ubicación en el programa nuevo.
- Justificación de la reutilización.
- Mejoras efectuadas mediante IA.
- Resultado real de las pruebas.

Conserva copias de los fragmentos originales para poder
compararlos con el código final.

Diferencia entre:
- Código original del estudiante.
- Código reutilizado de evaluaciones anteriores.
- Código previo desarrollado con apoyo de IA.
- Código nuevo generado o mejorado por Codex.

10. EVIDENCIAS DEL USO DE INTELIGENCIA ARTIFICIAL

Crea el archivo:

EVIDENCIAS_USO_IA.md

Incluye:
- El prompt utilizado.
- Problemas identificados.
- Propuestas realizadas por Codex.
- Comparaciones antes y después.
- Decisiones de diseño.
- Código simplificado o eliminado.
- Mejoras de seguridad.
- Resultados reales de las pruebas.
- Ventajas y limitaciones de las soluciones propuestas.

Relaciona las evidencias con los criterios:

4.1.4.I.16:
Utiliza, analiza y mejora críticamente el código generado
mediante herramientas de inteligencia artificial.

4.1.5.I.19:
Protege la información sensible mediante mecanismos seguros.

4.1.5.I.20:
Evalúa y optimiza la seguridad del sistema utilizando
criterios técnicos y apoyo de IA.

Deja una sección pendiente para que yo registre mi análisis,
validación y modificaciones personales.

No inventes evidencias ni atribuyas decisiones al estudiante
que no haya realizado.

11. PRUEBAS

Realiza pruebas utilizando información ficticia:

- Registro de usuarios.
- Inicio de sesión válido e inválido.
- Protección de contraseñas mediante bcrypt.
- Comprobación del salt.
- Cifrado y descifrado mediante Fernet.
- Rechazo de accesos no autorizados.
- Operaciones CRUD.
- Creación de paquetes y reservas.
- Disponibilidad de cupos.
- Persistencia al cerrar y volver a ejecutar el programa.

Registra los resultados en RESULTADOS_PRUEBAS.md.

No utilices ni modifiques las bases de datos originales.

12. RESUMEN FINAL

Al terminar, proporciona una tabla comparativa indicando:

- Cantidad de líneas antes y después.
- Código reutilizado.
- Código simplificado.
- Código eliminado.
- Código mejorado por IA.
- Cambios de seguridad.
- Cumplimiento de los criterios de evaluación.

El resultado debe ser un programa sencillo, funcional,
seguro, comentado y fácil de defender académicamente.
```
