# Guion de defensa individual — Viajes Aventura ES4

**Estudiante:** Gustavo Morales Díaz
**Asignatura:** TI3021, Programación Orientada a Objeto Seguro
**Duración sugerida:** 12–14 minutos (adaptar al tiempo que indique el docente).

El texto entre comillas es una guía de exposición. Las afirmaciones sobre tu aporte, tus decisiones personales y las pruebas que tú realizaste deben corresponder a lo que efectivamente hiciste. Completa los espacios indicados antes de grabar.

## 1. Preparación antes de grabar

### Archivos que debes abrir

Abre estos archivos en el editor y deja una terminal preparada en `Viajes_Aventura_Final`.

| Orden | Archivo o recurso | Fragmento principal |
|---:|---|---|
| 1 | [REUTILIZACION_DE_CODIGO.md](REUTILIZACION_DE_CODIGO.md) | REF-01, REF-02, REF-03 a REF-07 y REF-08 |
| 2 | [clases.py](../clases.py) | Desde las líneas 39, 138, 189, 206 y 270 |
| 3 | [seguridad.py](../seguridad.py) | Desde las líneas 20, 46, 63 y 80 |
| 4 | [base_datos.py](../base_datos.py) | Desde las líneas 214, 243, 282, 298, 345, 377, 656, 786 y 896 |
| 5 | [programa_general.py](../programa_general.py) | Desde las líneas 116, 425, 462 y 526 |
| 6 | [EVIDENCIAS_USO_IA.md](EVIDENCIAS_USO_IA.md) | Comparación de versiones, decisiones, trazabilidad y registro personal |
| 7 | [pruebas_final.py](pruebas_final.py) | Casos 05, 06, 11, 13, 16, 20, 23–25, 28–29 |
| 8 | [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md) | Tabla de casos y salidas del ensayo anterior |

Ten a mano la guía oficial, la rúbrica individual y tu informe técnico grupal. Para explicar modelado usa los diagramas UML y BPMN del proyecto y la tabla de cambios pendientes de actualizar. Si ya corregiste tus copias de los diagramas, utiliza esas copias.

### Preparar una demostración aislada en macOS

Para que puedas practicar sin alterar los datos que ya tengas, crea una copia temporal de los cuatro módulos en una terminal. La propia copia generará una base SQLite nueva y una clave Fernet separada.

Ejecuta desde `Viajes_Aventura_Final`, donde está tu entorno virtual actual:

```bash
PYTHON_VIDEO="$PWD/.venv/bin/python"
RAIZ_VIDEO="$(mktemp -d)"
mkdir "$RAIZ_VIDEO/programa"
cp clases.py base_datos.py seguridad.py programa_general.py "$RAIZ_VIDEO/programa/"
export VIAJES_ARCHIVO_CLAVE="$RAIZ_VIDEO/clave_fernet.key"
"$PYTHON_VIDEO" "$RAIZ_VIDEO/programa/programa_general.py"
```

Mantén esa misma terminal abierta. Para reabrir la demostración, repite únicamente la última línea. No muestres el contenido del archivo de clave ni contraseñas. Usa exclusivamente datos ficticios, incluidos los folios.

También puedes utilizar tu base existente para ensayar si contiene solo datos ficticios. Registra los ID que devuelve el sistema, porque pueden variar.

### Datos que conviene dejar cargados antes del video

Si tu duración es corta, prepara las cuentas y el catálogo antes de iniciar la grabación. En el video explica que se trata de un escenario ficticio preparado previamente; después demuestra en vivo las validaciones, el CRUD, la reserva, los pagos y los documentos.

| Elemento | Datos propuestos |
|---|---|
| Administrador | Nombre: Administración Demo; alias: admin_video; correo: admin@example.test |
| Agente | Nombre: Agente Demo; alias: agente_video; correo: agente@example.test; sueldo: 500000; comisión: 5 |
| Cliente | Nombre: Cliente Demo; alias: cliente_video; correo: cliente@example.test |
| Destinos | Temuco y Pucón, país Chile, costo base 5000 cada uno, disponibles |
| Proveedor | Aerolínea Demo, tipo Aerolínea, vuelo@example.test, teléfono 000000000 |
| Servicio | Vuelo Demo, asociado a Temuco, tarifa 30000, tasas 10000, activo |
| Paquete | Araucanía Demo, los dos destinos y el vuelo, dos cupos, recargo 20%, exige Pasaporte, activo |
| Fechas | Salida futura; regreso tres días después; vencimiento válido un día después del regreso |

