# Reutilización de código

Los ocho archivos fueron localizados en el Escritorio y leídos directamente. Los bloques siguientes reproducen fragmentos literales, con sus líneas en el archivo de origen y la ubicación final. Los fragmentos de la versión entregada se etiquetan como adaptación de Codex. Las comprobaciones de los orígenes ejecutaron solo las funciones pertinentes con datos y SQLite temporales; no se ejecutaron aplicaciones previas contra sus bases reales.

**Procedencia y autoría.** Se identifica como material original presentado por el estudiante el login de programas_propios. Los archivos de EVA3 entregado y pooecotech son material reutilizado de evaluaciones previas, con historial de autoría individual sin acreditar. Viajes_Aventura y Viajes_Aventura_Portable son bases previas con apoyo de IA. Las adaptaciones de esta entrega fueron realizadas por Codex. La revisión y los aportes personales posteriores del estudiante quedan pendientes.

## REF-01 — Login propio

- Proyecto y archivo original: `Eva3EcoTech/programas_propios/login_con_bycript.py`
- Símbolos: registrar y login
- Procedencia: Ubicado en programas_propios y presentado por el usuario como código suyo; se comprobó el contenido y la ejecución. La autoría exclusiva no se deduce de la ubicación.
- SHA-256: `fb827bbafb725756cd323986098e433a65815421f3ed1e80303be3602874b466`

### Fragmento original

Líneas 8–22

```python
def registrar():
    usuario = input("Crea tu usuario: ")
    Contraseña = getpass.getpass(
        "Crea tu contraseña: "
    )  # getpass = no muestra la contraseña mientras se escribe

    contraseña_a_bytes = Contraseña.encode("utf-8")
    salt = bcrypt.gensalt()  # genera una sal (por si dos usuarios tienen la misma contraseña, no se vea igual)
    contraseña_con_hash = bcrypt.hashpw(
        contraseña_a_bytes, salt
    )  # utiliza la sal para hashear la contraseña

    usuarios[usuario] = contraseña_con_hash

    print("Usuario registrado correctamente")
```

Líneas 28–40

```python
def login():
    usuario = input("Ingresa tu usuario: ")
    contraseña = getpass.getpass("Ingresa tu contraseña: ")

    if usuario in usuarios:
        contraseña_con_hash = usuarios[usuario]

        if bcrypt.checkpw(contraseña.encode("utf-8"), contraseña_con_hash):
            print("Inicio de sesión exitoso")
        else:
            print("Usuario o contraseña incorrectos")
    else:
        print("Usuario o contraseña incorrectos")
```

### Fragmento adaptado por Codex

Archivo final: [`seguridad.py`](../seguridad.py)

Líneas 20–27

```python
def leer_secreto(mensaje: str) -> str:
    # Reutilización EVA3, login_con_bycript.py: getpass oculta lo escrito. Si la terminal no puede ocultarlo, no leemos.
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass(mensaje)
        except getpass.GetPassWarning as error:
            raise ValueError("Usa una terminal interactiva para ingresar la contraseña.") from error
```

Líneas 46–56

```python
def generar_hash(contrasena: str, confirmacion: str) -> bytes:
    if contrasena != confirmacion:
        raise ValueError("Las contraseñas no coinciden.")
    # Reutilización EVA3 y pooecotech/usuario.py: UTF-8 convierte el texto en bytes, la representación que recibe bcrypt.
    contrasena_bytes = contrasena.encode("utf-8")
    if len(contrasena) < 10 or not contrasena.strip() or len(contrasena_bytes) > 72:
        raise ValueError("Usa al menos 10 caracteres y como máximo 72 bytes UTF-8.")
    # Un salt es un valor aleatorio por contraseña. gensalt() lo crea.
    sal = bcrypt.gensalt(rounds=12)
    # hashpw() obtiene una huella unidireccional que incorpora el salt.
    return bcrypt.hashpw(contrasena_bytes, sal)
```

Líneas 63–72

