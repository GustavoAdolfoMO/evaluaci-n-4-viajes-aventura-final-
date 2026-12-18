# Guion de grabación de la defensa individual ES4

**Estudiante:** Gustavo Morales Díaz  
**Asignatura:** TI3021, Programación Orientada a Objeto Seguro (INACAP)  
**Proyecto:** Viajes Aventura, versión final  
**Presentación:** [Viajes Aventura, Defensa individual ES4 – versión final](https://chatgpt.com/space/page_2d59104f14048191a02fe51500b03fff)  
**Informe:** [Informe técnico grupal final](../../Entrega_ES4/Informe_ES4_Viajes_Aventura_Final.docx)

Guion sincronizado con las 18 diapositivas. La duración sugerida es de 15–16 minutos con datos de demostración preparados; puede llegar a 17–18 minutos si se realizan todos los casos manuales. Adapta el ritmo al tiempo que indique el docente. Las frases entre comillas son sugerencias de exposición. Personaliza tu aporte y tus resultados de pruebas antes de grabar.

## 1. Preparación de la grabación

### Pantallas y archivos que debes tener preparados

Abre la presentación final y el informe Word. En el editor de Python, deja abiertos los archivos indicados. En la terminal original del proyecto podrás ejecutar las pruebas; en una segunda terminal tendrás la demostración aislada. Deja a mano los identificadores (ID) de cada dato ficticio.

| Recurso | Fragmentos importantes |
|---|---|
| [clases.py](../clases.py) | 39–94 (Persona, Usuario y roles), 138–254 (servicios y paquetes), 255–342 (reserva, pasajero, pago, documento y liquidación) |
| [seguridad.py](../seguridad.py) | 20–27 (getpass), 30–56 (validación y hash), 63–78 (verificación y rol), 80–118 (Fernet) |
| [base_datos.py](../base_datos.py) | 214–256 (SQLite y transacciones), 282–366 (identidad, registro y autenticación), 377–420 (CRUD), 656–728 (reservas y titularidad), 786–831 (pagos), 844–935 (documentos) |
| [programa_general.py](../programa_general.py) | 99–140 (registro/login), 177–199 (destinos), 319–333 (solicitud), 425–524 (menús), 526–551 (ejecución) |
| [REUTILIZACION_DE_CODIGO.md](REUTILIZACION_DE_CODIGO.md) | REF-01, REF-02, REF-03 a REF-07 y REF-08, código de origen y adaptaciones |
| [EVIDENCIAS_USO_IA.md](EVIDENCIAS_USO_IA.md) | Comparación de versiones, problemas y decisiones, registro de aporte personal |
| [pruebas_final.py](pruebas_final.py) | Los 29 métodos test_01 a test_29, particularmente T05, T06–T08, T11, T13–T16, T20–T25 y T28–T29 |
| [Diagramas nuevos de casos de uso](../diagramas/diagrama_casos_uso.png) y [clases](../diagramas/diagrama_clases.png) | Colores por rol y grupo de clases, relaciones e indicadores de multiplicidad. El BPMN actualizado está en el informe y la diapositiva 14. |
| [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md) | Ejecuciones históricas; compara tu nueva salida con el anexo A del informe final. |

### Demostración aislada en macOS

Desde la carpeta `Viajes_Aventura_Final`, donde se verificó el entorno virtual:

```bash
PYTHON_VIDEO="$PWD/.venv/bin/python"
RAIZ_VIDEO="$(mktemp -d)"
mkdir "$RAIZ_VIDEO/programa"
cp clases.py base_datos.py seguridad.py programa_general.py "$RAIZ_VIDEO/programa/"
export VIAJES_ARCHIVO_CLAVE="$RAIZ_VIDEO/clave_fernet.key"
"$PYTHON_VIDEO" "$RAIZ_VIDEO/programa/programa_general.py"
```

La copia crea su propia base de datos en `datos/viajes_aventura.db` en el directorio temporal y una clave Fernet independiente. Mantén esta terminal abierta. Para reabrir la demostración, repite solamente:

```bash
"$PYTHON_VIDEO" "$RAIZ_VIDEO/programa/programa_general.py"
```

En otro PC con Windows puedes instalar las dependencias con `python -m pip install -r requirements.txt` y crear el escenario independiente en PowerShell desde la carpeta final:

```powershell
$raizVideo = Join-Path ([System.IO.Path]::GetTempPath()) ("viajes-video-" + [guid]::NewGuid())
$carpetaVideo = Join-Path $raizVideo "programa"
New-Item -ItemType Directory -Path $carpetaVideo | Out-Null
Copy-Item clases.py,base_datos.py,seguridad.py,programa_general.py -Destination $carpetaVideo
$env:VIAJES_ARCHIVO_CLAVE = Join-Path $raizVideo "clave_fernet.key"
python (Join-Path $carpetaVideo "programa_general.py")
```

Mantén la misma ventana de PowerShell si necesitas reabrir. Usa exclusivamente datos ficticios y una contraseña creada por ti que cumpla al menos 10 caracteres y hasta 72 bytes UTF-8. La terminal oculta la entrada. Durante la grabación evita mostrar el contenido del archivo de clave o contraseñas.

### Catálogo de prueba (prepara antes de grabar)

| Dato | Valor de demostración |
|---|---|
| Administrador inicial | Administración Demo, alias `admin_video`, correo admin@example.test |
| Agente | Agente Demo, alias `agente_video`, correo agente@example.test, sueldo base 500000, tasa 5% |
| Cliente | Cliente Demo, alias `cliente_video`, correo cliente@example.test |
| Destinos | Temuco y Pucón (Chile), costo base $5.000 cada uno, disponibles |
| Proveedor | Aerolínea Demo, tipo Aerolínea, correo vuelo@example.test, teléfono 000000000 |
| Servicio | Vuelo Demo, asociado a Temuco y al proveedor, tarifa $30.000, tasas $10.000, activo |
| Paquete | Araucanía Demo, dos destinos y un vuelo, recargo 20%, dos cupos, exige Pasaporte, activo |
| Fechas | Salida futura, regreso tres días después, pasaporte válido un día después del regreso |

El costo unitario será $50.000 y el precio de venta $60.000. Obtén fechas válidas para el día de grabación:

```bash
"$PYTHON_VIDEO" -c 'from datetime import date,timedelta; d=date.today(); print("Salida:", d+timedelta(days=20)); print("Regreso:", d+timedelta(days=23)); print("Vencimiento:", d+timedelta(days=24))'
```

En Windows sustituye `"$PYTHON_VIDEO"` por `python`. Sigue la receta de carga del anexo A y deja dos cupos libres, sin reservas previas. Ten lista una segunda terminal en la carpeta original para las pruebas automatizadas del apartado 3.

## 2. Guion por diapositiva

Los tiempos son orientativos, incluyendo la transición a código o terminal. En las diapositivas de conceptos muestra solo el fragmento señalado. Reserva la ejecución completa de pruebas para la diapositiva 16.

| Diapositiva | Tiempo orientativo | Criterio principal |
|---|---|---|
| 1. Viajes Aventura | 00:00–00:25 | Introducción |
| 2. Problema y alcance de la solución | 00:25–01:00 | I.4 |
| 3. Planificación del proyecto | 01:00–01:25 | I.12 |
| 4. Cuatro módulos con responsabilidades definidas | 01:25–01:55 | I.8 |
| 5. Casos de uso por rol | 01:55–02:25 | I.8 |
| 6. Relaciones include y extend | 02:25–02:55 | I.8 |
| 7. Reutilización de evaluaciones anteriores | 02:55–03:30 | I.16 |
| 8. Ejemplo de reutilización: login con bcrypt | 03:30–04:30 | I.16 e I.20 |
| 9. Diseño orientado a objetos | 04:30–05:20 | I.8 |
| 10. UML de identidad, reservas y documentos | 05:20–05:55 | I.8 |
| 11. UML del catálogo y paquetes | 05:55–06:30 | I.8 |
| 12. Protección de credenciales y documentos | 06:30–07:50 | I.19 e I.20 |
| 13. Flujo de reserva y permisos | 07:50–08:20 | I.4 e I.8 |
| 14. BPMN y persistencia de la reserva | 08:20–09:00 | I.8 e I.20 |
| 15. Demostración con datos ficticios | 09:00–12:45 | I.4, I.8, I.19 |
| 16. 29 pruebas automatizadas aprobadas | 12:45–14:00 | I.16, I.19 e I.20 |
| 17. Mejoras con IA y decisiones técnicas | 14:00–15:00 | I.16 e I.20 |
| 18. Evidencia para la rúbrica individual | 15:00–15:25 | Cierre de los seis criterios |

### Diapositiva 1. Viajes Aventura

**Pantalla:** portada de la presentación. Puedes encender la cámara al comenzar.

**Qué decir**

> Hola, soy Gustavo Morales Díaz. Presentaré mi defensa individual de Viajes Aventura, un sistema de consola desarrollado en Python para gestionar una agencia de viajes. Voy a explicar los requerimientos que originaron el proyecto, sus modelos, la programación orientada a objetos, la reutilización de código y las mejoras de seguridad. Finalmente demostraré el funcionamiento del programa y sus pruebas.

**Código y prueba:** basta la portada. Presenta tu rol real en el desarrollo y continúa.

### Diapositiva 2. Problema y alcance de la solución

**Pantalla:** señala las cuatro filas de la diapositiva y muestra brevemente las tablas 1 y 2 del informe final.

**Qué decir**

> La agencia gestionaba información dispersa, cupos, pagos y documentos de forma manual. Tradujimos estas necesidades en requerimientos verificables. El catálogo y las reservas quedan almacenados en SQLite. La reserva bloquea cupos hasta su confirmación o cancelación. El agente registra los cobros recibidos, calcula la comisión y valida los documentos. Los accesos se restringen por identidad y rol. Por ejemplo, el RF-08 regula la reserva y el RNF-04 exige integridad de las operaciones.

**Código:** apunta al método `crear_reserva()` de base_datos.py, línea 656, como referencia de la regla de cupos. En el informe, vincula RF-03/RF-06 con catálogo, RF-08/RF-10/RF-11 con cupos, RF-13/RF-14 con documentos y RNF-01/RNF-07 con seguridad.

**Pruebas asociadas:** T09, T12–T16, T20–T23. Se demostrarán más adelante.

**Criterio 4.1.1.I.4 (10 puntos):** relacionar explícitamente necesidad, requerimiento y evidencia del comportamiento.

### Diapositiva 3. Planificación del proyecto

**Pantalla:** línea de tiempo, tabla de roles y Sprint Backlogs de la sección 3 del informe.

**Qué decir**

> La planificación consideró cuatro sprints, desde la semana 15 hasta la 18. Primero se diseñaron los requerimientos y modelos. Luego se planificó la seguridad y el catálogo, después reservas, pagos y documentos y, en el último sprint, liquidaciones, pruebas e informe. El equipo se organizó con Gustavo Morales en desarrollo y coordinación, y Daniel Cañupan en análisis y documentación.

Explica qué tareas realizaste realmente, qué entregable quedó terminado en cada iteración y cómo se priorizó el Product Backlog. Usa tu evidencia de avance, repositorio o archivos si la tienes.

**Código:** carpeta final para señalar los entregables de implementación.

**Pruebas:** menciona la suite de cierre como evidencia de verificación del producto.

**Criterio 4.1.3.I.12 (3 puntos):** tiempos, responsables y entregables.

### Diapositiva 4. Cuatro módulos con responsabilidades definidas

**Pantalla:** presentación y árbol de archivos del proyecto.

**Qué decir**

> El programa está dividido en cuatro módulos. programa_general.py presenta las opciones y recibe los datos. clases.py representa las entidades y sus reglas. base_datos.py conecta a SQLite, comprueba autorización y administra transacciones. seguridad.py se encarga de las credenciales y del cifrado de folios. Esta separación permite revisar el dominio, la persistencia y la seguridad en archivos específicos.

**Código para mostrar:** programa_general.py, `ejecutar()`, líneas 526–551. Señala cómo instancia BaseDatos, configura al administrador inicial, abre el menú principal y cierra la conexión. Muestra `requirements.txt` con bcrypt 4.3.0 y cryptography >=46,<52.

**Prueba asociada:** T23, reapertura de SQLite, y T26, inicio de sesión y menús.

**Criterios:** 4.1.2.I.8 y 4.1.5.I.19, correspondencia entre diseño y separación del código.

### Diapositiva 5. Casos de uso por rol

**Pantalla:** el diagrama con las vistas azul, verde y naranja.

**Qué decir**

> El administrador, en azul, mantiene el catálogo, registra agentes y supervisa las operaciones. El agente, en verde, registra clientes, atiende sus reservas, cobra y valida documentos. El cliente, en naranja, puede registrarse, consultar destinos y paquetes, reservar y cancelar sus reservas pendientes. La primera ejecución crea el único administrador. El sistema comprueba los permisos antes de ejecutar cada acción.

**Código:** programa_general.py, `menu_administrador()` (425), `menu_agente()` (462), `menu_cliente()` (503). Después base_datos.py, `identidad()` (282–291) y `_alcance_reserva()` (718–723). Muestra una llamada a `self.identidad(sesion, ADMIN)` en guardar_destino (377).

**Prueba asociada:** T06, T07 y T27. Verifican permisos, titularidad y registro administrativo restringido.

**Criterio 4.1.2.I.8 (10 puntos):** explicar cómo el modelo coincide con las operaciones y los roles del programa.

### Diapositiva 6. Relaciones include y extend

**Pantalla:** señala los paneles morados de reserva, cobro y documentación.

**Qué decir**

> En UML, include representa un comportamiento obligatorio del caso de uso base. Por ejemplo, crear una reserva incluye comprobar la cotización y los cupos, y cancelar una pendiente incluye liberar los cupos. Extend representa un comportamiento condicional. Confirmar la reserva extiende registrar pago cuando el saldo llega a cero. La confirmación incluye registrar la deuda y la comisión. Marcar lista para viajar requiere verificar el pago y todos los documentos exigidos.

**Código:** base_datos.py, `crear_reserva()` (656–716), `registrar_pago()` (786–806), `_confirmar_reserva()` (808–830) y `marcar_lista()` (913–934). Muestra primero la condición que desencadena confirmación y luego la validación que bloquea la salida.

**Pruebas asociadas:** T13–T16 y T20–T22. Caso 15 verifica abono parcial y caso 16 confirma el saldo y registra deuda y comisión una sola vez.

**Criterio 4.1.2.I.8:** relacionar cada dependencia UML con una regla de negocio.

### Diapositiva 7. Reutilización de evaluaciones anteriores

**Pantalla:** tabla de la diapositiva y REUTILIZACION_DE_CODIGO.md. Abre REF-01 y después REF-02 o REF-05.

**Qué decir**

> Para la versión final se reutilizaron fragmentos del login de EVA3, del proyecto pooecotech y de versiones previas de Viajes Aventura. Se mantuvieron getpass, bcrypt, las consultas parametrizadas, la estructura de identidad y la conexión SQLite. Las adaptaciones asistidas por Codex incorporaron persistencia, permisos, validaciones y una clave Fernet externa. En el archivo de evidencia se indica la procedencia de cada fragmento y se compara con el resultado final.

**Código que debes comparar**

| Origen documentado | Adaptación final |
|---|---|
| REF-01, EVA3 `programas_propios/login_con_bycript.py`, líneas 8–22 y 28–40 | seguridad.py, 20–27, 46–72 |
| REF-02, EVA3 anterior, programa_general.py, registro y login | base_datos.py, 298–366 |
| REF-03–REF-05, pooecotech Persona/Empleado/Usuario | clases.py, 39–94 |
| REF-06–REF-07, conexión y responsabilidades de administración | base_datos.py, 214–256, y programa_general.py, 425–459 |
| REF-08, EVA4 original, security.py | seguridad.py, 80–118 |

**Pruebas asociadas:** T05, T06, T23, T28. Muestra las adaptaciones y explica por qué se conservó o cambió cada fragmento.

**Criterio 4.1.4.I.16 (10 puntos):** distingue la procedencia, la ayuda de IA y tu revisión personal.

### Diapositiva 8. Ejemplo de reutilización: login con bcrypt

**Pantalla:** comparación lado a lado. Abre seguridad.py, líneas 46–56, junto a REF-01.

**Qué decir**

> En EVA3, bcrypt generaba una sal con gensalt y una huella con hashpw. La huella quedaba en un diccionario de usuarios. En la adaptación se mantiene el algoritmo y se define el costo 12 explícitamente. También se valida la confirmación, se exige un mínimo de 10 caracteres y un máximo de 72 bytes en UTF-8. La huella se almacena como BLOB en SQLite y cada cuenta tiene un alias único.

**Código para mostrar**

```python
# Final: seguridad.py, dentro de generar_hash()
contrasena_bytes = contrasena.encode("utf-8")
if len(contrasena) < 10 or not contrasena.strip() or len(contrasena_bytes) > 72:
    raise ValueError("Usa al menos 10 caracteres y como máximo 72 bytes UTF-8.")
sal = bcrypt.gensalt(rounds=12)
return bcrypt.hashpw(contrasena_bytes, sal)
```

Abre también `_crear_usuario()` de base_datos.py, líneas 298–311, y señala el INSERT con parámetros `?`. En seguridad.py, 63–72, muestra checkpw y la huella auxiliar para una cuenta inexistente.

**Prueba asociada:** T05 (pruebas_final.py, 114–127) verifica el tipo BLOB, dos sales diferentes, el prefijo de costo 12 y la coincidencia mediante checkpw. T02 valida alias único y T04 el registro inválido.

**Criterios 4.1.4.I.16 e I.20:** argumenta el cambio y la comprobación que lo respalda.

### Diapositiva 9. Diseño orientado a objetos

**Pantalla:** esquema de jerarquía Persona/Usuario/roles y luego clases.py.

**Qué decir**

> Apliqué cinco conceptos de programación orientada a objetos. La herencia permite que Usuario reutilice los atributos de Persona y que los perfiles se especialicen. El encapsulamiento concentra la huella y los datos de un objeto tras sus métodos y propiedades. La abstracción define un método común de precio. El polimorfismo hace que cada tipo de servicio lo calcule según sus reglas. La composición permite que el paquete posea sus componentes de costo contractual.

**Código exacto que debes señalar**

| Concepto | Fragmento de clases.py |
|---|---|
| Encapsulamiento | 39–68: `self.__nombre`, `@property` y `self.__huella`; 287–294: propiedad precio total y saldo de Reserva |
| Herencia | 53: `class Usuario(Persona)`; 60: `super().__init__(...)`; roles 70, 75 y 90 |
| Abstracción | 138–161: `ServicioTuristico(ABC)` y `@abstractmethod` |
| Polimorfismo | 164–188: cada subclase implementa `calcular_precio()` |
| Composición | 189–254: `ComponentePaquete`, `PaqueteTuristico` y su colección de componentes |

**Prueba asociada:** T11 verifica precios distintos y que la clase abstracta no se instancia directamente. T17 demuestra conservación de las condiciones históricas de una reserva.

**Criterio 4.1.2.I.8:** conecta cada concepto con una clase y una responsabilidad del modelo.

### Diapositiva 10. UML de identidad, reservas y documentos

**Pantalla:** los dos acercamientos del diagrama de clases, azul para identidad y naranja para operaciones de reservas.

**Qué decir**

> El triángulo vacío representa generalización o herencia. Persona es la clase base de Usuario, y los tres perfiles heredan de Usuario. Las asociaciones entre Cliente, AgenteVentas y Reserva tienen multiplicidades. Una reserva corresponde a un cliente, un agente y un paquete; puede poseer varios pasajeros y registrar varios pagos durante su vida. El rombo lleno entre Reserva y Pasajero indica composición. Documento pertenece al pasajero y verifica la vigencia. LiquidacionSueldo suma sueldo base y comisiones.

**Código:** clases.py, 39–94; `Reserva` (270–303), `Documento` (304–331) y `LiquidacionSueldo` (332–342). En BaseDatos, 656–716, señala el INSERT de reserva y pasajeros y los identificadores de cliente, agente y paquete.

**Pruebas asociadas:** T07, T14, T19, T20–T22 y T29.

**Criterio 4.1.2.I.8:** justifica relaciones, atributos, métodos y cardinalidad con código real.

### Diapositiva 11. UML del catálogo y paquetes

**Pantalla:** las dos vistas verdes del diagrama. Amplía `ServicioTuristico` si es necesario.

**Qué decir**

> Proveedor y Destino se relacionan con los servicios. ServicioTuristico establece calcular_precio como un método abstracto. Vuelo suma tarifa y tasas; Alojamiento multiplica tarifa por noches; TourAventura suma el costo de equipamiento. PaqueteTuristico agrupa al menos dos destinos, indicado con un rombo vacío, y posee uno o más componentes, indicado con un rombo lleno. Los componentes conservan su costo y las reservas guardan los valores históricos.

**Código:** clases.py, 138–188 (fórmulas concretas), 189–254 (composición, costo, recargo y cupos). Para comprobar la persistencia muestra base_datos.py, `guardar_paquete()`, desde 531, y `crear_reserva()`, 656–716.

**Pruebas asociadas:** T11, T12 y T17. En T11 los resultados esperados son $40.000 para Vuelo, $30.000 para Alojamiento y $1.500 para TourAventura. T12 verifica costo $50.000 y venta $60.000. Los casos de prueba usan datos ficticios.

**Criterio 4.1.2.I.8:** explicar herencia, abstracción, polimorfismo, agregación y composición de acuerdo con los archivos.

### Diapositiva 12. Protección de credenciales y documentos

**Pantalla:** comparación de hash y cifrado. Luego cambia al editor.

**Qué decir**

> Para las contraseñas se utiliza bcrypt. getpass oculta lo que se escribe, la contraseña se convierte a UTF-8 y bcrypt incorpora una sal individual y un factor de trabajo 12 a la huella. checkpw verifica una credencial contra esa huella. El programa permite tres intentos por procedimiento de login, devuelve un mensaje genérico y vuelve a consultar el rol de la sesión en SQLite.
>
> Los folios de documentos deben recuperarse cuando un agente autorizado los consulta. Por eso Fernet cifra y autentica el dato, y permite verificar su integridad antes de descifrarlo. La clave se conserva fuera del proyecto por defecto, con permisos restringidos en POSIX. Si falta la clave cuando hay documentos o una clave incorrecta impide abrir un folio, el sistema rechaza continuar.

**Código que debes mostrar en este orden**

1. seguridad.py, 20–27, `getpass.getpass()`.
2. seguridad.py, 46–72, `gensalt(rounds=12)`, `hashpw()`, `checkpw()`.
3. programa_general.py, 116–139, límite de intentos, autenticación, menú y cierre.
4. base_datos.py, 282–291 y 345–366, identidad y sesión revocable.
5. seguridad.py, 80–118, `cargar_fernet()`, `encrypt()`, `decrypt()`, `InvalidToken`. Indica que la clave por defecto está en `~/.viajes_aventura_final/clave_fernet.key`.
6. base_datos.py, 844–912, folio cifrado como BLOB y consulta restringida al agente asignado.

La documentación complementaria menciona SHA-256 con sal. Justifica que se adoptó bcrypt como ajuste de diseño por continuidad con el login de EVA3, utilizando una biblioteca especializada con costo configurable. La protección Fernet se aplica a los folios y la confidencialidad de los archivos locales depende también de los permisos del equipo y de la custodia de la clave.

**Pruebas asociadas:** T01–T08, T22, T26 y T28–T29. En la diapositiva 16 señala los rechazos de permisos, clave incorrecta y token alterado.

**Criterios 4.1.5.I.19 (8 puntos) e I.20 (10 puntos):** explicar mecanismos, límites, amenazas y resultado de las pruebas.

### Diapositiva 13. Flujo de reserva y permisos

**Pantalla:** los estados Pendiente, Confirmada y Lista para viajar.

**Qué decir**

> Cuando un cliente solicita una reserva, el sistema asigna al primer agente por ID. Los cupos quedan bloqueados en estado Pendiente. El agente asignado puede registrar un abono o completar el saldo. Al llegar a cero, la reserva cambia a Confirmada, los cupos pasan a vendidos y se registra deuda y comisión. Solo pasa a Lista para viajar cuando el pago está completo y los documentos exigidos están validados y tienen vigencia posterior al regreso. Cancelar una pendiente libera sus cupos.

**Código:** base_datos.py, `crear_reserva()` (656–716), `cancelar_reserva()` (776–784), `registrar_pago()` (786–806), `_confirmar_reserva()` (808–830) y `marcar_lista()` (913–934). En clases.py, 294–302, muestra la transición por pago.

**Pruebas asociadas:** T13–T16, T20–T22, T27.

**Criterios 4.1.1.I.4 y 4.1.2.I.8:** relacionar problema de sobreventa, flujo de cobro y estado de viaje con las reglas implementadas.

### Diapositiva 14. BPMN y persistencia de la reserva

**Pantalla:** figura del BPMN corregido y las dependencias de BaseDatos (figuras 3 y 10a del informe).

**Qué decir**

> El BPMN muestra dos calles, Cliente o Agente y Sistema. Desde el evento de inicio se consultan paquetes, se elige uno y se ingresa la cantidad de pasajeros. La compuerta decide si el precio y los cupos continúan vigentes. Si se aprueba, se asigna el agente y se crea la reserva pendiente. La fachada BaseDatos coordina el dominio y SQLite. Usa BEGIN IMMEDIATE antes de realizar las validaciones y escrituras. Con commit confirma toda la operación y con rollback revierte los cambios ante un error.

**Código:** base_datos.py, 214–256: sqlite3.connect, PRAGMA foreign_keys, `_transaccion()` y consulta parametrizada. Desde 656, señala `with self._transaccion()`, la validación de precio y cupos y los INSERT. Para explicar la reserva frente a concurrencia muestra T25, desde línea 397.

**Pruebas asociadas:** T08 (parámetros SQL), T23 (persistencia y FK), T24 (rollback), T25 (dos solicitudes por último cupo).

**Criterios I.8 e I.20:** coherencia BPMN y código; explicar cómo la transacción protege la integridad y las pruebas comprueban los rechazos.

### Diapositiva 15. Demostración con datos ficticios

**Pantalla:** muestra el costo y el precio en la diapositiva. Cambia a la terminal de la copia aislada precargada.

**Qué decir al iniciar**

> Voy a demostrar la versión final con un catálogo ficticio preparado previamente. El paquete Araucanía incluye Temuco y Pucón con costo de cinco mil pesos cada uno y un vuelo que cuesta cuarenta mil. El costo total por pasajero es cincuenta mil y, con recargo del veinte por ciento, el precio de venta es sesenta mil pesos.

Realiza las acciones principales A–D. El recorrido completo y las opciones exactas están en la siguiente tabla. Para ajustar el tiempo puedes cubrir los casos extendidos con la suite de la diapositiva 16.

| Paso | Acciones que debes ejecutar | Resultado que debes mostrar |
|---|---|---|
| A. Login (menú principal, opción 1) | Ingresa `cliente_video` con contraseña incorrecta tres veces. Reingresa con credencial válida como `admin_video`. | Mensaje genérico, intentos restantes y retorno al menú; menú Administrador con permisos adecuados. |
| B. CRUD (Administrador **3**, Destinos) | 2 Crear Valdivia Demo, Chile, Valdivia, descripción, costo 3000, disponible s; 1 buscarlo; 3 modificar por ID, repetir campos y subir a 4000; 1 buscar; 4 eliminar solo el destino de prueba; 1 buscar nuevamente. Regresa con 5. | Destino creado, consultado, actualizado y eliminado. El paquete Araucanía se mantiene intacto. En Administrador 6, opción 1, muestra precio $60.000 y 2 cupos; vuelve con 5. |
| C1. Reserva (Cliente) | Cierra administrador con 12; login como `cliente_video`; opción 3 Solicitar reserva, ID del paquete, un pasajero ficticio y s. Anota el ID. Opción 2 consulta cupos. Cierra con 6. | Estado Pendiente, un cupo bloqueado y un cupo disponible. |
| C2. Pago (Agente) | Login como `agente_video`. Opción 6 Registrar pago, ID de reserva. Intenta $60.001, luego $20.000. Repite opción 6 y pulsa Enter para pagar saldo. Opción 8 Mis comisiones. | El monto superior al saldo se rechaza. Abono $20.000 deja saldo $40.000, estado Pendiente. Pago total cambia a Confirmada y la comisión es $3.000 (5%). |
| D1. Documentos (Agente) | Opción 5 Reservas asignadas, detalle por ID; anota ID de pasajero. Opción 7 Documentos, opción 5 marcar lista sin documentos. Opción 2 registra Pasaporte (tipo 2) y folio ficticio; vencimiento = regreso. Opción 4, ID del documento, responde s. | Rechaza la salida sin documentación y rechaza validar un pasaporte que vence el día del regreso. |
| D2. Documento válido y reapertura | En Documentos 2 reemplaza Pasaporte con vencimiento un día posterior. Opción 4 validar y responder s. Opción 5 marcar lista; opción 3 consultar folio ficticio. Vuelve con 6; cierra agente con 10; sal con 3. Reabre la misma copia si te queda tiempo y consulta otra vez como agente. | Estado Lista para viajar y folio ficticio recuperable. Después del reinicio se conserva reserva, documentos y clave. |

**Cómo narrar mientras operas**

- Login: «La entrada incorrecta se rechaza y el tipo de menú depende del rol de la cuenta».
- CRUD: «Aquí verificamos creación, lectura, actualización y eliminación de un destino en SQLite».
- Reserva: «El cupo se bloquea desde la solicitud para evitar venderlo dos veces».
- Cobros: «El abono parcial mantiene Pendiente; completar el saldo confirma y registra deuda y comisión».
- Documentos: «El requisito de fecha es estricto. Sin folios vigentes y validados, la reserva no queda lista».

**Cálculo financiero:** para el pasajero del ejemplo, el proveedor queda con deuda de $40.000 y el margen estimado es $60.000 − $50.000 − $3.000 = $7.000. Si queda tiempo, administrador 4, opción 1 para ver deuda, y administrador 7 para ver detalle y margen.

**Casos extendidos si tienes más tiempo**

- Con un cupo disponible, intenta solicitar dos pasajeros para demostrar el rechazo de sobreventa. T13 y T25 también comprueban los cupos.
- Crea y cancela otra reserva pendiente para demostrar liberación del cupo. T14 valida que conserva el abono registrado cuando existe y la devolución se gestiona por separado.
- Prueba registrar otra vez el mismo alias ficticio. T02 verifica la unicidad.
- Muestra liquidaciones (administrador 9) con comisiones de un mes cerrado solo si preparaste datos de ese período. En caso contrario explica T19, que construye su propia fecha y datos.

**Código:** durante la demostración mantén la terminal en pantalla. Puedes volver puntualmente a `menu_agente()` (462–500) para explicar que una única opción de pago representa ambos comportamientos.

**Criterios I.4, I.8, I.19 e I.20:** mostrar funcionalidades ligadas al problema, estados, seguridad y persistencia. Usa T09, T13–T16 y T20–T23 como respaldo.

### Diapositiva 16. 29 pruebas automatizadas aprobadas

**Pantalla:** indicador 29/29 de la diapositiva, luego terminal original de `Viajes_Aventura_Final` y pruebas_final.py.

**Ejecuta tú mismo la suite completa:** 

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v
```

En Windows o con el entorno virtual activado: `python -B evidencias/pruebas_final.py -v`.

El informe final registra 29/29 casos aprobados en 2,889 segundos. La revisión para este guion volvió a comprobar 29/29, en 2,832 segundos. En el video lee tu resultado real, ya que el tiempo depende del equipo.

**Qué decir**

> Las pruebas utilizan una base SQLite y una clave temporal con datos ficticios. Verifican tanto operaciones válidas como errores que deben rechazarse. Por ejemplo, T05 verifica sales distintas con costo bcrypt 12, T06 y T07 comprueban acceso restringido, T24 fuerza un fallo y revisa que el rollback mantenga los datos coherentes, T25 prueba dos solicitudes simultáneas por la última plaza y T28–T29 comprueban la protección de la clave y la integridad del folio cifrado.

**Código:** muestra los métodos de prueba T05 (114–127), T24 (377–396), T25 (397–420) y T28–T29 (449–488). Explica de qué se compone una aserción, qué se espera que falle y por qué `OK` significa que se obtuvo el comportamiento esperado, incluido el rechazo.

**Pruebas según rúbrica:** consulta el apartado 3 para identificar los comandos puntuales si necesitas presentar una prueba específica. La aplicación y T05 usan costo bcrypt 12; otros casos de reglas de negocio utilizan fixtures con menor costo para acelerar la ejecución.

**Criterios:** 4.1.4.I.16, 4.1.5.I.19 e I.20.

### Diapositiva 17. Mejoras con IA y decisiones técnicas

**Pantalla:** comparación de 2.049 frente a 1.998 líneas, y EVIDENCIAS_USO_IA.md.

**Qué decir**

> Con apoyo de Codex se adaptó y simplificó la versión previa del programa. El código principal pasó de 2.049 a 1.998 líneas físicas. La interfaz unificó los abonos y pagos completos, se automatizó la custodia de la clave Fernet mediante un archivo persistente y se limitó el alta administrativa a un administrador inicial y agentes registrados. Las decisiones se evaluaron mediante las reglas y pruebas del programa. La asignación al primer agente reduce complejidad, aunque concentra reservas en ese agente.

El conteo incluye comentarios y líneas en blanco de los cuatro módulos principales. La diferencia de 51 líneas es una medida de tamaño; la calidad del cambio depende de que conserve los comportamientos verificados.

**Escoge al menos una mejora que hayas comprobado personalmente y muéstrala**

| Mejora | Fragmento final | Prueba real que puedes ejecutar | Ventaja y límite que debes explicar |
|---|---|---|---|
| Pagos unificados | programa_general.py, 479–487; base_datos.py, 786–830 | T15, T16, T24 | Una entrada acepta monto o saldo completo; la base mantiene validación y atomicidad. |
| Gestión de clave | seguridad.py, 80–118; base_datos.py, 225–231 | T22, T28, T29 | Reapertura con clave original y rechazo de clave incorrecta; requiere conservar la clave. |
| Asignación determinista | base_datos.py, 661–676 | T27 | Selección por menor ID; concentra la carga en un agente. |
| Alta administrativa única | base_datos.py, 313–344 | T06, T27 | Limita la creación de roles privilegiados; la recuperación de cuenta administrativa queda fuera del alcance. |

**Completa antes de grabar con tu experiencia real**

> La propuesta que analicé fue [indica cuál]. Antes ocurría [problema concreto]. La propuesta cambia [archivo y fragmento]. Decidí [aceptarla, ajustarla o descartarla] porque [justificación técnica]. Ejecuté [método de prueba o acción de consola] y obtuve [resultado observado]. Mi aporte personal fue [acción verificable que realizaste].

Si modificaste código, muestra el antes y el después y verifica el cambio. Si revisaste y aceptaste una propuesta, explica la decisión técnica y el resultado que comprobaste. Registra la evidencia de tu participación en el archivo EVIDENCIAS_USO_IA.md.

**Criterios 4.1.4.I.16 e I.20:** análisis crítico, decisión técnica, prueba observada y aporte personal.

### Diapositiva 18. Evidencia para la rúbrica individual

**Pantalla:** tabla de los seis criterios individuales.

**Qué decir**

> Para cerrar, el requerimiento se relacionó con la problemática y quedó modelado en BPMN y UML. La implementación usa cuatro módulos, orientados a objetos y persistencia SQLite. Las credenciales se protegen con bcrypt y los folios con Fernet. Las pruebas comprueban el funcionamiento del catálogo, reservas, cobros, documentación y seguridad. La reutilización y las mejoras asistidas por IA quedan documentadas. Con las evidencias mostradas concluyo mi defensa individual. Muchas gracias.

Si puedes, añade una frase concreta sobre lo que aprendiste de tu propia revisión o modificación.

**Criterios:** los seis, con una evidencia correspondiente. Los 51 puntos de la tabla son los máximos de la rúbrica individual; la calificación depende de la evaluación del desempeño.

## 3. Pruebas que debes ejecutar según la rúbrica

La suite completa se ejecuta durante la diapositiva 16. Los siguientes grupos permiten mostrar una verificación específica sin volver a recorrer todas las pantallas. La carpeta debe ser `Viajes_Aventura_Final`.

| Criterio oficial | Qué debe acreditar el video | Pruebas asociadas |
|---|---|---|
| **4.1.1.I.4** (10 pt) Requerimientos y problema | Diapositivas 2, 13, 15. CRUD, catálogo, control de cupos, reserva, cobro y documentación. | T09–T16, T20–T22 |
| **4.1.2.I.8** (10 pt) Trazabilidad de modelos | Diapositivas 5–6, 9–11, 13–14. UML y BPMN vinculados con métodos y reglas. | T07, T11–T17, T19–T25 |
| **4.1.3.I.12** (3 pt) Planificación | Diapositiva 3. Tiempos, roles, backlog y entregables verificables. | Mostrar planificación. T01–T29 respaldan la verificación del último sprint. |
| **4.1.4.I.16** (10 pt) Análisis de IA | Diapositivas 7–8, 16–17. Código anterior, cambio concreto, decisión personal y comprobación. | T05 y los casos de la mejora elegida, por ejemplo T15–T16 o T28–T29 |
| **4.1.5.I.19** (8 pt) Protección de información | Diapositivas 12, 15–16. Contraseñas, cifrado, autorización y clave. | T01–T08, T22, T26, T28–T29 |
| **4.1.5.I.20** (10 pt) Evaluación de seguridad | Diapositivas 12, 14, 16–17. Rechazos reales, SQL parametrizado, rollback, concurrencia y protección de folios. | T05–T08, T24–T29 |

### Comandos puntuales por bloque

Usa `python` en lugar de `./.venv/bin/python` si ya activaste el entorno virtual o estás en Windows. Todos se ejecutan sobre bases temporales.

**1. Autenticación, roles y consultas parametrizadas (I.19 e I.20)**

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_05_bcrypt_blob_y_sales_distintas PruebasSistema.test_06_permisos_en_operaciones PruebasSistema.test_07_reserva_de_otro_cliente_y_agente PruebasSistema.test_08_sql_trata_caracteres_como_dato PruebasSistema.test_26_intentos_y_menus_por_rol
```

**2. CRUD, POO, paquetes y cupos (I.4 e I.8)**

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_09_destino_crud PruebasSistema.test_11_proveedores_servicios_y_calculo_polimorfico PruebasSistema.test_12_paquete_precio_fecha_y_eliminacion PruebasSistema.test_13_reserva_y_bloqueo_de_cupos
```

**3. Cobros y mejora del menú único (I.4, I.8 e I.16)**

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_15_abonos_e_importes_invalidos PruebasSistema.test_16_confirmacion_cupos_deuda_y_comision_unicos PruebasSistema.test_24_rollback_si_falla_la_comision
```

**4. Documentos, vigencia y cifrado (I.19 e I.20)**

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_20_documento_vencido_y_limite_estricto PruebasSistema.test_21_documento_faltante_o_sin_validacion PruebasSistema.test_22_lista_para_viajar_y_folio_cifrado PruebasSistema.test_28_clave_folio_persistente_y_auditoria_sin_secretos PruebasSistema.test_29_credencial_objeto_y_token_alterado
```

**5. Persistencia y concurrencia (I.8 e I.20)**

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_23_persistencia_y_foreign_keys PruebasSistema.test_24_rollback_si_falla_la_comision PruebasSistema.test_25_concurrencia_ultima_plaza
```

**6. Decisiones de roles, asignación y liquidaciones (I.4 e I.16)**

```bash
./.venv/bin/python -B evidencias/pruebas_final.py -v PruebasSistema.test_19_liquidacion_mensual_y_comision_asignada PruebasSistema.test_27_asignacion_sencilla_y_solo_un_administrador
```

### Resultados a interpretar frente a cámara

| Prueba y línea de pruebas_final.py | Qué comprobar y explicar |
|---|---|
| T01–T04, 81–113 | Registro, login, cierre de sesión, credenciales incorrectas y campos inválidos. |
| T05, 114–127 | Dos cuentas con la misma contraseña tienen huellas distintas, costo 12, tipo BLOB y checkpw correcto. |
| T06–T08, 128–165 | Rechazo de operaciones sin rol y de reservas ajenas; cadenas con sintaxis SQL siguen siendo datos. |
| T09–T10, 166–182 | Crear, leer, modificar y eliminar destinos; proteger destinos asociados. |
| T11–T12, 183–209 | Cálculo polimórfico, clase abstracta, paquete con dos destinos y precio de venta. |
| T13–T14, 210–229 | Cumple el bloqueo de cupos, rechaza sobreventa y la cancelación libera plazas. |
| T15–T16, 230–254 | Monto inválido rechazado, abono parcial, confirmación, deuda y comisión sin duplicación. |
| T17–T19, 255–303 | Condiciones de reserva históricas, deuda y pagos a proveedores y remuneración en mes cerrado. |
| T20–T22, 304–362 | Vencimiento estricto, bloqueo por documento faltante, folio cifrado recuperable y estado Lista para viajar. |
| T23–T25, 363–420 | Persistencia al reabrir, claves foráneas, rollback y concurrencia por última plaza. |
| T26–T27, 421–448 | Tres intentos, menús por rol, primer agente por ID y administrador único. |
| T28–T29, 449–488 | Clave ausente o incorrecta rechazada, confidencialidad de la bitácora, permisos POSIX 600 y token adulterado rechazado. |

Ejecuta primero el comando general. Si el docente pide profundizar, elige uno de los bloques anteriores. Los resultados de tu grabación pueden servir como evidencia de la revisión personal que exige I.16 e I.20.

## Anexo A. Receta para preparar el catálogo antes de grabar

1. Abre la copia temporal nueva. El programa solicita datos del administrador inicial. Introduce los datos ficticios acordados y confirma su contraseña.
2. Menú principal 1 → login administrador, opción 1 Registrar agente. Introduce sueldo 500000 y tasa 5.
3. Administrador 3 Destinos → opción 2 dos veces. Crea Temuco y Pucón con país Chile, ciudad, descripción, costo 5000 y disponible s. Regresa con 5.
4. Administrador 4 Proveedores → opción 2. Registra Aerolínea Demo (tipo 1), correo y teléfono ficticios. Regresa con 7.
5. Administrador 5 Servicios → opción 2. Tipo 1 Vuelo, Vuelo Demo, ID del proveedor, ID de Temuco, tarifa 30000, tasas 10000, activo s. Regresa con 4.
6. Administrador 6 Paquetes → opción 2. Nombre Araucanía Demo, descripción, IDs de ambos destinos separados por coma, ID del vuelo, fechas calculadas, 2 cupos, recargo 20, documento 2 Pasaporte, activo s. Regresa con 5.
7. Administrador 12 → cerrar sesión. Menú principal 2 → registra el cliente `cliente_video`. Sal con 3.
8. Cuando vayas a grabar, reabre la misma copia temporal. Antes de comenzar, comprueba que el paquete tenga precio $60.000 y 2 cupos libres.

## Anexo B. Preguntas posibles del docente

**¿Por qué bcrypt y Fernet?**  
bcrypt almacena huellas unidireccionales para verificar credenciales. Fernet permite cifrar, autenticar y recuperar folios con la clave autorizada.

**¿Qué es un salt?**  
Un valor aleatorio incorporado al cálculo de la huella. Dos cuentas con la misma contraseña generan huellas distintas.

**¿Qué explicas ante el requisito de SHA-256?**  
El PDF complementario menciona SHA-256 con sal. Adoptamos bcrypt como decisión de diseño coherente con el login reutilizado de EVA3, con sal individual y costo configurable. El ajuste está documentado en las evidencias y el informe.

**¿Qué son self y super()?**  
self referencia la instancia actual. super() permite llamar al método de la clase padre y reutilizar, por ejemplo, su inicialización.

**¿Cómo diferencias agregación y composición?**  
El paquete agrupa destinos que existen independientemente (rombo vacío) y posee componentes de costo contractual (rombo lleno).

**¿Qué ocurre al perder la clave Fernet?**  
El folio deja de ser recuperable sin la clave original. Si hay datos cifrados, la aplicación impide continuar con una clave ausente o equivocada. La clave debe conservarse separada del respaldo de la base.

**¿Qué ocurre si dos clientes quieren reservar el último cupo?**  
BEGIN IMMEDIATE obtiene el turno de escritura, y dentro de la transacción se vuelve a verificar disponibilidad. T25 prueba que solo una solicitud obtiene el último cupo.

**¿Qué ocurre al cancelar una reserva con abono?**  
Se liberan cupos y se conserva el registro del dinero abonado. La devolución se gestiona por separado; T14 valida el estado de cancelación y la integridad financiera.

**¿Por qué es importante una consulta parametrizada?**  
SQL usa marcadores `?` que reciben datos por separado, como el alias de usuario. T08 comprueba que cadenas con sintaxis SQL se interpretan como valores.

**¿Cuál es una limitación y cómo la evaluaste?**  
La asignación al primer agente simplifica el proceso y concentra carga. También deben custodiarse la clave Fernet y el acceso directo a los datos SQLite. Explica el riesgo concreto que tú revisaste y la prueba que ejecutaste.

**¿Cuál fue tu aporte personal y cómo utilizaste la IA?**  
Describe una contribución concreta del proyecto, el fragmento que revisaste, la recomendación de Codex, tu decisión técnica y el resultado de la prueba. Lleva preparada tu evidencia, con los siguientes datos:

| Registro personal | Completar antes de grabar |
|---|---|
| Fragmento examinado | Archivo, función o líneas |
| Sugerencia de IA analizada | Qué propuso y por qué |
| Decisión personal | Qué acepté, modifiqué o descarté |
| Justificación | Beneficio esperado y límite |
| Prueba realizada por mí | Comando, método o pasos |
| Resultado observado | Salida o captura real |
| Aporte propio | Tarea, revisión o modificación verificable |

---

**Lista de verificación antes de grabar**

- [ ] Abrí la presentación final de 18 diapositivas y el informe actualizado.
- [ ] Tengo a mano el código anterior y los fragmentos de la versión final.
- [ ] Preparé la copia con datos ficticios, cuentas, catálogo y fechas válidas.
- [ ] Probé el login, la reserva, el pago y la validación documental antes de grabar.
- [ ] Ejecuté la suite en mi equipo y registré su salida real.
- [ ] Completé mi análisis y decisión personal sobre al menos una mejora asistida por IA.
- [ ] Mostré claramente los seis criterios individuales y finalicé con la conclusión.