Elige tú una contraseña ficticia que cumpla las condiciones del programa, de al menos 10 caracteres y hasta 72 bytes UTF-8. Utiliza una descripción breve no vacía para cada destino y paquete. No grabes el texto de las contraseñas.

Para obtener fechas válidas a partir del día de tu grabación:

```bash
"$PYTHON_VIDEO" -c 'from datetime import date,timedelta; d=date.today(); print("Salida:", d+timedelta(days=20)); print("Regreso:", d+timedelta(days=23)); print("Vencimiento:", d+timedelta(days=24))'
```

Puedes cargar las cuentas y catálogo siguiendo la receta del anexo A. Deja el paquete con dos cupos libres y sin reservas al comenzar la parte grabada.

## 2. Guion de grabación

### Escena 1 · Presentación y problema (00:00–00:45)

**Pantalla:** portada del informe, luego carpeta `Viajes_Aventura_Final`.

**Qué decir:**

> Hola, soy Gustavo Morales Díaz. Voy a presentar mi defensa individual sobre Viajes Aventura, un sistema desarrollado en Python para una agencia de viajes. El problema identificado fue la administración manual de destinos, paquetes, reservas y documentación de los pasajeros. La solución incorpora tres roles, control de cupos, pagos, comisiones y persistencia en SQLite. Durante el desarrollo se reutilizaron elementos de evaluaciones anteriores y se aplicaron mejoras con apoyo de inteligencia artificial.

**Criterio:** 4.1.1.I.4. Relación entre el problema del cliente y los requerimientos.

### Escena 2 · Reutilización real de código (00:45–02:30)

**Pantalla:** abre REF-01 y REF-02 en [REUTILIZACION_DE_CODIGO.md](REUTILIZACION_DE_CODIGO.md). Alterna los siguientes fragmentos del código anterior y del final.

| Referencia original | Fragmento adaptado | Explicación |
|---|---|---|
| EVA3, `programas_propios/login_con_bycript.py`, `registrar()` en línea 8 y `login()` en 28 | `seguridad.py`, líneas 20, 46 y 63 | Se mantiene getpass, encode, gensalt, hashpw y checkpw. Se añade confirmación y longitud; la huella se conserva en SQLite. |
| EVA3, `PROGRAMA_ENTREGADO_EVA3/programa_general.py`, `registrar()` en 66 y `login()` en 82 | `base_datos.py`, `_crear_usuario()` y `autenticar()`, desde 298 y 345 | Se mantienen las consultas con marcadores y el registro persistente; se añade sesión revocable y rol validado. |
| pooecotech, `clases/persona.py` y `clases/empleado.py`, constructores en 3 y 5 | `clases.py`, líneas 39 a 94 | Se adapta la identidad y la herencia al negocio de viajes. El agente conserva sueldo y ahora calcula comisión. |
| pooecotech, `clases/usuario.py` y `clases/administrador.py` | `clases.py`, líneas 53 a 94; `base_datos.py`, línea 282 | La huella queda en un atributo privado y el permiso se verifica según el rol de SQLite. |
| pooecotech, `base_de_datos/conexion.py`, `conectar()` y `crear_tablas()` en 10 y 17 | `base_datos.py`, línea 214 | Se reutilizan pathlib, sqlite3, claves foráneas y creación automática de tablas. |
| EVA4 original, `security.py`, funciones de folio (REF-08) | `seguridad.py`, líneas 80, 105 y 113 | Se conserva Fernet; Codex automatiza la gestión de una clave persistente fuera del proyecto. |

**Qué decir:**