```python
def verificar_contrasena(contrasena: str, huella: bytes | None) -> bool:
    contrasena_bytes = contrasena.encode("utf-8")
    if not 1 <= len(contrasena_bytes) <= 72:
        return False
    # checkpw() recalcula la huella con el salt guardado. No hay descifrado.
    try:
        coincide = bcrypt.checkpw(contrasena_bytes, huella or _HASH_AUXILIAR)
    except (TypeError, ValueError):
        return False
    return huella is not None and coincide
```

**Decisión y mejora con IA.** Conservar getpass, encode, gensalt, hashpw y checkpw. El diccionario anterior podía perder o sobrescribir cuentas. Codex añadió confirmación, costo 12 explícito, longitud UTF-8, comprobación genérica y persistencia mediante BaseDatos.

**Resultado real.** REF-01 original correcto. Pruebas 01–05 y 26; terminal real con contraseña sin eco. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-02 — Registro persistente y menú EVA3

- Proyecto y archivo original: `Eva3EcoTech/PROGRAMA_ENTREGADO_EVA3/programa_general.py`
- Símbolos: preparar_tablas, registrar, login, menu y main
- Procedencia: Código de evaluación anterior. Los comentarios describen adaptaciones previas; autoría individual de cada línea sin confirmar.
- SHA-256: `768887e2445e56c80c3decbd8710d1da5f4eb64fc464fca489e7a1be112a56e4`

### Fragmento original

Líneas 66–79

```python
def registrar(bd):
    usuario, clave = credenciales()
    hash_clave = bcrypt.hashpw(clave, bcrypt.gensalt())
    # El INSERT guarda los bytes del hash. Los signos ? reciben valores por separado.
    try:
        with bd:
            bd.execute(
                "INSERT INTO usuarios (usuario, password_hash, rol) VALUES (?, ?, 'usuario')",
                (usuario, hash_clave),
            )
    except sqlite3.IntegrityError:
        print("Ese usuario ya existe.")
    else:
        print("Usuario registrado. Ya puedes iniciar sesión.")
```

Líneas 82–90

```python
def login(bd):
    usuario, clave = credenciales()
    fila = bd.execute(
        "SELECT id, password_hash FROM usuarios WHERE usuario = ?", (usuario,)
    ).fetchone()
    if fila and bcrypt.checkpw(clave, fila[1]):
        return fila[0]  # El menú recibe la identidad que acabamos de verificar.
    print("Usuario o contraseña incorrectos.")
    return None
```

Líneas 122–139

```python
def menu(bd):
    usuario = None
    continuar = True
    while continuar:
        try:
            if usuario is None:
                opcion = input(
                    "\n1 Registrar usuario | 2 Iniciar sesión | 0 Salir: "
                ).strip()
                if opcion == "1":
                    registrar(bd)
                elif opcion == "2":
                    usuario = login(bd)
                elif opcion == "0":
                    continuar = False
                else:
                    print("Opción inválida.")
            else:
```

Líneas 165–177

```python
def main():
    print("Base de datos:", RUTA_BD)
    try:
        # Igual que en conexion.py, abrimos ecotech.db junto al archivo del programa.
        with closing(sqlite3.connect(RUTA_BD)) as bd:
            preparar_tablas(bd)
            menu(bd)
    except sqlite3.Error:
        print(
            "Revisa la ruta de tu base existente, los permisos y la estructura de las tablas."
        )
    except (KeyboardInterrupt, EOFError):
        print("\nSesión finalizada.")
```

Líneas 18–18

```python
RUTA_BD = Path(__file__).resolve().with_name("ecotech.db")
```

Líneas 21–32

```python
def preparar_tablas(bd):
    # IF NOT EXISTS permite volver a abrir la base sin borrar el historial.
    bd.execute("PRAGMA foreign_keys = ON")
    with bd:
        # BEGIN protege toda la preparación, incluso si dos programas abren la base.
        bd.execute("BEGIN IMMEDIATE")
        bd.execute("""CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT, usuario TEXT NOT NULL COLLATE NOCASE UNIQUE,
            password_hash BLOB NOT NULL, rol TEXT NOT NULL CHECK (rol IN ('admin', 'usuario'))
        )""")
        bd.execute("""CREATE TABLE IF NOT EXISTS consultas_clima (
            id INTEGER PRIMARY KEY, ciudad TEXT NOT NULL, temperatura_c REAL NOT NULL,
```

