"""Persistencia SQLite y operaciones de negocio con autorización."""

import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from secrets import token_urlsafe

from clases import (
    CANCELADA, CONFIRMADA, LISTA, PENDIENTE, Administrador, AgenteVentas,
    Alojamiento, Cliente, Destino, Documento, LiquidacionSueldo, Pago,
    PaqueteTuristico, Pasajero, Proveedor, Reserva, ServicioTuristico,
    TourAventura, Usuario, Vuelo, entero, texto,
)
from seguridad import (
    ADMIN, AGENTE, CLIENTE, RUTA_CLAVE, cargar_fernet, cifrar_folio, descifrar_folio, exigir_rol,
    generar_hash, validar_correo, validar_registro, verificar_contrasena,
)

# Reutilización pooecotech/conexion.py y EVA3: Path ubica SQLite junto al programa.
RUTA_DATOS = Path(__file__).resolve().parent / "datos"
RUTA_BD = RUTA_DATOS / "viajes_aventura.db"
CLASES_SERVICIO = {"Vuelo": Vuelo, "Alojamiento": Alojamiento, "TourAventura": TourAventura}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    usuario TEXT NOT NULL UNIQUE COLLATE NOCASE,
    correo TEXT NOT NULL,
    huella BLOB NOT NULL CHECK(typeof(huella) = 'blob'),
    rol TEXT NOT NULL CHECK(rol IN ('Administrador','Agente de ventas','Cliente')),
    sueldo_base INTEGER NOT NULL DEFAULT 0 CHECK(sueldo_base >= 0),
    tasa INTEGER NOT NULL DEFAULT 0 CHECK(tasa BETWEEN 0 AND 100)
);
CREATE TABLE IF NOT EXISTS destinos (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL COLLATE NOCASE,
    pais TEXT NOT NULL COLLATE NOCASE,
    ciudad TEXT NOT NULL COLLATE NOCASE,
    descripcion TEXT NOT NULL,
    costo_base INTEGER NOT NULL CHECK(costo_base >= 0),
    disponible INTEGER NOT NULL CHECK(disponible IN (0,1)),
    UNIQUE(nombre, pais, ciudad)
);
CREATE TABLE IF NOT EXISTS proveedores (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE COLLATE NOCASE,
    tipo TEXT NOT NULL CHECK(tipo IN ('Aerolínea','Hotel','Operador turístico','Transporte')),
    correo TEXT NOT NULL,
    telefono TEXT NOT NULL,
    saldo INTEGER NOT NULL DEFAULT 0 CHECK(saldo >= 0)
);
CREATE TABLE IF NOT EXISTS servicios (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK(tipo IN ('Vuelo','Alojamiento','TourAventura')),
    proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
    destino_id INTEGER NOT NULL REFERENCES destinos(id),
    tarifa INTEGER NOT NULL CHECK(tarifa >= 0),
    adicional INTEGER NOT NULL CHECK(adicional >= 0),
    activo INTEGER NOT NULL CHECK(activo IN (0,1)),
    CHECK(tipo <> 'Alojamiento' OR adicional BETWEEN 1 AND 365)
);
CREATE TABLE IF NOT EXISTS paquetes (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    salida TEXT NOT NULL,
    regreso TEXT NOT NULL CHECK(regreso >= salida),
    cupos INTEGER NOT NULL CHECK(cupos BETWEEN 1 AND 10000),
    ganancia INTEGER NOT NULL CHECK(ganancia BETWEEN 0 AND 1000),
    costo INTEGER NOT NULL CHECK(costo >= 0),
    precio INTEGER NOT NULL CHECK(precio > 0),
    activo INTEGER NOT NULL CHECK(activo IN (0,1))
);
CREATE TABLE IF NOT EXISTS paquete_destinos (
    paquete_id INTEGER NOT NULL REFERENCES paquetes(id) ON DELETE CASCADE,
    destino_id INTEGER NOT NULL REFERENCES destinos(id),
    costo INTEGER NOT NULL CHECK(costo >= 0),
    PRIMARY KEY(paquete_id, destino_id)
);
CREATE TABLE IF NOT EXISTS paquete_servicios (
    paquete_id INTEGER NOT NULL REFERENCES paquetes(id) ON DELETE CASCADE,
    servicio_id INTEGER NOT NULL REFERENCES servicios(id),
    proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
    destino_id INTEGER NOT NULL REFERENCES destinos(id),
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL,
    tarifa INTEGER NOT NULL CHECK(tarifa >= 0),
    adicional INTEGER NOT NULL CHECK(adicional >= 0),
    costo INTEGER NOT NULL CHECK(costo >= 0),
    PRIMARY KEY(paquete_id, servicio_id)
);
CREATE TABLE IF NOT EXISTS paquete_documentos (
    paquete_id INTEGER NOT NULL REFERENCES paquetes(id) ON DELETE CASCADE,
    tipo TEXT NOT NULL CHECK(tipo IN
        ('Carnet de identidad','Pasaporte','Licencia de conducir','Pasaje')),
    PRIMARY KEY(paquete_id, tipo)
);
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES usuarios(id),
    paquete_id INTEGER NOT NULL REFERENCES paquetes(id),
    agente_id INTEGER NOT NULL REFERENCES usuarios(id),
    nombre_paquete TEXT NOT NULL,
    cantidad INTEGER NOT NULL CHECK(cantidad BETWEEN 1 AND 10000),
    fecha TEXT NOT NULL,
    salida TEXT NOT NULL,
    regreso TEXT NOT NULL CHECK(regreso >= salida),
    precio_unitario INTEGER NOT NULL CHECK(precio_unitario > 0),
    costo_unitario INTEGER NOT NULL CHECK(costo_unitario >= 0),
    precio_total INTEGER NOT NULL CHECK(precio_total = precio_unitario * cantidad),
    pagado INTEGER NOT NULL DEFAULT 0 CHECK(pagado BETWEEN 0 AND precio_total),
    estado TEXT NOT NULL DEFAULT 'Pendiente' CHECK(estado IN
        ('Pendiente','Confirmada','Lista para viajar','Cancelada')),
    CHECK((estado IN ('Confirmada','Lista para viajar') AND pagado = precio_total)
       OR (estado IN ('Pendiente','Cancelada') AND pagado < precio_total))
);
CREATE TABLE IF NOT EXISTS pasajeros (
    id INTEGER PRIMARY KEY,
    reserva_id INTEGER NOT NULL REFERENCES reservas(id),
    nombre TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pagos (
    id INTEGER PRIMARY KEY,
    reserva_id INTEGER NOT NULL REFERENCES reservas(id),
    agente_id INTEGER NOT NULL REFERENCES usuarios(id),
    fecha TEXT NOT NULL,
    monto INTEGER NOT NULL CHECK(monto > 0)
);
CREATE TABLE IF NOT EXISTS reserva_destinos (
    reserva_id INTEGER NOT NULL REFERENCES reservas(id),
    destino_id INTEGER NOT NULL REFERENCES destinos(id),
    nombre TEXT NOT NULL,
    costo INTEGER NOT NULL CHECK(costo >= 0),
    PRIMARY KEY(reserva_id, destino_id)
);
CREATE TABLE IF NOT EXISTS reserva_documentos (
    reserva_id INTEGER NOT NULL REFERENCES reservas(id),
    tipo TEXT NOT NULL CHECK(tipo IN
        ('Carnet de identidad','Pasaporte','Licencia de conducir','Pasaje')),
    PRIMARY KEY(reserva_id, tipo)
);
CREATE TABLE IF NOT EXISTS documentos (
    id INTEGER PRIMARY KEY,
    pasajero_id INTEGER NOT NULL REFERENCES pasajeros(id),
    tipo TEXT NOT NULL CHECK(tipo IN
        ('Carnet de identidad','Pasaporte','Licencia de conducir','Pasaje')),
    folio BLOB NOT NULL CHECK(typeof(folio) = 'blob'),
    vencimiento TEXT NOT NULL,
    inicio_vigencia TEXT,
    validado INTEGER NOT NULL DEFAULT 0 CHECK(validado IN (0,1)),
    agente_id INTEGER NOT NULL REFERENCES usuarios(id),
    CHECK(tipo <> 'Pasaje' OR
          (inicio_vigencia IS NOT NULL AND inicio_vigencia <= vencimiento)),
    UNIQUE(pasajero_id, tipo)
);
CREATE TABLE IF NOT EXISTS liquidaciones (
    id INTEGER PRIMARY KEY,
    agente_id INTEGER NOT NULL REFERENCES usuarios(id),
    periodo TEXT NOT NULL,
    sueldo_base INTEGER NOT NULL CHECK(sueldo_base >= 0),
    comisiones INTEGER NOT NULL CHECK(comisiones >= 0),
    total INTEGER NOT NULL CHECK(total = sueldo_base + comisiones),
    UNIQUE(agente_id, periodo)
);
CREATE TABLE IF NOT EXISTS comisiones (
    reserva_id INTEGER PRIMARY KEY REFERENCES reservas(id),
    agente_id INTEGER NOT NULL REFERENCES usuarios(id),
    fecha TEXT NOT NULL,
    monto INTEGER NOT NULL CHECK(monto >= 0),
    liquidacion_id INTEGER REFERENCES liquidaciones(id)
);
CREATE TABLE IF NOT EXISTS costos_reserva_proveedor (
    reserva_id INTEGER NOT NULL REFERENCES reservas(id),
    proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
    costo_unitario INTEGER NOT NULL CHECK(costo_unitario >= 0),
    PRIMARY KEY(reserva_id, proveedor_id)
);
CREATE TABLE IF NOT EXISTS deudas_proveedor (
    reserva_id INTEGER NOT NULL,
    proveedor_id INTEGER NOT NULL,
    monto INTEGER NOT NULL CHECK(monto > 0),
    PRIMARY KEY(reserva_id, proveedor_id),
    FOREIGN KEY(reserva_id, proveedor_id)
      REFERENCES costos_reserva_proveedor(reserva_id, proveedor_id)
);
CREATE TABLE IF NOT EXISTS pagos_proveedores (
    id INTEGER PRIMARY KEY,
    proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
    administrador_id INTEGER NOT NULL REFERENCES usuarios(id),
    fecha TEXT NOT NULL,
    monto INTEGER NOT NULL CHECK(monto > 0)
);
CREATE TABLE IF NOT EXISTS registro_operaciones (
    id INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario_id INTEGER REFERENCES usuarios(id),
    operacion TEXT NOT NULL,
    entidad_id INTEGER
);
CREATE INDEX IF NOT EXISTS ix_reserva_paquete_estado ON reservas(paquete_id, estado);
CREATE INDEX IF NOT EXISTS ix_reserva_cliente ON reservas(cliente_id, id);
CREATE INDEX IF NOT EXISTS ix_reserva_agente ON reservas(agente_id, id);
CREATE INDEX IF NOT EXISTS ix_pasajero_reserva ON pasajeros(reserva_id);
CREATE INDEX IF NOT EXISTS ix_pagos_reserva ON pagos(reserva_id);
CREATE INDEX IF NOT EXISTS ix_comision_periodo
    ON comisiones(agente_id, liquidacion_id, fecha);
"""


class BaseDatos:
    """Abre SQLite y coordina las operaciones autorizadas del negocio."""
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

    def cerrar(self) -> None:
        self._sesiones.clear()
        self._conexion.close()

    @contextmanager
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

    def _filas(self, consulta: str, parametros: tuple = ()) -> list:
        return self._conexion.execute(consulta, parametros).fetchall()

    def _una(self, consulta: str, parametros: tuple, mensaje: str) -> sqlite3.Row:
        fila = self._conexion.execute(consulta, parametros).fetchone()
        if fila is None:
            raise ValueError(mensaje)
        return fila

    def _auditar(self, usuario_id: int | None, operacion: str,
                 entidad_id: int | None = None) -> None:
        self._conexion.execute(
            "INSERT INTO registro_operaciones(usuario_id, operacion, entidad_id) VALUES (?, ?, ?)",
            (usuario_id, operacion, entidad_id),
        )

    def _persona(self, fila: sqlite3.Row) -> Administrador | AgenteVentas | Cliente:
        datos = (fila["id"], fila["nombre"], fila["usuario"], fila["correo"])
        if fila["rol"] == ADMIN:
            return Administrador(*datos)
        if fila["rol"] == AGENTE:
            acumuladas = self._conexion.execute(
                """SELECT COALESCE(SUM(monto), 0) FROM comisiones
                   WHERE agente_id = ? AND liquidacion_id IS NULL""", (fila["id"],),
            ).fetchone()[0]
            return AgenteVentas(*datos, fila["sueldo_base"], fila["tasa"], acumuladas)
        return Cliente(*datos)

    def identidad(self, sesion: str, *roles: str) -> Administrador | AgenteVentas | Cliente:
        usuario_id = self._sesiones.get(sesion)
        if usuario_id is None:
            raise PermissionError("Inicia sesión para continuar.")
        fila = self._una("SELECT * FROM usuarios WHERE id = ?", (usuario_id,), "Cuenta inexistente.")
        # El permiso se calcula con el rol persistido, no con el menú mostrado.
        persona = self._persona(fila)
        if roles and not persona.permiso_verificado(roles):
            raise PermissionError("Esta operación requiere otro rol.")
        return persona

    def requiere_administrador_inicial(self) -> bool:
        return self._conexion.execute(
            "SELECT 1 FROM usuarios WHERE rol = ?", (ADMIN,),
        ).fetchone() is None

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

    def crear_administrador_inicial(self, nombre: str, usuario: str, correo: str,
                                    clave: str, confirmacion: str) -> int:
        datos = validar_registro(nombre, usuario, correo)
        huella = generar_hash(clave, confirmacion)
        with self._transaccion():
            if not self.requiere_administrador_inicial():
                raise PermissionError("La configuración inicial ya está completa.")
            return self._crear_usuario(datos, huella, ADMIN, None)

    def registrar(self, nombre: str, usuario: str, correo: str, clave: str,
                  confirmacion: str, sesion: str | None = None, rol: str = CLIENTE,
                  sueldo: int = 0, tasa: int = 0) -> int:
        datos = validar_registro(nombre, usuario, correo)
        huella = generar_hash(clave, confirmacion)
        with self._transaccion():
            responsable = None
            if sesion is None:
                exigir_rol(rol, (CLIENTE,))
            else:
                persona = self.identidad(sesion, ADMIN, AGENTE)
                responsable = persona.id
                if persona.rol == ADMIN:
                    exigir_rol(rol, (AGENTE,))
                else:
                    exigir_rol(rol, (CLIENTE,))
            if rol == AGENTE:
                entero(sueldo, "Sueldo base")
                entero(tasa, "Comisión (%)", 0, 100)
            else:
                sueldo, tasa = 0, 0
            return self._crear_usuario(datos, huella, rol, responsable, sueldo, tasa)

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

    def cerrar_sesion(self, sesion: str) -> None:
        usuario_id = self._sesiones.pop(sesion, None)
        if usuario_id is not None:
            self._auditar(usuario_id, "cierre_sesion")

    def usuarios(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas("SELECT id, usuario, rol FROM usuarios ORDER BY id")

    def bitacora(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas("SELECT * FROM registro_operaciones ORDER BY id DESC")

    # CRUD: INSERT crea, UPDATE modifica, SELECT consulta y DELETE elimina sin dependencias.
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

    def destinos(self, sesion: str, buscar: str = "", destino_id: int | None = None) -> list:
        actor = self.identidad(sesion, ADMIN, AGENTE, CLIENTE)
        return self._filas(
            """SELECT * FROM destinos WHERE (? IS NULL OR id = ?)
               AND instr(lower(nombre), lower(?)) > 0
               AND (disponible = 1 OR ? = ?) ORDER BY nombre""",
            (destino_id, destino_id, buscar.strip(), actor.rol, ADMIN),
        )

    def eliminar_destino(self, sesion: str, destino_id: int) -> None:
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            try:
                cursor = self._conexion.execute("DELETE FROM destinos WHERE id = ?", (destino_id,))
            except sqlite3.IntegrityError as error:
                raise ValueError("Destino asociado a un paquete, reserva o servicio. Puedes desactivarlo.") from error
            if not cursor.rowcount:
                raise ValueError("Destino inexistente.")
            self._auditar(actor.id, "eliminar_destino", destino_id)

    def guardar_proveedor(self, sesion: str, nombre: str, tipo: str, correo: str,
                          telefono: str, proveedor_id: int | None = None) -> int:
        proveedor = Proveedor(proveedor_id, nombre, tipo, validar_correo(correo), telefono)
        datos = (proveedor.nombre, proveedor.tipo, proveedor.correo, proveedor.telefono)
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            if proveedor.id is None:
                cursor = self._conexion.execute(
                    "INSERT INTO proveedores(nombre,tipo,correo,telefono) VALUES (?, ?, ?, ?)", datos,
                )
                proveedor.id = cursor.lastrowid
            else:
                cursor = self._conexion.execute(
                    "UPDATE proveedores SET nombre=?, tipo=?, correo=?, telefono=? WHERE id=?",
                    (*datos, proveedor.id),
                )
                if not cursor.rowcount:
                    raise ValueError("Proveedor inexistente.")
            self._auditar(actor.id, "guardar_proveedor", proveedor.id)
            return proveedor.id

    def proveedores(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas("SELECT * FROM proveedores ORDER BY nombre")

    def pagar_proveedor(self, sesion: str, proveedor_id: int, monto: int) -> int:
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            fila = self._una("SELECT * FROM proveedores WHERE id=?", (proveedor_id,),
                             "Proveedor inexistente.")
            proveedor = Proveedor(*tuple(fila))
            if proveedor.saldo == 0:
                raise ValueError("El proveedor no tiene deuda pendiente.")
            saldo = proveedor.saldo_despues_de_pago(monto)
            self._conexion.execute("UPDATE proveedores SET saldo=? WHERE id=?", (saldo, proveedor.id))
            pago = self._conexion.execute(
                """INSERT INTO pagos_proveedores(proveedor_id, administrador_id, fecha, monto)
                   VALUES (?, ?, ?, ?)""", (proveedor.id, actor.id, date.today().isoformat(), monto),
            )
            self._auditar(actor.id, "pago_proveedor", pago.lastrowid)
            return saldo

    def historial_proveedores(self, sesion: str, proveedor_id: int | None = None) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas(
            "SELECT * FROM pagos_proveedores WHERE (? IS NULL OR proveedor_id=?) ORDER BY id DESC",
            (proveedor_id, proveedor_id),
        )

    def deudas_proveedores(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas(
            """SELECT d.reserva_id, p.nombre AS proveedor, d.monto
               FROM deudas_proveedor d JOIN proveedores p ON p.id=d.proveedor_id
               ORDER BY d.reserva_id, p.nombre""",
        )

    def _servicio(self, fila: sqlite3.Row) -> ServicioTuristico:
        return CLASES_SERVICIO[fila["tipo"]](
            fila["id"], fila["nombre"], fila["proveedor_id"], fila["destino_id"],
            fila["tarifa"], fila["adicional"], bool(fila["activo"]),
        )

    def guardar_servicio(self, sesion: str, tipo: str, nombre: str, proveedor_id: int,
                         destino_id: int, tarifa: int, adicional: int, activo: bool,
                         servicio_id: int | None = None) -> int:
        clase = CLASES_SERVICIO.get(tipo)
        if clase is None:
            raise ValueError("Tipo de servicio desconocido.")
        servicio = clase(servicio_id, nombre, proveedor_id, destino_id, tarifa, adicional, activo)
        servicio.calcular_precio()
        datos = (servicio.nombre, servicio.tipo, servicio.proveedor_id, servicio.destino_id,
                 servicio.tarifa, servicio.adicional, servicio.activo)
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            self._una("SELECT id FROM proveedores WHERE id=?", (proveedor_id,), "Proveedor inexistente.")
            self._una("SELECT id FROM destinos WHERE id=?", (destino_id,), "Destino inexistente.")
            if servicio.id is None:
                cursor = self._conexion.execute(
                    """INSERT INTO servicios(nombre,tipo,proveedor_id,destino_id,tarifa,adicional,activo)
                       VALUES (?,?,?,?,?,?,?)""", datos,
                )
                servicio.id = cursor.lastrowid
            else:
                cursor = self._conexion.execute(
                    """UPDATE servicios SET nombre=?, tipo=?, proveedor_id=?, destino_id=?,
                       tarifa=?, adicional=?, activo=? WHERE id=?""", (*datos, servicio.id),
                )
                if not cursor.rowcount:
                    raise ValueError("Servicio inexistente.")
            self._auditar(actor.id, "guardar_servicio", servicio.id)
            return servicio.id

    def servicios(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return [
            dict(fila, costo=self._servicio(fila).calcular_precio())
            for fila in self._filas("SELECT * FROM servicios ORDER BY id")
        ]

    def _ocupacion(self, paquete_id: int) -> tuple[int, int]:
        fila = self._conexion.execute(
            """SELECT COALESCE(SUM(CASE WHEN estado=? THEN cantidad ELSE 0 END), 0),
                      COALESCE(SUM(CASE WHEN estado IN (?,?) THEN cantidad ELSE 0 END), 0)
               FROM reservas WHERE paquete_id=? AND estado IN (?,?,?)""",
            (PENDIENTE, CONFIRMADA, LISTA, paquete_id, PENDIENTE, CONFIRMADA, LISTA),
        ).fetchone()
        return tuple(fila)

    # Persiste la composición y sus costos contratados en una única transacción.
    def guardar_paquete(self, sesion: str, nombre: str, descripcion: str,
                        destinos_ids: list[int], servicios_ids: list[int], salida: date,
                        regreso: date, cupos: int, ganancia: int, documentos: list[str],
                        activo: bool = True, paquete_id: int | None = None) -> int:
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            destinos = []
            for destino_id in dict.fromkeys(destinos_ids):
                fila = self._una("SELECT * FROM destinos WHERE id=? AND disponible=1",
                                 (destino_id,), "El destino no existe o está desactivado.")
                destinos.append(Destino(*tuple(fila)))
            servicios = []
            for servicio_id in dict.fromkeys(servicios_ids):
                fila = self._una("SELECT * FROM servicios WHERE id=? AND activo=1",
                                 (servicio_id,), "El servicio no existe o está desactivado.")
                if fila["destino_id"] not in destinos_ids:
                    raise ValueError("Cada servicio debe pertenecer a un destino del paquete.")
                servicios.append(self._servicio(fila))
            paquete = PaqueteTuristico(paquete_id, nombre, descripcion, destinos, servicios,
                                       salida, regreso, cupos, ganancia, documentos, activo)
            datos = (paquete.nombre, paquete.descripcion, salida.isoformat(),
                     regreso.isoformat(), paquete.cupos, paquete.ganancia,
                     paquete.calcular_costo(), paquete.calcular_precio(), paquete.activo)
            if paquete.id is None:
                cursor = self._conexion.execute(
                    """INSERT INTO paquetes(nombre,descripcion,salida,regreso,cupos,ganancia,costo,precio,activo)
                       VALUES (?,?,?,?,?,?,?,?,?)""", datos,
                )
                paquete.id = cursor.lastrowid
            else:
                anterior = self._una("SELECT * FROM paquetes WHERE id=?", (paquete.id,),
                                     "Paquete inexistente.")
                bloqueados, vendidos = self._ocupacion(paquete.id)
                if cupos < bloqueados + vendidos:
                    raise ValueError("La capacidad no puede quedar bajo los cupos ocupados.")
                if bloqueados + vendidos and (
                    datos[2] != anterior["salida"] or datos[3] != anterior["regreso"]
                ):
                    raise ValueError("Las fechas quedan fijas mientras existan reservas activas.")
                self._conexion.execute(
                    """UPDATE paquetes SET nombre=?,descripcion=?,salida=?,regreso=?,cupos=?,
                       ganancia=?,costo=?,precio=?,activo=? WHERE id=?""", (*datos, paquete.id),
                )
                self._conexion.execute("DELETE FROM paquete_destinos WHERE paquete_id=?", (paquete.id,))
                self._conexion.execute("DELETE FROM paquete_servicios WHERE paquete_id=?", (paquete.id,))
                self._conexion.execute("DELETE FROM paquete_documentos WHERE paquete_id=?", (paquete.id,))
            self._conexion.executemany(
                "INSERT INTO paquete_destinos VALUES (?,?,?)",
                [(paquete.id, destino.id, destino.costo_base) for destino in paquete.destinos],
            )
            self._conexion.executemany(
                "INSERT INTO paquete_servicios VALUES (?,?,?,?,?,?,?,?,?)",
                [(paquete.id, c.servicio_id, c.proveedor_id, c.destino_id, c.nombre,
                  c.tipo, c.tarifa, c.adicional, c.calcular_precio()) for c in paquete.componentes],
            )
            self._conexion.executemany(
                "INSERT INTO paquete_documentos VALUES (?,?)",
                [(paquete.id, tipo) for tipo in paquete.documentos],
            )
            self._auditar(actor.id, "guardar_paquete", paquete.id)
            return paquete.id

    def eliminar_paquete(self, sesion: str, paquete_id: int) -> str:
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            self._una("SELECT id FROM paquetes WHERE id=?", (paquete_id,), "Paquete inexistente.")
            historial = self._conexion.execute(
                "SELECT 1 FROM reservas WHERE paquete_id=? LIMIT 1", (paquete_id,),
            ).fetchone()
            if historial:
                self._conexion.execute("UPDATE paquetes SET activo=0 WHERE id=?", (paquete_id,))
                accion = "desactivar_paquete"
            else:
                self._conexion.execute("DELETE FROM paquetes WHERE id=?", (paquete_id,))
                accion = "eliminar_paquete"
            self._auditar(actor.id, accion, paquete_id)
            return accion

    def paquetes(self, sesion: str, paquete_id: int | None = None) -> list:
        actor = self.identidad(sesion, ADMIN, AGENTE, CLIENTE)
        resultados = self._paquetes(actor.rol, paquete_id)
        if actor.rol != ADMIN:
            for paquete in resultados:
                for campo in ("costo", "ganancia", "bloqueados", "vendidos"):
                    paquete.pop(campo)
                paquete["destinos"] = [{"nombre": d["nombre"]} for d in paquete["destinos"]]
                paquete["servicios"] = [{"nombre": s["nombre"]} for s in paquete["servicios"]]
        return resultados

    def _paquetes(self, rol: str, paquete_id: int | None) -> list:
        filas = self._filas(
            """SELECT p.*, NOT EXISTS (
                   SELECT 1 FROM paquete_destinos pd JOIN destinos d ON d.id=pd.destino_id
                   WHERE pd.paquete_id=p.id AND d.disponible=0
               ) AS destinos_disponibles FROM paquetes p
               WHERE (? IS NULL OR p.id=?) AND (p.activo=1 OR ?=?) ORDER BY p.salida,p.id""",
            (paquete_id, paquete_id, rol, ADMIN),
        )
        resultados = []
        hoy = date.today()
        for fila in filas:
            bloqueados, vendidos = self._ocupacion(fila["id"])
            disponibles = fila["cupos"] - bloqueados - vendidos
            vendible = bool(fila["activo"] and fila["destinos_disponibles"]
                            and date.fromisoformat(fila["salida"]) >= hoy and disponibles > 0)
            itinerario = self._filas(
                """SELECT d.id,d.nombre,pd.costo FROM paquete_destinos pd
                   JOIN destinos d ON d.id=pd.destino_id WHERE pd.paquete_id=? ORDER BY d.id""",
                (fila["id"],),
            )
            componentes = self._filas(
                "SELECT * FROM paquete_servicios WHERE paquete_id=? ORDER BY servicio_id",
                (fila["id"],),
            )
            documentos = self._filas(
                "SELECT tipo FROM paquete_documentos WHERE paquete_id=? ORDER BY tipo", (fila["id"],),
            )
            resultados.append(dict(
                fila, bloqueados=bloqueados, vendidos=vendidos, disponibles=disponibles,
                vendible=vendible, destinos=[dict(d) for d in itinerario],
                servicios=[dict(s) for s in componentes], documentos=[d["tipo"] for d in documentos],
            ))
        return resultados

    # Bloquea cupos y guarda el historial de precios y destinos.
    def crear_reserva(self, sesion: str, paquete_id: int, nombres: list[str],
                      precio_cotizado: int, cliente_id: int | None = None) -> int:
        pasajeros = [Pasajero(nombre) for nombre in nombres]
        with self._transaccion():
            actor = self.identidad(sesion, AGENTE, CLIENTE)
            if actor.rol == CLIENTE:
                if cliente_id not in (None, actor.id):
                    raise PermissionError("Solo puedes reservar para tu cuenta.")
                cliente_id = actor.id
                agente = self._conexion.execute(
                    # IA: asignación determinista al primer agente registrado.
                    "SELECT id FROM usuarios WHERE rol=? ORDER BY id LIMIT 1",
                    (AGENTE,),
                ).fetchone()
                if agente is None:
                    raise ValueError("La agencia aún no tiene un agente para atender la solicitud.")
                agente_id = agente["id"]
            else:
                self._una("SELECT id FROM usuarios WHERE id=? AND rol=?", (cliente_id, CLIENTE),
                          "El cliente indicado no existe.")
                agente_id = actor.id
            opciones = self._paquetes(actor.rol, paquete_id)
            if not opciones or not opciones[0]["vendible"]:
                raise ValueError("El paquete no está disponible para reservar.")
            paquete = opciones[0]
            if precio_cotizado != paquete["precio"]:
                raise ValueError("El precio cambió. Consulta la cotización vigente.")
            if len(pasajeros) > paquete["disponibles"]:
                raise ValueError("No hay cupos suficientes para todos los pasajeros.")
            reserva = Reserva(None, cliente_id, paquete_id, agente_id, pasajeros, date.today(),
                              paquete["precio"])
            cursor = self._conexion.execute(
                """INSERT INTO reservas(cliente_id,paquete_id,agente_id,nombre_paquete,cantidad,
                   fecha,salida,regreso,precio_unitario,costo_unitario,precio_total)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (reserva.cliente_id, reserva.paquete_id, reserva.agente_id, paquete["nombre"],
                 len(reserva.pasajeros), reserva.fecha.isoformat(), paquete["salida"], paquete["regreso"],
                 paquete["precio"], paquete["costo"], reserva.precio_total),
            )
            reserva.id = cursor.lastrowid
            self._conexion.executemany(
                "INSERT INTO pasajeros(reserva_id,nombre) VALUES (?,?)",
                [(reserva.id, pasajero.nombre) for pasajero in reserva.pasajeros],
            )
            self._conexion.execute(
                """INSERT INTO costos_reserva_proveedor(reserva_id,proveedor_id,costo_unitario)
                   SELECT ?, proveedor_id, SUM(costo) FROM paquete_servicios
                   WHERE paquete_id=? GROUP BY proveedor_id""", (reserva.id, paquete_id),
            )
            self._conexion.execute(
                """INSERT INTO reserva_destinos(reserva_id,destino_id,nombre,costo)
                   SELECT ?,pd.destino_id,d.nombre,pd.costo FROM paquete_destinos pd
                   JOIN destinos d ON d.id=pd.destino_id WHERE pd.paquete_id=?""",
                (reserva.id, paquete_id),
            )
            self._conexion.execute(
                """INSERT INTO reserva_documentos(reserva_id,tipo)
                   SELECT ?,tipo FROM paquete_documentos WHERE paquete_id=?""", (reserva.id, paquete_id),
            )
            self._auditar(actor.id, "crear_reserva", reserva.id)
            return reserva.id

    def _alcance_reserva(self, fila: sqlite3.Row, actor: Administrador | AgenteVentas | Cliente) -> None:
        if actor.rol == CLIENTE and fila["cliente_id"] != actor.id:
            raise PermissionError("Solo puedes ver o cancelar tus propias reservas.")
        if actor.rol == AGENTE and fila["agente_id"] != actor.id:
            raise PermissionError("La reserva pertenece a otro agente.")

    def _fila_reserva(self, reserva_id: int, actor: Administrador | AgenteVentas | Cliente) -> sqlite3.Row:
        fila = self._una("SELECT * FROM reservas WHERE id=?", (reserva_id,), "Reserva inexistente.")
        self._alcance_reserva(fila, actor)
        return fila

    def reservas(self, sesion: str) -> list:
        actor = self.identidad(sesion, ADMIN, AGENTE, CLIENTE)
        return self._filas(
            """SELECT id,cliente_id,paquete_id,agente_id,nombre_paquete,cantidad,fecha,salida,
                      regreso,precio_unitario,precio_total,pagado,estado,precio_total-pagado AS saldo
               FROM reservas
               WHERE ?=? OR (?=? AND cliente_id=?) OR (?=? AND agente_id=?) ORDER BY id DESC""",
            (actor.rol, ADMIN, actor.rol, CLIENTE, actor.id, actor.rol, AGENTE, actor.id),
        )

    def _pasajeros(self, reserva_id: int) -> list[Pasajero]:
        return [
            Pasajero(f["nombre"], f["id"])
            for f in self._filas("SELECT id,nombre FROM pasajeros WHERE reserva_id=?", (reserva_id,))
        ]

    def detalle_reserva(self, sesion: str, reserva_id: int) -> dict:
        actor = self.identidad(sesion, ADMIN, AGENTE, CLIENTE)
        fila = self._fila_reserva(reserva_id, actor)
        pagos = self._filas(
            "SELECT id,fecha,monto FROM pagos WHERE reserva_id=? ORDER BY id", (reserva_id,),
        )
        exigidos = self._filas(
            "SELECT tipo FROM reserva_documentos WHERE reserva_id=? ORDER BY tipo", (reserva_id,),
        )
        itinerario = self._filas(
            "SELECT nombre FROM reserva_destinos WHERE reserva_id=? ORDER BY destino_id",
            (reserva_id,),
        )
        detalle = dict(
            fila, saldo=fila["precio_total"] - fila["pagado"], pagos=[dict(p) for p in pagos],
            exigidos=[d["tipo"] for d in exigidos], destinos=[d["nombre"] for d in itinerario],
        )
        if actor.rol == ADMIN:
            # Integra el margen en el detalle existente de la venta confirmada.
            comision = self._conexion.execute("SELECT monto FROM comisiones WHERE reserva_id=?", (reserva_id,)).fetchone()
            if comision is not None:
                detalle["margen_estimado"] = fila["precio_total"] - fila["costo_unitario"] * fila["cantidad"] - comision["monto"]
        else:
            detalle.pop("costo_unitario")
        if actor.rol in (ADMIN, AGENTE):
            detalle["pasajeros"] = [
                {"id": pasajero.id, "nombre": pasajero.nombre}
                for pasajero in self._pasajeros(reserva_id)
            ]
        return detalle

    def cancelar_reserva(self, sesion: str, reserva_id: int) -> None:
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN, AGENTE, CLIENTE)
            fila = self._fila_reserva(reserva_id, actor)
            if fila["estado"] != PENDIENTE:
                raise ValueError("Solo se puede cancelar una reserva pendiente.")
            self._conexion.execute("UPDATE reservas SET estado=? WHERE id=?", (CANCELADA, reserva_id))
            self._auditar(actor.id, "cancelar_reserva", reserva_id)

    # Unifica abono y saldo completo; al confirmar también genera deuda y comisión.
    def registrar_pago(self, sesion: str, reserva_id: int, monto: int | None = None) -> str:
        with self._transaccion():
            agente = self.identidad(sesion, AGENTE)
            fila = self._fila_reserva(reserva_id, agente)
            reserva = Reserva(fila["id"], fila["cliente_id"], fila["paquete_id"], fila["agente_id"],
                              self._pasajeros(reserva_id), date.fromisoformat(fila["fecha"]),
                              fila["precio_unitario"], fila["pagado"], fila["estado"])
            pago = Pago(reserva.saldo if monto is None else monto, agente.id, date.today())
            estado = reserva.estado_despues_de_pago(pago)
            cursor = self._conexion.execute(
                "INSERT INTO pagos(reserva_id,agente_id,fecha,monto) VALUES (?,?,?,?)",
                (reserva_id, pago.agente_id, pago.fecha.isoformat(), pago.monto),
            )
            self._conexion.execute(
                "UPDATE reservas SET pagado=pagado+?,estado=? WHERE id=?",
                (pago.monto, estado, reserva_id),
            )
            if estado == CONFIRMADA:
                self._confirmar_reserva(reserva, agente, pago.fecha)
            self._auditar(agente.id, "registrar_pago", cursor.lastrowid)
            return estado

    def _confirmar_reserva(self, reserva: Reserva, agente: AgenteVentas, fecha: date) -> None:
        # Al cambiar el estado, la misma cantidad pasa de bloqueada a vendida.
        costos = self._filas(
            "SELECT * FROM costos_reserva_proveedor WHERE reserva_id=?", (reserva.id,),
        )
        for costo in costos:
            monto = costo["costo_unitario"] * len(reserva.pasajeros)
            if monto > 0:
                proveedor_id = costo["proveedor_id"]
                saldo = self._una("SELECT saldo FROM proveedores WHERE id=?", (proveedor_id,),
                                  "Proveedor inexistente.")["saldo"]
                nuevo_saldo = entero(saldo + monto, "Deuda del proveedor")
                self._conexion.execute(
                    "INSERT INTO deudas_proveedor VALUES (?,?,?)", (reserva.id, proveedor_id, monto),
                )
                self._conexion.execute(
                    "UPDATE proveedores SET saldo=? WHERE id=?", (nuevo_saldo, proveedor_id),
                )
        self._conexion.execute(
            "INSERT INTO comisiones(reserva_id,agente_id,fecha,monto) VALUES (?,?,?,?)",
            (reserva.id, agente.id, fecha.isoformat(), agente.calcular_comision(reserva.precio_total)),
        )
        self._auditar(agente.id, "confirmar_reserva", reserva.id)

    def pagos(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas("SELECT * FROM pagos ORDER BY id DESC")

    def _pasajero_autorizado(self, pasajero_id: int, agente: AgenteVentas) -> sqlite3.Row:
        fila = self._una(
            """SELECT r.* FROM pasajeros p JOIN reservas r ON r.id=p.reserva_id
               WHERE p.id=?""", (pasajero_id,), "Pasajero inexistente.",
        )
        self._alcance_reserva(fila, agente)
        return fila

    def registrar_documento(self, sesion: str, pasajero_id: int, tipo: str, folio: str,
                            vencimiento: date, inicio_vigencia: date | None = None) -> int:
        with self._transaccion():
            agente = self.identidad(sesion, AGENTE)
            reserva = self._pasajero_autorizado(pasajero_id, agente)
            if reserva["estado"] not in (PENDIENTE, CONFIRMADA):
                raise ValueError("Los documentos de esta reserva ya no se pueden editar.")
            documento = Documento(None, pasajero_id, tipo, cifrar_folio(folio, self._fernet),
                                  vencimiento, inicio_vigencia, False, agente.id)
            self._conexion.execute(
                """INSERT INTO documentos(pasajero_id,tipo,folio,vencimiento,inicio_vigencia,validado,agente_id)
                   VALUES (?,?,?,?,?,?,?)
                   ON CONFLICT(pasajero_id,tipo) DO UPDATE SET folio=excluded.folio,
                       vencimiento=excluded.vencimiento,inicio_vigencia=excluded.inicio_vigencia,
                       validado=0,agente_id=excluded.agente_id""",
                (documento.pasajero_id, documento.tipo, documento.folio,
                 documento.vencimiento.isoformat(),
                 documento.inicio_vigencia.isoformat() if documento.inicio_vigencia else None,
                 documento.validado, documento.agente_id),
            )
            fila = self._una("SELECT id FROM documentos WHERE pasajero_id=? AND tipo=?",
                             (pasajero_id, tipo), "Documento inexistente.")
            self._auditar(agente.id, "guardar_documento", fila["id"])
            return fila["id"]

    def _documento(self, fila: sqlite3.Row) -> Documento:
        inicio = fila["inicio_vigencia"]
        return Documento(
            fila["id"], fila["pasajero_id"], fila["tipo"], fila["folio"],
            date.fromisoformat(fila["vencimiento"]), date.fromisoformat(inicio) if inicio else None,
            bool(fila["validado"]), fila["agente_id"],
        )

    def documentos(self, sesion: str, reserva_id: int) -> list:
        agente = self.identidad(sesion, AGENTE)
        self._fila_reserva(reserva_id, agente)
        return self._filas(
            """SELECT d.id,p.nombre AS pasajero,d.tipo,d.inicio_vigencia,d.vencimiento,
                      d.validado,d.agente_id
               FROM documentos d JOIN pasajeros p ON p.id=d.pasajero_id
               WHERE p.reserva_id=? ORDER BY p.id,d.tipo""", (reserva_id,),
        )

    def ver_folio(self, sesion: str, documento_id: int) -> str:
        agente = self.identidad(sesion, AGENTE)
        fila = self._una("SELECT * FROM documentos WHERE id=?", (documento_id,),
                         "Documento inexistente.")
        self._pasajero_autorizado(fila["pasajero_id"], agente)
        folio = descifrar_folio(self._documento(fila).folio, self._fernet)
        self._auditar(agente.id, "consultar_folio", documento_id)
        return folio

    def validar_documento(self, sesion: str, documento_id: int) -> None:
        with self._transaccion():
            agente = self.identidad(sesion, AGENTE)
            fila = self._una("SELECT * FROM documentos WHERE id=?", (documento_id,),
                             "Documento inexistente.")
            documento = self._documento(fila)
            reserva = self._pasajero_autorizado(documento.pasajero_id, agente)
            if reserva["estado"] not in (PENDIENTE, CONFIRMADA):
                raise ValueError("Esta reserva no admite validaciones.")
            if not documento.vigente_para(date.fromisoformat(reserva["salida"]),
                                           date.fromisoformat(reserva["regreso"])):
                raise ValueError("El documento no cubre las fechas del viaje.")
            descifrar_folio(documento.folio, self._fernet)
            self._conexion.execute("UPDATE documentos SET validado=1,agente_id=? WHERE id=?",
                                   (agente.id, documento.id))
            self._auditar(agente.id, "validar_documento", documento.id)

    def marcar_lista(self, sesion: str, reserva_id: int) -> None:
        with self._transaccion():
            agente = self.identidad(sesion, AGENTE)
            reserva = self._fila_reserva(reserva_id, agente)
            if reserva["estado"] != CONFIRMADA or reserva["pagado"] != reserva["precio_total"]:
                raise ValueError("La reserva debe estar confirmada y completamente pagada.")
            filas = self._filas(
                """SELECT d.*,p.id AS id_pasajero,e.tipo AS exigido
                   FROM pasajeros p JOIN reserva_documentos e ON e.reserva_id=p.reserva_id
                   LEFT JOIN documentos d ON d.pasajero_id=p.id AND d.tipo=e.tipo
                   WHERE p.reserva_id=?""", (reserva_id,),
            )
            salida, regreso = date.fromisoformat(reserva["salida"]), date.fromisoformat(reserva["regreso"])
            for fila in filas:
                if not fila["validado"]:
                    raise ValueError(f"Falta validar {fila['exigido']} del pasajero #{fila['id_pasajero']}.")
                documento = self._documento(fila)
                if documento.agente_id != agente.id or not documento.vigente_para(salida, regreso):
                    raise ValueError("El documento debe estar vigente y validado por el agente asignado.")
                descifrar_folio(documento.folio, self._fernet)
            self._conexion.execute("UPDATE reservas SET estado=? WHERE id=?", (LISTA, reserva_id))
            self._auditar(agente.id, "reserva_lista", reserva_id)

    def comisiones(self, sesion: str) -> list:
        actor = self.identidad(sesion, ADMIN, AGENTE)
        return self._filas(
            "SELECT * FROM comisiones WHERE ?=? OR agente_id=? ORDER BY fecha DESC,reserva_id DESC",
            (actor.rol, ADMIN, actor.id),
        )

    # Cada comisión se vincula una sola vez a la liquidación del mes.
    def generar_liquidacion(self, sesion: str, agente_id: int, periodo: str) -> int:
        try:
            inicio = date.fromisoformat(periodo + "-01")
            if inicio.isoformat()[:7] != periodo or periodo > date.today().isoformat()[:7]:
                raise ValueError
        except ValueError as error:
            raise ValueError("Indica un período válido en formato AAAA-MM, hasta el mes actual.") from error
        with self._transaccion():
            actor = self.identidad(sesion, ADMIN)
            fila = self._una("SELECT * FROM usuarios WHERE id=? AND rol=?", (agente_id, AGENTE),
                             "Agente inexistente.")
            agente = self._persona(fila)
            anterior = self._conexion.execute(
                "SELECT id FROM liquidaciones WHERE agente_id=? AND periodo=?", (agente_id, periodo),
            ).fetchone()
            if anterior:
                raise ValueError("El agente ya tiene una liquidación para ese período.")
            # El mes actual se cierra cuando terminó. Así no quedan comisiones
            # posteriores fuera de una liquidación ya emitida.
            if periodo == date.today().isoformat()[:7]:
                raise ValueError("Liquida el período una vez terminado el mes.")
            filtro = (agente_id, periodo)
            comisiones = self._conexion.execute(
                """SELECT COALESCE(SUM(monto),0) FROM comisiones
                   WHERE agente_id=? AND substr(fecha,1,7)=? AND liquidacion_id IS NULL""",
                filtro,
            ).fetchone()[0]
            liquidacion = LiquidacionSueldo(agente.id, periodo, agente.sueldo_base, comisiones)
            cursor = self._conexion.execute(
                """INSERT INTO liquidaciones(agente_id,periodo,sueldo_base,comisiones,total)
                   VALUES (?,?,?,?,?)""",
                (agente.id, periodo, liquidacion.sueldo_base, comisiones, liquidacion.calcular_total()),
            )
            self._conexion.execute(
                """UPDATE comisiones SET liquidacion_id=?
                   WHERE agente_id=? AND substr(fecha,1,7)=? AND liquidacion_id IS NULL""",
                (cursor.lastrowid, *filtro),
            )
            self._auditar(actor.id, "generar_liquidacion", cursor.lastrowid)
            return cursor.lastrowid

    def liquidaciones(self, sesion: str) -> list:
        self.identidad(sesion, ADMIN)
        return self._filas("SELECT * FROM liquidaciones ORDER BY periodo DESC,agente_id")