> En mi login anterior se capturaba la contraseña con getpass, se convertía a bytes y se almacenaba una huella bcrypt. El nuevo sistema conserva esa lógica, pero registra las cuentas en SQLite. Así evita que desaparezcan al cerrar el programa y que se sobrescriban los alias. También recupera la estructura de clases de pooecotech y la adapta a Persona, Usuario y los tres perfiles de la agencia. La implementación anterior de Fernet proviene de EVA4 con apoyo de IA. En las evidencias distingo los fragmentos que reutilicé del código que Codex adaptó.

Muestra dos o tres ejemplos completos. Los demás pueden mencionarse usando la tabla, para evitar leer todos los archivos.

**Criterio:** 4.1.4.I.16. Reutilización y análisis de las mejoras realizadas con IA.

### Escena 3 · Los cinco conceptos de POO (02:30–04:10)

**Pantalla:** [clases.py](../clases.py) y UML. Ubica primero `Persona` y `Usuario`.

| Concepto | Mostrar | Explicación sugerida |
|---|---|---|
| Encapsulamiento | `Persona.__nombre` y @property, línea 39; `Usuario.__huella`, línea 53; `Reserva.__precio_total`, línea 270 | Los datos están protegidos por la interfaz del objeto. La contraseña se valida con un método y el precio total se obtiene por una propiedad. El acceso privado de Python organiza la clase; la seguridad de la huella depende de bcrypt. |
| Herencia | `Usuario(Persona)`, `Administrador(Usuario)`, `AgenteVentas(Usuario)`, `Cliente(Usuario)`, desde línea 53 | El constructor inicializa una instancia; self se refiere a ella y super reutiliza el constructor de la clase padre. Así los tres perfiles comparten identidad. |
| Abstracción | `ServicioTuristico(ABC)`, línea 138, y @abstractmethod en 158 | La clase abstracta exige un método común de cálculo; las subclases concretas implementan esa operación. |
| Polimorfismo | `calcular_precio()` en Vuelo, Alojamiento y TourAventura, líneas 164, 172 y 181 | Mismo método, distintas fórmulas: vuelo suma tasas, alojamiento multiplica noches y tour suma equipamiento. |
| Composición | `ComponentePaquete` y `PaqueteTuristico.__componentes`, líneas 189 y 206 | El paquete crea y posee copias contractuales de sus servicios y reúne los destinos. Al calcular el costo utiliza los componentes que contiene. |

**Qué decir:**

> Separé las responsabilidades del negocio en clases. Por ejemplo, Persona concentra los datos comunes y Usuario incorpora la credencial y la verificación del rol. ServicioTuristico define un método abstracto que las tres clases concretas implementan de manera distinta. El paquete compone sus componentes y conserva un costo contractual, lo que evita alterar el historial de una reserva cuando cambia el catálogo.

**Trazabilidad:** el UML anterior debe reflejar el Usuario intermedio y la jerarquía Persona → Usuario → los tres perfiles. Si aún no corregiste el UML, identifica esa diferencia en pantalla y explica el ajuste pendiente. No lo presentes como actualizado si todavía no lo está.

**Criterios:** 4.1.2.I.8 y 4.1.4.I.16. Coherencia del modelo y aplicación comprendida de POO.

### Escena 4 · Seguridad y persistencia (04:10–06:20)

**Pantalla 1:** [seguridad.py](../seguridad.py), líneas 20, 46 y 63.

> Cuando se registra una cuenta, getpass oculta lo que se escribe. La contraseña se convierte a UTF-8, bcrypt genera un salt aleatorio individual y hashpw genera una huella con costo 12. La huella se guarda en la base. Para iniciar sesión se utiliza checkpw, que devuelve si la contraseña coincide. Dos cuentas con igual contraseña pueden tener huellas distintas por el salt.

**Pantalla 2:** [seguridad.py](../seguridad.py), desde la línea 80, y [base_datos.py](../base_datos.py), desde la línea 214.

> Los folios de documentos necesitan recuperarse posteriormente. Para eso se usa Fernet: encrypt genera un token cifrado y decrypt verifica su integridad antes de recuperar el folio. La clave se conserva en un archivo privado externo al repositorio. Si falta una clave con folios existentes o la clave no abre un folio, el programa detiene la apertura para evitar continuar con datos incompatibles.