### Fragmento adaptado por Codex

Archivo final: [`base_datos.py`](../base_datos.py)

Líneas 298–311

```python
def _crear_usuario(self, datos: tuple, huella: bytes, rol: str,
                   responsable: int | None, sueldo: int = 0, tasa: int = 0) -> int:
    try:
        cursor = self._conexion.execute(
            """INSERT INTO usuarios(nombre, usuario, correo, huella, rol, sueldo_base, tasa)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (*datos, huella, rol, sueldo, tasa),
        )
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise ValueError("El nombre de usuario ya está registrado.") from error
        raise
    self._auditar(responsable or cursor.lastrowid, "alta_usuario", cursor.lastrowid)
    return cursor.lastrowid
```

Líneas 345–361

```python
def autenticar(self, usuario: str, clave: str) -> str | None:
    fila = self._conexion.execute(
        "SELECT id, nombre, usuario, correo, huella FROM usuarios WHERE usuario = ?", (usuario.strip().lower(),),
    ).fetchone()
    # Reutilización EVA3 y pooecotech/usuario.py: SELECT parametrizado y checkpw.
    if fila:
        usuario_objeto = Usuario(fila["id"], fila["nombre"], fila["usuario"], fila["correo"], fila["huella"])
        coincide = usuario_objeto.validar_contrasena(clave)
    else:
        coincide = verificar_contrasena(clave, None)
    usuario_id = fila["id"] if fila else None
    self._auditar(usuario_id, "login_correcto" if coincide else "login_rechazado")
    if coincide:
        sesion = token_urlsafe(32)
        self._sesiones[sesion] = usuario_id
        return sesion
    return None
```

Archivo final: [`programa_general.py`](../programa_general.py)

Líneas 155–169

```python
def menu_principal(bd: BaseDatos) -> None:
    opcion = ""
    while opcion != "3":
        opcion = mostrar_opciones(("Iniciar sesión", "Registrar cliente", "Salir"), "VIAJES AVENTURA")
        try:
            if opcion == "1":
                login(bd)
            elif opcion == "2":
                registrar(bd)
            elif opcion == "3":
                print("Gracias por utilizar Viajes Aventura.")
            else:
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)
```

Líneas 526–547

```python
def ejecutar() -> int:
    # Reutilización EVA3: abrir SQLite, ejecutar el menú y cerrar la conexión al terminar.
    bd = None
    try:
        bd = BaseDatos()
        while bd.requiere_administrador_inicial():
            print("Primera ejecución. Configura la cuenta administrativa local.")
            try:
                bd.crear_administrador_inicial(*capturar_registro())
                print("Cuenta administrativa inicial creada.")
            except ValueError as error:
                mostrar_error(error)
        menu_principal(bd)
    except (EOFError, KeyboardInterrupt):
        print("\nTerminal cerrada.")
    except ERRORES_OPERACION as error:
        mostrar_error(error)
        return 1
    finally:
        if bd is not None:
            bd.cerrar()
    return 0
```

**Decisión y mejora con IA.** Reutilizar INSERT y SELECT parametrizados, alias único, identidad de sesión, control de menús y cierre de conexión. Codex mantiene transacciones, bitácora y token de sesión revocable.

**Resultado real.** REF-02 original correcto incluso al reabrir SQLite. Pruebas 01, 02, 08, 23 y 26. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-03 — Persona

- Proyecto y archivo original: `pooecotech/clases/persona.py`
- Símbolos: Persona.__init__ y get_nombre
- Procedencia: Evaluación previa; atribución personal exacta pendiente.
- SHA-256: `e69fb75f668b18e5b6e1232a365f6a59f1b42eb0c1b8b27f914fe07abf09db88`