En pantalla señala `Fernet.generate_key()`, `encrypt()`, `decrypt()` y el manejo de `InvalidToken`. Explica qué ocurriría si se pierde la clave. No abras el archivo de clave.

**Pantalla 3:** [base_datos.py](../base_datos.py), líneas 243, 282, 298 y 345; [programa_general.py](../programa_general.py), línea 116.

> La autenticación verifica quién es la persona. La autorización comprueba qué operación tiene permitido realizar. El programa consulta el rol persistido y limita el acceso a los registros correspondientes. Las consultas usan parámetros ?, evitando interpretar los valores ingresados como SQL. PRAGMA foreign_keys protege relaciones y las transacciones agrupan operaciones que deben confirmarse juntas; si ocurre un error se hace rollback. El login permite tres intentos por procedimiento.

Explica que el sistema local depende también de los permisos del sistema operativo, y que una persona que obtenga la base y la clave podría acceder directamente a información sensible. La protección específica del folio es distinta de la confidencialidad de toda la base.

**Criterios:** 4.1.5.I.19 y 4.1.5.I.20.

### Escena 5 · Demostración en vivo (06:20–10:00)

**Pantalla:** terminal con la copia temporal preparada.

#### A. Autenticación y roles (40–60 s)

1. Menú principal: opción 1 para iniciar sesión.
2. Introduce `cliente_video` con una clave incorrecta tres veces. Muestra los rechazos y el retorno al menú principal.
3. Ingresa correctamente como administrador. Muestra las opciones administrativas. Más adelante, muestra las del cliente y del agente al cambiar de sesión.
4. Para comprobar rechazo de duplicados, desde el menú principal intenta registrar nuevamente el alias ficticio ya existente. El resultado esperado es el rechazo de usuario registrado. Puedes sustituir esta demostración por el caso 02 de la suite si necesitas ahorrar tiempo.

Dilo así:

> Aquí se comprueba la validación de credenciales, el retorno después de tres intentos y la diferencia entre las acciones disponibles según los roles.

#### B. CRUD y paquete (45–60 s)

1. Menú de administrador 3, Destinos. Opción 2, crear un destino desechable, por ejemplo `Valdivia Demo`, costo base 3000.
2. Opción 1, busca Valdivia Demo. Muestra su registro e ID.
3. Opción 3, modifica ese ID y cambia el costo a 4000. Vuelve a buscar para verificar.
4. Opción 4, elimina únicamente ese destino desechable; opción 1 para verificar que ya no aparece. Vuelve con 5.
5. Menú de administrador 6, Paquetes; opción 1 muestra Araucanía Demo y sus dos destinos, costo 50000, precio 60000 y dos cupos. Vuelve con 5.

> El CRUD quedó operativo: crear, consultar, actualizar y eliminar. El paquete incorpora costos de destinos y servicios. Con los datos ficticios se obtiene 50000 de costo y, al aplicar un recargo del 20%, 60000 como precio final de cada pasajero.

#### C. Reservar, cobrar y calcular comisión (60–80 s)

1. Cierra sesión de administrador con 12. En el menú principal elige 1 e inicia sesión como `cliente_video`.
2. Opción 3, Solicitar reserva. Elige el ID del paquete y un pasajero ficticio, confirma con s. Anota ID de reserva.
3. Opción 2, consulta disponibilidad: de dos cupos debe quedar uno disponible. Prueba solicitar dos pasajeros y observa el rechazo del máximo disponible.
4. Cierra sesión del cliente con 6. Inicia sesión como `agente_video`.
5. Opción 6, Registrar pago. Introduce ID de reserva y primero un monto mayor al saldo (por ejemplo 60001). Se debe rechazar.
6. En la misma opción 6, registra un abono de 20000. La reserva queda Pendiente con saldo 40000.
7. Usa nuevamente opción 6 y pulsa Enter en monto. La reserva queda Confirmada.
8. Opción 8, Mis comisiones. Con un pasajero y tasa 5%, corresponde una comisión de 3000.