### Fragmento original

Líneas 3–13

```python
def __init__(self, id_persona: int, nombre: str, direccion: str, telefono: str, email: str):
    if not nombre or not direccion or not telefono:
        raise ValueError("Todos los campos son obligatorios.")
    if "@" not in email:
        raise ValueError("El correo electrónico no es válido.")
   # guarda los datos de persona
    self._id_persona: int = id_persona
    self._nombre: str = nombre
    self._direccion: str = direccion
    self._telefono: str = telefono
    self._email: str = email
```

Líneas 15–16

```python
def get_nombre(self) -> str:
    return self._nombre
```

### Fragmento adaptado por Codex

Archivo final: [`clases.py`](../clases.py)

Líneas 39–50

```python
class Persona:
    """Reutilización pooecotech/persona.py: identidad común con nombre encapsulado."""
    # __init__ inicializa cada instancia; self representa esa instancia.
    def __init__(self, id_persona: int, nombre: str, usuario: str, correo: str) -> None:
        self.id: int = id_persona
        self.__nombre: str = texto(nombre, "Nombre", 120)
        self.usuario: str = usuario
        self.correo: str = correo

    @property
    def nombre(self) -> str:
        return self.__nombre
```

**Decisión y mejora con IA.** Reutilizar constructor y atributos protegidos. Codex adapta a ID, nombre, alias y correo, usando nombre privado y propiedad.

**Resultado real.** REF-03 correcto; pruebas 01 y 29. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-04 — Empleado

- Proyecto y archivo original: `pooecotech/clases/empleado.py`
- Símbolos: Empleado.__init__ y obtener_sueldo
- Procedencia: Evaluación previa; atribución personal exacta pendiente.
- SHA-256: `8e5bc40d779d22fa258e7c4fb43483c5f1b8facba297ad3047dbc95094c00ca0`

### Fragmento original

Líneas 5–12

```python
def __init__(self, id_persona: int, nombre: str , direccion: str , telefono: str, email: str, fecha_de_contrato: date, rol_o_cargo: str, sueldo: float):
#llamamos al contructor de la clase persona
    super().__init__(id_persona, nombre, direccion, telefono, email)
# guardamos los datos del empleado
    self._fecha_de_contrato = fecha_de_contrato
    self._rol_o_cargo = rol_o_cargo
    self._sueldo = sueldo
    self._departamento = None # None es para identicar que aun no hay departamento asignado
```

Líneas 14–15

```python
def obtener_sueldo(self) -> float:
    return self._sueldo
```

### Fragmento adaptado por Codex

Archivo final: [`clases.py`](../clases.py)

Líneas 75–87

```python
class AgenteVentas(Usuario):
    """Herencia de Usuario; adapta el sueldo de pooecotech/empleado.py."""
    rol = AGENTE

    def __init__(self, id_persona: int, nombre: str, usuario: str, correo: str,
                 sueldo_base: int, tasa: int, acumuladas: int = 0) -> None:
        super().__init__(id_persona, nombre, usuario, correo)
        self.sueldo_base = entero(sueldo_base, "Sueldo base")
        self.tasa = entero(tasa, "Comisión (%)", 0, 100)
        self.comisiones_acumuladas = entero(acumuladas, "Comisiones acumuladas")

    def calcular_comision(self, precio_total: int) -> int:
        return porcentaje(precio_total, self.tasa)
```

**Decisión y mejora con IA.** Reutilizar super() y sueldo. Codex adapta la identidad a Usuario y agrega comisión por venta y validación del sueldo.

**Resultado real.** REF-04 correcto (instancia hereda Persona y conserva sueldo). Pruebas 16, 19 y 27. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-05 — Usuario

- Proyecto y archivo original: `pooecotech/clases/usuario.py`
- Símbolos: Usuario.__init__, validar_contraseña y permiso_verificado
- Procedencia: Evaluación previa; atribución personal exacta pendiente.
- SHA-256: `916f17bba165cd50e217028314b50c582041d927e476b5900f3b243edc6ddeff`