> La plaza se bloquea antes del cobro para prevenir sobreventa. El mismo método recibe abonos y pagos completos; al cubrir el saldo confirma la reserva, convierte el cupo bloqueado en vendido y genera la deuda correspondiente al proveedor más la comisión del agente.

Con el catálogo propuesto la deuda de servicios al proveedor es 40000 y el margen estimado de la reserva es 7000. Puedes mostrar ambos desde el administrador, en Proveedores y el detalle de Reservas, si dispones de tiempo.

#### D. Validación de documentos y reinicio (60–80 s)

1. Como agente, opción 5, Reservas asignadas e historial. Abre el detalle de la reserva y anota el ID de pasajero.
2. Opción 7, Documentos. Opción 5, intenta marcar la reserva lista sin documentos. Debe rechazarla.
3. Opción 2, registra un Pasaporte (tipo 2) usando el ID de pasajero y un folio ficticio como `FOLIO-DEMO-01`. Coloca el vencimiento igual a la fecha de regreso para mostrar el límite.
4. Opción 4, intenta validar ese documento y responde s al confirmar revisión. Debe rechazarlo por vigencia.
5. Opción 2, reemplaza el documento por uno con vencimiento un día posterior al regreso. Usa opción 4 para validarlo, y opción 5 para marcar la reserva Lista para viajar.
6. Opción 3, consulta el folio ficticio con autorización; muestra que se recupera.
7. Vuelve con 6, cierra sesión de agente con 10 y sal del programa con 3. Reabre usando la misma orden y la misma clave persistente.
8. Inicia sesión como agente, consulta el estado de la reserva y el folio. El resultado esperado es Lista para viajar y el mismo folio recuperable.

> Esta prueba acredita la validación de la vigencia, el cifrado recuperable con Fernet y la persistencia. Al cerrar y abrir, las transacciones almacenadas y los documentos siguen disponibles.

Si tienes un límite estricto de tiempo, registra datos de catálogo durante la preparación y ejecuta las pruebas automatizadas de la escena siguiente para cubrir casos negativos que no alcanzaste a demostrar.

**Criterios:** 4.1.1.I.4, 4.1.2.I.8, 4.1.5.I.19 y 4.1.5.I.20.

### Escena 6 · Pruebas y resultados de seguridad (10:00–12:20)

**Pantalla:** [pruebas_final.py](pruebas_final.py) y terminal. Desde la carpeta original `Viajes_Aventura_Final`, ejecuta las pruebas aisladas con el intérprete del entorno virtual.

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v
```

Esta suite crea SQLite y claves temporales. Las pruebas 05 y la aplicación normal usan costo bcrypt 12; los casos de reglas de negocio reducen el costo en sus fixtures para acelerar la ejecución.

Durante la preparación de este guion, se verificó el entorno actual con Python 3.13.3, bcrypt 4.3.0 y cryptography 51.0.1. Se ejecutaron las 29 pruebas y todas pasaron (2,675 s). El documento de resultados anterior describe la versión entonces probada con bcrypt 5.0.0; la instalación actual tiene fijada 4.3.0 en requirements.txt. Expón la versión que estés usando ahora.

**Qué casos señalar en pantalla y explicar**

| Caso de prueba | Qué demuestra | Resultado esperado |
|---|---|---|
| 05, desde línea 114 | Dos cuentas con igual contraseña, huellas bcrypt diferentes, BLOB y costo 12 | ok |
| 06–08, desde línea 128 | Cliente/agente sin permisos administrativos, titularidad de reserva, parámetros SQL | ok |
| 11–12, desde línea 183 | Servicio abstracto, precios polimórficos y paquete con dos destinos | ok |
| 13, desde línea 210 | Reserva pendiente con una plaza bloqueada; rechaza sobreventa | ok |
| 15–16, desde línea 230 | Pago inválido, abono, confirmación, deuda y comisión generadas una vez | ok |
| 19, desde línea 288 | Sueldo base más comisión del mes cerrado; impide duplicar liquidación | ok |
| 20–22, desde línea 304 | Documentación inválida o ausente bloquea la salida, folio cifrado recuperable | ok |
| 23–25, desde línea 363 | Persistencia, relaciones SQLite, rollback y dos intentos simultáneos por la última plaza | ok |
| 28–29, desde línea 449 | Clave persistente, clave ausente/incorrecta y token alterado rechazado | ok |

Si el docente solicita una prueba puntual, puedes ejecutar, por ejemplo:

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_05_bcrypt_blob_y_sales_distintas
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_06_permisos_en_operaciones
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_24_rollback_si_falla_la_comision
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_28_clave_folio_persistente_y_auditoria_sin_secretos PruebasSistema.test_29_credencial_objeto_y_token_alterado
```

**Qué decir después de ejecutarlas tú:**

> Las pruebas automatizadas crean bases ficticias separadas. El caso 05 compara el tipo de almacenamiento y las huellas de dos cuentas con la misma contraseña. El caso 06 intenta una acción restringida directamente en la capa de datos. El caso 24 provoca un fallo al confirmar y verifica que el abono anterior sobreviva, mientras la última operación se revierte. Los casos 28 y 29 comprueban la persistencia de la clave, el rechazo de una clave equivocada y la detección de un token alterado. El resultado que acabo de obtener fue [completar con la salida real].

**Criterios:** 4.1.4.I.16, 4.1.5.I.19 y 4.1.5.I.20.

### Escena 7 · Uso crítico de IA y conclusión (12:20–14:00)

**Pantalla:** [EVIDENCIAS_USO_IA.md](EVIDENCIAS_USO_IA.md), secciones «Comparación de líneas», «Problemas, propuestas y decisiones comprobables» y «Registro pendiente para mi defensa individual».

**Qué decir:**

> Codex propuso conservar las reglas del negocio y simplificar la forma de operar. En el código final se eliminaron los modos de demostración especiales, se unificaron las opciones de abono y pago completo y se mantuvo un único administrador inicial. El sistema vuelve a utilizar bcrypt para las contraseñas y Fernet para folios, con una clave persistente fuera del repositorio. La asignación de reservas al agente de menor ID simplifica el modelo, aunque centraliza la carga en el primer agente.

Muestra una comparación concreta antes/después del menor ID (línea 667 de base_datos.py) o del menú unificado de pagos (línea 481 de programa_general.py). Escoge una mejora que puedas explicar sin leer.

Continúa solo después de completar tu propio análisis:

> La propuesta que revisé personalmente fue [indicar propuesta]. La comprobé ejecutando [prueba real]. Mi decisión fue [aceptar, ajustar o descartar, con motivo técnico]. Mi aporte personal consistió en [cambio que efectivamente realizaste]; la evidencia está en [archivo y línea, resultado o captura].

Si realizaste una modificación, muestra primero el fragmento previo y después tu versión, junto con una prueba que confirme su comportamiento. Si aceptaste una propuesta sin cambiarla, explica el criterio técnico de esa decisión y la prueba que ejecutaste. Evita declarar un aporte que no hiciste.

**Cierre sugerido:**

> El sistema permite gestionar reservas de manera persistente, con los cálculos y relaciones del negocio y con mecanismos de autenticación y protección de la información. Las pruebas permiten verificar tanto la funcionalidad como los casos de error. Personalmente considero que la IA fue un apoyo para la adaptación y revisión del programa, y mi responsabilidad es comprender las sugerencias y validar su funcionamiento.

**Criterios:** 4.1.4.I.16 y 4.1.5.I.20.

## 3. Correspondencia con la rúbrica individual