### Fragmento original

Líneas 5–10

```python
def __init__(self, nombre_de_usuario: str, contraseña: str):
    self._guardar_nombre_de_usuario = nombre_de_usuario
    self._guardar_contraseña = contraseña
    contraseña_a_bytes = contraseña.encode("utf-8")# convierte la contraseña a bytes para poder hashearla
    salt = bcrypt.gensalt() #genera una sal (por si dos usuarios tienen la misma contraseña, no se vea igual)
    self._guardar_contraseña = bcrypt.hashpw(contraseña_a_bytes, salt) #aqui se guarda la contraseña hasheada
```

Líneas 14–19

```python
def validar_contraseña(self, contraseña: str)-> bool:
    contraseña_a_bytes = contraseña.encode("utf-8")
    if bcrypt.checkpw(contraseña_a_bytes, self._guardar_contraseña):# bcrypt.checkpw() compara la contraseña ingresada con la contraseña hasheada guardada en el objeto usuario
        return True
    else:
        return False
```

Líneas 21–22

```python
def permiso_verificado(self)-> bool:
    return True
```

### Fragmento adaptado por Codex

Archivo final: [`clases.py`](../clases.py)

Líneas 53–67

```python
class Usuario(Persona):
    """Adapta pooecotech/usuario.py: credencial privada y permiso de rol."""
    rol = None

    def __init__(self, id_persona: int, nombre: str, usuario: str, correo: str,
                 huella: bytes | None = None) -> None:
        # super() llama al constructor de Persona para reutilizar sus atributos.
        super().__init__(id_persona, nombre, usuario, correo)
        self.__huella = huella

    def validar_contrasena(self, clave: str) -> bool:
        return verificar_contrasena(clave, self.__huella)

    def permiso_verificado(self, roles: tuple) -> bool:
        return self.rol in roles
```

Archivo final: [`seguridad.py`](../seguridad.py)

Líneas 63–72

```python
def verificar_contrasena(contrasena: str, huella: bytes | None) -> bool:
    contrasena_bytes = contrasena.encode("utf-8")
    if not 1 <= len(contrasena_bytes) <= 72:
        return False
    # checkpw() recalcula la huella con el salt guardado. No hay descifrado.
    try:
        coincide = bcrypt.checkpw(contrasena_bytes, huella or _HASH_AUXILIAR)
    except (TypeError, ValueError):
        return False
    return huella is not None and coincide
```

**Decisión y mejora con IA.** Reutilizar credencial encapsulada y verificación por método. Codex recibe una huella existente desde SQLite, evita guardar la contraseña temporalmente como atributo y centraliza bcrypt en seguridad.py.

**Resultado real.** REF-05 correcto (clave válida e inválida). Pruebas 05 y 29. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-06 — Administrador

- Proyecto y archivo original: `pooecotech/clases/administrador.py`
- Símbolos: Administrador, permiso_verificado y mostrar_menu
- Procedencia: Evaluación previa; atribución personal exacta pendiente.
- SHA-256: `8fb4d2a844e884f40c52b017b9b83aa9a1e038d7346d4636d115624dc0e60c5e`

### Fragmento original

Líneas 4–18

```python
class Administrador (Usuario):
      def __init__(self, nombre_de_usuario: str, contraseña: str):
            super().__init__(nombre_de_usuario, contraseña)

      def permiso_verificado(self) -> bool:  # Verificador de permiso para el administrador
            return True

      def mostrar_menu(self):
            print("**** MENU DEL ADMINISTRADOR ****")
            print("1. Registrar empleado")
            print("2. Eliminar empleado")
            print("3. Administrar departamentos")
            print("4. Administrar proyectos")
            print("5. Generar informes")
            print("6. Cerrar sesión")
```

### Fragmento adaptado por Codex

Archivo final: [`clases.py`](../clases.py)

Líneas 70–72

```python
class Administrador(Usuario):
    """Perfil que administra catálogos y cuentas de agentes."""
    rol = ADMIN
```

Líneas 66–67