| Criterio oficial | Evidencia que debes mostrar |
|---|---|
| 4.1.1.I.4 — 10 puntos | Problema de la agencia relacionado con destino, paquete, reserva, cupos y seguridad. Demostración real de esos procesos. |
| 4.1.2.I.8 — 10 puntos | UML, BPMN de reservas, flujo del programa y correspondencia con métodos. Explicar cualquier diferencia pendiente de actualización. |
| 4.1.3.I.12 — 3 puntos | Mostrar tu Sprint Backlog y señalar fechas, entregables y responsables reales. Completar esta evidencia con la planificación que efectivamente realizaron. Puedes dedicarle 20–30 segundos tras la presentación. |
| 4.1.4.I.16 — 10 puntos | Comparación de código reutilizado, propuesta de Codex, justificación técnica propia, prueba, resultado y, si corresponde, modificación personal. |
| 4.1.5.I.19 — 8 puntos | Hash bcrypt, sal, getpass, Fernet, protección de clave y control de acceso. |
| 4.1.5.I.20 — 10 puntos | Evaluación de riesgos, pruebas de permisos, clave incorrecta, token alterado, inyección y transacciones, y justificación de mejoras. |

Los puntajes corresponden al nivel máximo de cada criterio de la rúbrica individual. El docente determina el nivel alcanzado.

## Anexo A. Receta de carga del catálogo antes de grabar

En la copia temporal nueva:

1. El programa pide la creación inicial del administrador. Introduce los datos ficticios propuestos y confirma su contraseña.
2. Menú principal 1, login de administrador; opción 1, Registrar agente. Registra al agente con sueldo 500000 y tasa 5.
3. Administrador 3, Destinos; opción 2 dos veces. Crea Temuco y Pucón (Chile, ciudad correspondiente, descripción, costo 5000 y disponible s). Sal con 5.
4. Administrador 4, Proveedores; opción 2. Registra Aerolínea Demo (tipo 1), correo y teléfono ficticios. Regresa con 7.
5. Administrador 5, Servicios; opción 2. Tipo 1 Vuelo, nombre Vuelo Demo, ID de proveedor anterior, ID de Temuco, tarifa 30000, tasas 10000, activo s. Regresa con 4.
6. Administrador 6, Paquetes; opción 2. Nombre Araucanía Demo, descripción, IDs de ambos destinos separados por coma, ID del vuelo, fechas previamente calculadas, 2 cupos, recargo 20, documento 2 (Pasaporte), activo s. Regresa con 5.
7. Administrador 12, Cerrar sesión. Menú principal 2, registra el cliente con alias cliente_video.
8. Sal con 3 y vuelve a abrir la copia cuando vayas a grabar. Al comenzar, el catálogo debe tener un paquete de dos cupos libres.

## Anexo B. Preguntas posibles del docente

**¿Por qué utilizas bcrypt y Fernet?**
bcrypt permite verificar contraseñas a partir de una huella; el folio necesita ser recuperable, por lo que Fernet cifra y autentica los datos.

**¿Qué es un salt?**
Es un valor aleatorio que bcrypt incorpora al cálculo de cada huella. Permite obtener huellas diferentes aunque las contraseñas coincidan.

**¿Qué es self y super()?**
self referencia la instancia actual, y super permite llamar a un método de la clase padre, por ejemplo su constructor.

**¿Qué ocurre si dos personas intentan reservar el último cupo?**
BEGIN IMMEDIATE serializa las escrituras. Cada reserva vuelve a verificar disponibilidad antes de insertar. El caso 25 comprueba que solo una solicitud obtiene la plaza.

**¿Cuál fue una limitación detectada?**
La asignación al primer agente registrado es simple, pero puede concentrar reservas. Además, la confidencialidad de los folios depende de la custodia de la clave y los permisos locales.

**¿Las pruebas garantizan tu calificación?**
Las pruebas comprueban comportamientos concretos. La defensa debe demostrar comprensión, trazabilidad, contribuciones personales y una revisión crítica de las propuestas de IA.

**¿Por qué el PDF menciona SHA-256 y tu programa usa bcrypt?**
El requisito complementario RNF-01 utiliza Hash más salt como referencia y menciona SHA-256. En esta versión se adoptó bcrypt según la consigna de reutilizar el login de EVA3, usando una biblioteca especializada y un factor de trabajo configurable. Esta decisión se identificó explícitamente en las evidencias para discutirla con el docente.

**¿Cuál es tu aporte personal?**
[Completa con una decisión, revisión o modificación verdadera. Usa tu registro personal en EVIDENCIAS_USO_IA.md y muestra la prueba que tú ejecutaste.]