```python
def permiso_verificado(self, roles: tuple) -> bool:
    return self.rol in roles
```

Archivo final: [`programa_general.py`](../programa_general.py)

Líneas 425–459

```python
def menu_administrador(bd: BaseDatos, sesion: str) -> None:
    # Reutilización pooecotech/administrador.py: menú exclusivo de administración.
    opcion = ""
    while opcion != "12":
        opcion = mostrar_opciones(("Registrar agente", "Usuarios", "Destinos", "Proveedores",
                                   "Servicios", "Paquetes", "Reservas", "Pagos de clientes",
                                   "Comisiones y liquidaciones", "Bitácora",
                                   "Cancelar reserva pendiente", "Cerrar sesión"), "ADMINISTRADOR")
        try:
            if opcion == "1":
                registrar(bd, sesion, AGENTE)
            elif opcion == "2":
                mostrar(bd.usuarios(sesion))
            elif opcion == "3":
                menu_destinos(bd, sesion)
            elif opcion == "4":
                menu_proveedores(bd, sesion)
            elif opcion == "5":
                menu_servicios(bd, sesion)
            elif opcion == "6":
                menu_paquetes(bd, sesion)
            elif opcion == "7":
                ver_reservas(bd, sesion)
            elif opcion == "8":
                mostrar(bd.pagos(sesion))
            elif opcion == "9":
                menu_liquidaciones(bd, sesion)
            elif opcion == "10":
                mostrar(bd.bitacora(sesion))
            elif opcion == "11":
                cancelar_reserva(bd, sesion)
            elif opcion != "12":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)
```

**Decisión y mejora con IA.** Reutilizar especialización y estructura de menú. Codex sitúa las acciones de consola en el módulo de interfaz y comprueba permisos de rol persistido aunque se invoque directamente la base de datos.

**Resultado real.** REF-06 correcto (permiso y menú). Pruebas 06, 07, 26 y 27. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-07 — Conexión SQLite

- Proyecto y archivo original: `pooecotech/base_de_datos/conexion.py`
- Símbolos: conectar, crear_tablas, guardar_datos
- Procedencia: Evaluación previa; atribución personal exacta pendiente.
- SHA-256: `88a74f12513ff0fa01587d8542548bfb238102bc28935a781cfcce6c99f847a0`

### Fragmento original

Líneas 10–13

```python
def conectar():
    conexion = sqlite3.connect(RUTA_BD) #abre la coneccion
    conexion.execute("PRAGMA foreign_keys = ON")# habilita las claves foraneas para que se cumplan las relaciones entre tablas
    return conexion #devuelve la conexion para que se pueda usar en otras funciones
```

Líneas 17–33

```python
def crear_tablas(): #metodo para crear las tablas de la base de datos, si no existen
    conexion = conectar()#abre la coneccin
    cursor = conexion.cursor()# crea un cursor para trabajar con intrucciones sql (envia las ordenes a la base de datos y recibe los resultados)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS empleados (
            id_persona INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            direccion TEXT NOT NULL,
            telefono TEXT NOT NULL,
            email TEXT NOT NULL,
            fecha_contrato TEXT NOT NULL,
            cargo TEXT NOT NULL,
            sueldo REAL NOT NULL
        )
    """)

```

Líneas 102–118

```python
def guardar_datos(empleados, departamentos, proyectos, registros):
    conexion = conectar()

    try:
        with conexion:
            # Eliminamos primero los datos relacionados
            conexion.execute("DELETE FROM registros_tiempo")
            conexion.execute("DELETE FROM proyecto_empleados")
            conexion.execute("DELETE FROM departamento_empleados")
            conexion.execute("DELETE FROM departamentos")
            conexion.execute("DELETE FROM proyectos")
            conexion.execute("DELETE FROM empleados")

            # Identificadores de los objetos
            ids_empleados = {}
            ids_proyectos = {}

```

Líneas 6–6

```python
RUTA_BD = Path(__file__).resolve().parent / "ecotech.db" #indica donde se encuentra la base de datos y la crea si no existe, en este caso se encuentra en la misma carpeta que el archivo conexion.py
```

Líneas 91–92

```python
conexion.commit() # confirma los cambio s
conexion.close() # cierra la conexion con la base de datos
```

Líneas 124–133

```python
    INSERT INTO empleados VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (
    numero,
    empleado._nombre,
    empleado._direccion,
    empleado._telefono,
    empleado._email,
    empleado._fecha_de_contrato.isoformat(),
    empleado._rol_o_cargo,
    empleado._sueldo
```

### Fragmento adaptado por Codex

Archivo final: [`base_datos.py`](../base_datos.py)

Líneas 216–236

```python
def __init__(self, ruta: Path = RUTA_BD, ruta_clave: Path | None = None) -> None:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    self._conexion = sqlite3.connect(ruta, timeout=5, isolation_level=None)
    try:
        self._conexion.row_factory = sqlite3.Row
        # Reutilización pooecotech/conexion.py: las claves foráneas protegen las relaciones.
        self._conexion.execute("PRAGMA foreign_keys = ON")
        self._conexion.executescript(ESQUEMA)
        # IA: una clave externa persistente, nunca se genera otra si existen folios.
        ruta_clave = ruta_clave or Path(os.environ.get("VIAJES_ARCHIVO_CLAVE", RUTA_CLAVE))
        with self._transaccion():
            folio_existente = self._conexion.execute("SELECT folio FROM documentos LIMIT 1").fetchone()
            self._fernet = cargar_fernet(ruta_clave, folio_existente is not None)
            # Antes de aceptar escrituras, comprueba que la clave abre un folio existente.
            if folio_existente:
                descifrar_folio(folio_existente["folio"], self._fernet)
    except BaseException:
        self._conexion.close()
        raise
    self._sesiones = {}
```

Líneas 243–252

```python
def _transaccion(self):
    # IA y EVA3: BEGIN IMMEDIATE obtiene el turno de escritura antes de leer cupos.
    # commit confirma todos los cambios; rollback revierte incluso si falla el último paso.
    self._conexion.execute("BEGIN IMMEDIATE")
    try:
        yield
        self._conexion.commit()
    except BaseException:
        self._conexion.rollback()
        raise
```

Líneas 377–399

```python
def guardar_destino(self, sesion: str, nombre: str, pais: str, ciudad: str,
                    descripcion: str, costo: int, disponible: bool,
                    destino_id: int | None = None) -> int:
    destino = Destino(destino_id, nombre, pais, ciudad, descripcion, costo, disponible)
    datos = (destino.nombre, destino.pais, destino.ciudad, destino.descripcion,
             destino.costo_base, destino.disponible)
    with self._transaccion():
        actor = self.identidad(sesion, ADMIN)
        if destino.id is None:
            cursor = self._conexion.execute(
                """INSERT INTO destinos(nombre, pais, ciudad, descripcion, costo_base, disponible)
                   VALUES (?, ?, ?, ?, ?, ?)""", datos,
            )
            destino.id = cursor.lastrowid
        else:
            cursor = self._conexion.execute(
                """UPDATE destinos SET nombre=?, pais=?, ciudad=?, descripcion=?,
                   costo_base=?, disponible=? WHERE id=?""", (*datos, destino.id),
            )
            if not cursor.rowcount:
                raise ValueError("Destino inexistente.")
        self._auditar(actor.id, "guardar_destino", destino.id)
        return destino.id
```

**Decisión y mejora con IA.** Reutilizar pathlib, sqlite3.connect, FK, tablas si faltan, consultas con parámetros y commit. Codex conserva registros y evita la eliminación masiva del método anterior; integra rollback, índices y bloqueo de escritura.

**Resultado real.** REF-07 correcto usando SQLite temporal; pruebas 09–10, 23–25. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## REF-08 — Fernet previo

- Proyecto y archivo original: `EVA4ViajesAventura/Viajes_Aventura/security.py`
- Símbolos: _fernet, cifrar_folio y descifrar_folio
- Procedencia: Código anterior de EVA4 desarrollado con apoyo de IA, según evidencias_uso_ia.md del proyecto original.
- SHA-256: `e3f8917cf694594a9b85df5b87dbe7a2ecdfed0909d6b24b2e221c797165112e`

### Fragmento original

Líneas 79–84

```python
def _fernet() -> Fernet:
    clave = os.environ.get(CLAVE_FOLIOS, "")
    try:
        return Fernet(clave.encode("ascii"))
    except (UnicodeError, ValueError) as error:
        raise ValueError(f"Configura una clave Fernet válida en {CLAVE_FOLIOS}.") from error
```

Líneas 87–91

```python
def cifrar_folio(folio: str) -> bytes:
    folio = folio.strip()
    if not 1 <= len(folio) <= 120:
        raise ValueError("El folio debe tener entre 1 y 120 caracteres.")
    return _fernet().encrypt(folio.encode("utf-8"))
```

Líneas 94–98

```python
def descifrar_folio(token: bytes) -> str:
    try:
        return _fernet().decrypt(token).decode("utf-8")
    except InvalidToken as error:
        raise ValueError("El folio no se pudo autenticar con la clave configurada.") from error
```

### Fragmento adaptado por Codex

Archivo final: [`seguridad.py`](../seguridad.py)

Líneas 80–102

```python
def cargar_fernet(ruta: Path, hay_folios: bool) -> Fernet:
    """IA: crear una clave fuera del repositorio y volver a usarla al abrir SQLite."""
    ruta = Path(ruta).expanduser()
    ruta.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not ruta.exists():
        if hay_folios:
            raise ValueError("Falta la clave Fernet. Recupera la copia original de la clave.")
        try:
            # O_EXCL impide sobrescribir una clave creada por otra ejecución.
            descriptor = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(descriptor, "wb") as archivo:
                archivo.write(Fernet.generate_key())
                archivo.flush()
                os.fsync(archivo.fileno())
    if os.name == "posix" and ruta.stat().st_mode & 0o077:
        raise PermissionError("La clave Fernet debe ser accesible solo por su propietario (chmod 600).")
    try:
        return Fernet(ruta.read_bytes().strip())
    except ValueError as error:
        raise ValueError("La clave Fernet guardada no es válida. Recupera su copia original.") from error
```

Líneas 105–110

```python
def cifrar_folio(folio: str, fernet: Fernet) -> bytes:
    """Reutilización de security.py (EVA4 con IA): Fernet cifra datos recuperables."""
    folio = folio.strip()
    if not 1 <= len(folio) <= 120:
        raise ValueError("El folio debe tener entre 1 y 120 caracteres.")
    return fernet.encrypt(folio.encode("utf-8"))
```

Líneas 113–118

```python
def descifrar_folio(token: bytes, fernet: Fernet) -> str:
    """Comprueba integridad con la clave y recupera los bytes originales."""
    try:
        return fernet.decrypt(token).decode("utf-8")
    except InvalidToken as error:
        raise ValueError("El folio no se pudo autenticar con la clave configurada.") from error
```

**Decisión y mejora con IA.** Reutilizar Fernet, UTF-8, encrypt/decrypt y manejo de InvalidToken. Codex automatiza la creación y conservación de una clave privada externa, comprueba existencia de folios y verifica una clave antes de escribir nuevos documentos.

**Resultado real.** REF-08 original correcto con clave temporal. Pruebas 22, 28, 29 y reinicio real. Consulta [RESULTADOS_PRUEBAS.md](RESULTADOS_PRUEBAS.md).

## Base reutilizada de EVA4

Las clases de destinos, servicios, paquetes, reservas, pagos, documentos y liquidaciones, el esquema SQL y los controles transaccionales proceden de Viajes_Aventura (desarrollada con IA). Los bucles de menú explícitos y la presentación proceden también de Viajes_Aventura_Portable (adaptación previa de Codex). Su código se revisó y conservó únicamente para cubrir el dominio obligatorio. No se atribuye al estudiante la implementación anterior completa.
