"""Pruebas con expedientes ficticios en un directorio temporal."""

import contextlib
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
import os
import sys
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

import bcrypt
from cryptography.fernet import Fernet

# Ejecutar desde cualquier directorio con Python y las dependencias instaladas.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from base_datos import BaseDatos
import programa_general as main
from clases import CONFIRMADA, LISTA, PENDIENTE, ServicioTuristico, Usuario
from seguridad import ADMIN, AGENTE


CLAVE = "SoloParaPruebas-2026"

# Acelera los fixtures. La prueba de seguridad comprueba también el costo real.
SALT_OFICIAL = bcrypt.gensalt


class PruebasSistema(unittest.TestCase):
    def setUp(self):
        carpeta = self.enterContext(TemporaryDirectory())
        self.ruta = Path(carpeta) / "sistema.db"
        self.ruta_clave = Path(carpeta) / "folio.key"
        self.bd = BaseDatos(self.ruta, self.ruta_clave)
        self.addCleanup(self.bd.cerrar)
        self.enterContext(patch("seguridad.bcrypt.gensalt", side_effect=lambda **kwargs: SALT_OFICIAL(rounds=4)))
        self.admin_id = self.bd.crear_administrador_inicial(
            "Administración ficticia", "admin", "admin@example.test", CLAVE, CLAVE,
        )
        self.admin = self.bd.autenticar("admin", CLAVE)
        self.agente_id = self.bd.registrar(
            "Agente ficticio", "agente", "agente@example.test", CLAVE, CLAVE,
            self.admin, AGENTE, 500_000, 5,
        )
        self.agente = self.bd.autenticar("agente", CLAVE)
        self.cliente_id = self.bd.registrar("Cliente ficticio", "cliente", "cliente@example.test",
                                            CLAVE, CLAVE, self.agente)
        self.cliente = self.bd.autenticar("cliente", CLAVE)
        self.salida = date.today() + timedelta(days=20)
        self.regreso = self.salida + timedelta(days=3)

    def catalogo(self, cupos=4, documentos=None):
        self.destino = self.bd.guardar_destino(
            self.admin, "Temuco", "Chile", "Temuco", "Punto de salida", 5_000, True,
        )
        self.otro_destino = self.bd.guardar_destino(
            self.admin, "Pucón", "Chile", "Pucón", "Punto de llegada", 5_000, True,
        )
        self.proveedor = self.bd.guardar_proveedor(
            self.admin, "Vuelo ficticio", "Aerolínea", "vuelo@example.test", "000000000",
        )
        self.servicio = self.bd.guardar_servicio(
            self.admin, "Vuelo", "Vuelo ensayado", self.proveedor, self.destino, 30_000, 10_000, True,
        )
        self.paquete = self.bd.guardar_paquete(
            self.admin, "Araucanía", "Itinerario de prueba", [self.destino, self.otro_destino],
            [self.servicio], self.salida, self.regreso, cupos, 20,
            ["Pasaporte"] if documentos is None else documentos,
        )

    def reservar(self, nombres=None):
        return self.bd.crear_reserva(self.cliente, self.paquete, nombres or ["Persona ficticia"], 60_000)

    def pasajero(self, reserva):
        return self.bd.detalle_reserva(self.agente, reserva)["pasajeros"][0]["id"]

    def test_01_registro_y_login(self):
        usuario = self.bd.registrar("Persona ficticia", "nuevo", "nuevo@example.test", CLAVE, CLAVE)
        sesion = self.bd.autenticar("NUEVO", CLAVE)
        self.assertEqual(self.bd.identidad(sesion).id, usuario)
        self.assertEqual(self.bd.identidad(sesion).rol, "Cliente")
        self.bd.cerrar_sesion(sesion)
        with self.assertRaises(PermissionError):
            self.bd.identidad(sesion)

    def test_02_usuario_duplicado(self):
        with self.assertRaisesRegex(ValueError, "registrado"):
            self.bd.registrar("Otra persona", "CLIENTE", "otro@example.test", CLAVE, CLAVE)

    def test_03_credenciales_incorrectas(self):
        self.assertIsNone(self.bd.autenticar("cliente", "ClaveIncorrecta!"))
        self.assertIsNone(self.bd.autenticar("inexistente", CLAVE))
        self.assertIsNone(self.bd.autenticar("cliente", "ñ" * 37))
        self.assertIsNotNone(self.bd.autenticar("cliente", CLAVE))

    def test_04_campos_vacios_correo_y_confirmacion(self):
        casos = [
            ("", "otro", "otro@example.test", CLAVE, CLAVE),
            ("Otro", "", "otro@example.test", CLAVE, CLAVE),
            ("Otro", "otro", "", CLAVE, CLAVE),
            ("Otro", "otro", "correo-invalido", CLAVE, CLAVE),
            ("Otro", "otro", "otro@example.test", "", ""),
            ("Otro", "otro", "otro@example.test", CLAVE, "Diferente"),
            ("Otro", "otro", "otro@example.test", "ñ" * 37, "ñ" * 37),
        ]
        for datos in casos:
            with self.subTest(usuario=datos[1], correo=datos[2]), self.assertRaises(ValueError):
                self.bd.registrar(*datos)

    def test_05_bcrypt_blob_y_sales_distintas(self):
        with patch("seguridad.bcrypt.gensalt", wraps=SALT_OFICIAL):
            self.bd.registrar("Otra", "hash1", "h1@example.test", CLAVE, CLAVE)
            self.bd.registrar("Otra", "hash2", "h2@example.test", CLAVE, CLAVE)
        filas = self.bd._filas("SELECT huella,typeof(huella) FROM usuarios WHERE usuario IN (?,?)",
                              ("hash1", "hash2"))
        self.assertEqual(len(filas), 2)
        self.assertNotEqual(filas[0][0], filas[1][0])
        for huella, tipo in filas:
            self.assertEqual(tipo, "blob")
            self.assertTrue(huella.startswith(b"$2b$12$"))
            self.assertNotIn(CLAVE.encode(), huella)
            self.assertTrue(bcrypt.checkpw(CLAVE.encode(), huella))

    def test_06_permisos_en_operaciones(self):
        for sesion in (self.agente, self.cliente):
            with self.assertRaises(PermissionError):
                self.bd.guardar_destino(sesion, "X", "Chile", "Y", "Válido", 0, True)
            with self.assertRaises(PermissionError):
                self.bd.bitacora(sesion)
        for sesion in (self.agente, self.admin, None):
            with self.assertRaises(PermissionError):
                self.bd.registrar("Otro", "intruso", "i@example.test", CLAVE, CLAVE, sesion, ADMIN)
        with self.assertRaises(PermissionError):
            self.bd.crear_administrador_inicial("Otro", "otro", "i@example.test", CLAVE, CLAVE)

    def test_07_reserva_de_otro_cliente_y_agente(self):
        self.catalogo()
        reserva = self.reservar()
        self.bd.registrar("Otro", "otro", "o@example.test", CLAVE, CLAVE)
        otro = self.bd.autenticar("otro", CLAVE)
        self.assertEqual(self.bd.reservas(otro), [])
        with self.assertRaises(PermissionError):
            self.bd.detalle_reserva(otro, reserva)
        with self.assertRaises(PermissionError):
            self.bd.cancelar_reserva(otro, reserva)
        with self.assertRaises(PermissionError):
            self.bd.registrar_pago(self.cliente, reserva)
        self.bd.registrar("Otro", "agente2", "a2@example.test", CLAVE, CLAVE, self.admin, AGENTE)
        otro_agente = self.bd.autenticar("agente2", CLAVE)
        with self.assertRaises(PermissionError):
            self.bd.registrar_pago(otro_agente, reserva)
        self.assertNotIn("costo", self.bd.paquetes(self.cliente, self.paquete)[0])

    def test_08_sql_trata_caracteres_como_dato(self):
        entrada = "O'Higgins -- ruta"
        self.bd.guardar_destino(self.admin, entrada, "Chile", "Rancagua", "Búsqueda literal", 0, True)
        self.assertEqual(self.bd.destinos(self.cliente, entrada)[0]["nombre"], entrada)
        self.assertEqual(self.bd.destinos(self.cliente, "' --"), [])
        self.assertIsNone(self.bd.autenticar(entrada, CLAVE))
        self.assertEqual(len(self.bd.usuarios(self.admin)), 3)

    def test_09_destino_crud(self):
        destino = self.bd.guardar_destino(self.admin, "Temuco", "Chile", "Temuco", "Prueba", 0, True)
        self.assertEqual(self.bd.destinos(self.cliente, "temuco")[0]["id"], destino)
        self.bd.guardar_destino(self.admin, "Otro", "Chile", "Temuco", "Prueba", 500, False, destino)
        self.assertEqual(self.bd.destinos(self.admin, destino_id=destino)[0]["costo_base"], 500)
        self.assertEqual(self.bd.destinos(self.cliente, destino_id=destino), [])
        self.bd.eliminar_destino(self.admin, destino)
        self.assertEqual(self.bd.destinos(self.admin, destino_id=destino), [])

    def test_10_protege_destino_con_dependencias(self):
        self.catalogo()
        with self.assertRaisesRegex(ValueError, "asociado"):
            self.bd.eliminar_destino(self.admin, self.destino)
        self.bd.guardar_destino(self.admin, "Temuco", "Chile", "Temuco", "Suspendido",
                                5_000, False, self.destino)
        self.assertFalse(self.bd.paquetes(self.cliente, self.paquete)[0]["vendible"])

    def test_11_proveedores_servicios_y_calculo_polimorfico(self):
        self.catalogo()
        self.bd.guardar_proveedor(self.admin, "Actualizado", "Transporte", "a@example.test",
                                   "0123", self.proveedor)
        self.assertEqual(self.bd.proveedores(self.admin)[0]["nombre"], "Actualizado")
        hotel = self.bd.guardar_servicio(self.admin, "Alojamiento", "Hotel", self.proveedor,
                                        self.destino, 10_000, 3, True)
        tour = self.bd.guardar_servicio(self.admin, "TourAventura", "Tour", self.proveedor,
                                       self.otro_destino, 1_000, 500, True)
        costos = {fila["id"]: fila["costo"] for fila in self.bd.servicios(self.admin)}
        self.assertEqual((costos[self.servicio], costos[hotel], costos[tour]), (40_000, 30_000, 1_500))
        with self.assertRaises(TypeError):
            ServicioTuristico(None, "Abstracto", 1, 1, 0, 0)

    def test_12_paquete_precio_fecha_y_eliminacion(self):
        self.catalogo()
        paquete = self.bd.paquetes(self.admin, self.paquete)[0]
        self.assertEqual((paquete["costo"], paquete["precio"]), (50_000, 60_000))
        self.assertEqual(len(paquete["destinos"]), 2)
        with self.assertRaisesRegex(ValueError, "regreso"):
            self.bd.guardar_paquete(
                self.admin, "X", "Paquete inválido", [self.destino, self.otro_destino],
                [self.servicio], self.regreso, self.salida, 4, 20, [],
            )
        self.assertEqual(self.bd.eliminar_paquete(self.admin, self.paquete), "eliminar_paquete")
        self.assertEqual(self.bd.paquetes(self.admin), [])

    def test_13_reserva_y_bloqueo_de_cupos(self):
        self.catalogo(cupos=2)
        reserva = self.reservar()
        self.assertEqual(self.bd.detalle_reserva(self.cliente, reserva)["estado"], PENDIENTE)
        paquete = self.bd.paquetes(self.admin, self.paquete)[0]
        self.assertEqual((paquete["bloqueados"], paquete["vendidos"], paquete["disponibles"]), (1, 0, 1))
        with self.assertRaisesRegex(ValueError, "cupos"):
            self.reservar(["Uno", "Dos"])
        self.assertEqual(len(self.bd.reservas(self.admin)), 1)

    def test_14_cancelar_retorna_cupos(self):
        self.catalogo()
        reserva = self.reservar()
        self.bd.registrar_pago(self.agente, reserva, 10_000)
        self.bd.cancelar_reserva(self.cliente, reserva)
        self.assertEqual(self.bd.paquetes(self.admin, self.paquete)[0]["disponibles"], 4)
        detalle = self.bd.detalle_reserva(self.cliente, reserva)
        self.assertEqual((detalle["estado"], detalle["pagado"]), ("Cancelada", 10_000))
        self.assertEqual(self.bd.proveedores(self.admin)[0]["saldo"], 0)

    def test_15_abonos_e_importes_invalidos(self):
        self.catalogo()
        reserva = self.reservar()
        for monto in (0, -1, 60_001):
            with self.subTest(monto=monto), self.assertRaises(ValueError):
                self.bd.registrar_pago(self.agente, reserva, monto)
        self.assertEqual(self.bd.registrar_pago(self.agente, reserva, 10_000), PENDIENTE)
        detalle = self.bd.detalle_reserva(self.cliente, reserva)
        self.assertEqual((detalle["pagado"], detalle["saldo"]), (10_000, 50_000))
        self.assertEqual(len(detalle["pagos"]), 1)

    def test_16_confirmacion_cupos_deuda_y_comision_unicos(self):
        self.catalogo()
        reserva = self.reservar(["Uno", "Dos"])
        self.bd.registrar_pago(self.agente, reserva, 20_000)
        self.assertEqual(self.bd.registrar_pago(self.agente, reserva), CONFIRMADA)
        with self.assertRaises(ValueError):
            self.bd.registrar_pago(self.agente, reserva, 1)
        paquete = self.bd.paquetes(self.admin, self.paquete)[0]
        self.assertEqual((paquete["bloqueados"], paquete["vendidos"], paquete["disponibles"]), (0, 2, 2))
        self.assertEqual([fila["monto"] for fila in self.bd.comisiones(self.agente)], [6_000])
        self.assertEqual(self.bd.proveedores(self.admin)[0]["saldo"], 80_000)
        self.assertEqual(len(self.bd.deudas_proveedores(self.admin)), 1)
        self.assertEqual(self.bd.detalle_reserva(self.admin, reserva)["margen_estimado"], 14_000)

    def test_17_reserva_conserva_condiciones_historicas(self):
        self.catalogo()
        reserva = self.reservar()
        self.bd.guardar_servicio(self.admin, "Vuelo", "Vuelo nuevo", self.proveedor, self.destino,
                                 50_000, 10_000, True, self.servicio)
        self.assertEqual(self.bd.paquetes(self.admin, self.paquete)[0]["precio"], 60_000)
        nuevo_destino = self.bd.guardar_destino(
            self.admin, "Puerto Varas", "Chile", "Puerto Varas", "Destino nuevo", 5_000, True,
        )
        self.bd.guardar_paquete(
            self.admin, "Nuevo", "Versión nueva", [self.destino, nuevo_destino],
            [self.servicio], self.salida, self.regreso, 4, 20, ["Pasaje"], True, self.paquete,
        )
        self.assertEqual(self.bd.paquetes(self.admin, self.paquete)[0]["precio"], 84_000)
        with self.assertRaisesRegex(ValueError, "cotización"):
            self.reservar()
        self.assertEqual(self.bd.eliminar_paquete(self.admin, self.paquete), "desactivar_paquete")
        self.bd.registrar_pago(self.agente, reserva)
        historial = self.bd.detalle_reserva(self.cliente, reserva)
        self.assertEqual((historial["precio_total"], historial["exigidos"]), (60_000, ["Pasaporte"]))
        self.assertEqual(historial["destinos"], ["Temuco", "Pucón"])
        with self.assertRaisesRegex(ValueError, "asociado"):
            self.bd.eliminar_destino(self.admin, self.otro_destino)
        self.assertEqual(self.bd.proveedores(self.admin)[0]["saldo"], 40_000)

    def test_18_pago_proveedor_y_exceso(self):
        self.catalogo()
        self.bd.registrar_pago(self.agente, self.reservar())
        with self.assertRaises(ValueError):
            self.bd.pagar_proveedor(self.admin, self.proveedor, 40_001)
        self.assertEqual(self.bd.pagar_proveedor(self.admin, self.proveedor, 10_000), 30_000)
        self.assertEqual(self.bd.historial_proveedores(self.admin, self.proveedor)[0]["monto"], 10_000)

    def test_19_liquidacion_mensual_y_comision_asignada(self):
        self.catalogo()
        reserva = self.reservar()
        fin_mes_anterior = date.today().replace(day=1) - timedelta(days=1)
        with patch("base_datos.date") as calendario:
            calendario.today.return_value = fin_mes_anterior
            calendario.fromisoformat.side_effect = date.fromisoformat
            self.bd.registrar_pago(self.agente, reserva)
        periodo = fin_mes_anterior.isoformat()[:7]
        liquidacion = self.bd.generar_liquidacion(self.admin, self.agente_id, periodo)
        self.assertEqual(self.bd.liquidaciones(self.admin)[0]["total"], 503_000)
        self.assertEqual(self.bd.comisiones(self.agente)[0]["liquidacion_id"], liquidacion)
        self.assertEqual(self.bd.identidad(self.agente).comisiones_acumuladas, 0)
        with self.assertRaisesRegex(ValueError, "ya tiene"):
            self.bd.generar_liquidacion(self.admin, self.agente_id, periodo)

    def test_20_documento_vencido_y_limite_estricto(self):
        self.catalogo()
        reserva = self.reservar()
        self.bd.registrar_pago(self.agente, reserva)
        documento = self.bd.registrar_documento(
            self.agente, self.pasajero(reserva), "Pasaporte", "FICTICIO", self.regreso,
        )
        with self.assertRaisesRegex(ValueError, "no cubre"):
            self.bd.validar_documento(self.agente, documento)
        with self.assertRaises(ValueError):
            self.bd.marcar_lista(self.agente, reserva)

    def test_21_documento_faltante_o_sin_validacion(self):
        self.catalogo()
        reserva = self.reservar(["Uno", "Dos"])
        self.bd.registrar_pago(self.agente, reserva)
        documento = self.bd.registrar_documento(
            self.agente, self.pasajero(reserva), "Pasaporte", "FICTICIO", self.regreso + timedelta(days=1),
        )
        with self.assertRaises(ValueError):
            self.bd.marcar_lista(self.agente, reserva)
        self.bd.validar_documento(self.agente, documento)
        with self.assertRaisesRegex(ValueError, "Falta validar"):
            self.bd.marcar_lista(self.agente, reserva)

    def test_22_lista_para_viajar_y_folio_cifrado(self):
        self.catalogo(documentos=["Pasaporte", "Pasaje"])
        reserva = self.reservar()
        pasajero = self.pasajero(reserva)
        documento = self.bd.registrar_documento(
            self.agente, pasajero, "Pasaporte", "FOLIO-FICTICIO", self.regreso + timedelta(days=1),
        )
        token = self.bd._filas("SELECT folio FROM documentos WHERE id=?", (documento,))[0]["folio"]
        self.assertNotIn(b"FOLIO-FICTICIO", token)
        self.assertEqual(self.bd.ver_folio(self.agente, documento), "FOLIO-FICTICIO")
        with self.assertRaises(PermissionError):
            self.bd.ver_folio(self.cliente, documento)
        self.bd.validar_documento(self.agente, documento)
        pasaje = self.bd.registrar_documento(
            self.agente, pasajero, "Pasaje", "PASAJE-FICTICIO", self.regreso,
            self.salida + timedelta(days=1),
        )
        with self.assertRaises(ValueError):
            self.bd.validar_documento(self.agente, pasaje)
        pasaje = self.bd.registrar_documento(
            self.agente, pasajero, "Pasaje", "PASAJE-FICTICIO", self.regreso, self.salida,
        )
        with self.assertRaises(ValueError):
            self.bd.validar_documento(self.agente, pasaje)
        pasaje = self.bd.registrar_documento(
            self.agente, pasajero, "Pasaje", "PASAJE-FICTICIO", self.regreso + timedelta(days=1), self.salida,
        )
        self.bd.validar_documento(self.agente, pasaje)
        with self.assertRaises(ValueError):
            self.bd.marcar_lista(self.agente, reserva)
        self.bd.registrar_pago(self.agente, reserva)
        self.bd.marcar_lista(self.agente, reserva)
        self.assertEqual(self.bd.detalle_reserva(self.cliente, reserva)["estado"], LISTA)

    def test_23_persistencia_y_foreign_keys(self):
        self.catalogo()
        reserva = self.reservar()
        self.bd.registrar_pago(self.agente, reserva)
        self.bd.cerrar()
        otra = BaseDatos(self.ruta, self.ruta_clave)
        self.addCleanup(otra.cerrar)
        sesion = otra.autenticar("cliente", CLAVE)
        self.assertEqual(otra.detalle_reserva(sesion, reserva)["estado"], CONFIRMADA)
        self.assertEqual(len(otra.detalle_reserva(sesion, reserva)["pagos"]), 1)
        self.assertEqual(otra._filas("PRAGMA foreign_keys")[0][0], 1)
        with self.assertRaises(sqlite3.IntegrityError):
            otra._conexion.execute("INSERT INTO pasajeros(reserva_id,nombre) VALUES (?,?)", (999, "X"))

    def test_24_rollback_si_falla_la_comision(self):
        self.catalogo()
        reserva = self.reservar()
        self.bd.registrar_pago(self.agente, reserva, 10_000)
        self.bd._conexion.executescript("""
            CREATE TRIGGER fallo_prueba BEFORE INSERT ON comisiones
            BEGIN SELECT RAISE(ABORT, 'fallo controlado'); END;
        """)
        with self.assertRaisesRegex(sqlite3.IntegrityError, "fallo controlado"):
            self.bd.registrar_pago(self.agente, reserva)
        detalle = self.bd.detalle_reserva(self.cliente, reserva)
        self.assertEqual((detalle["estado"], detalle["pagado"]), (PENDIENTE, 10_000))
        self.assertEqual(len(detalle["pagos"]), 1)
        self.assertEqual(self.bd.proveedores(self.admin)[0]["saldo"], 0)
        self.assertEqual(self.bd.deudas_proveedores(self.admin), [])
        self.assertEqual(self.bd.comisiones(self.admin), [])
        self.assertEqual(self.bd.paquetes(self.admin, self.paquete)[0]["bloqueados"], 1)
        self.bd._conexion.execute("DROP TRIGGER fallo_prueba")
        self.assertEqual(self.bd.registrar_pago(self.agente, reserva), CONFIRMADA)

    def test_25_concurrencia_ultima_plaza(self):
        self.catalogo(cupos=1)
        barrera = Barrier(2, timeout=10)

        def intentar():
            bd = BaseDatos(self.ruta, self.ruta_clave)
            try:
                sesion = bd.autenticar("cliente", CLAVE)
                barrera.wait()
                try:
                    bd.crear_reserva(sesion, self.paquete, ["Persona ficticia"], 60_000)
                except ValueError:
                    return False
                return True
            finally:
                bd.cerrar()

        with ThreadPoolExecutor(max_workers=2) as hilos:
            intentos = [hilos.submit(intentar), hilos.submit(intentar)]
            self.assertEqual(sorted(f.result(timeout=15) for f in intentos), [False, True])
        self.assertEqual(len(self.bd.reservas(self.admin)), 1)
        indices = [fila["name"] for fila in self.bd._filas("PRAGMA index_list(reservas)")]
        self.assertIn("ix_reserva_paquete_estado", indices)

    def test_26_intentos_y_menus_por_rol(self):
        salida = StringIO()
        with contextlib.redirect_stdout(salida), patch("builtins.input", return_value="cliente"), \
                patch("programa_general.leer_secreto", return_value="ClaveIncorrecta!"):
            main.login(self.bd)
        self.assertEqual(salida.getvalue().count("Usuario o contraseña incorrectos"), 3)
        for usuario, salir, titulo in (("admin", "12", "ADMINISTRADOR"),
                                      ("agente", "10", "AGENTE DE VENTAS"), ("cliente", "6", "CLIENTE")):
            salida = StringIO()
            entradas = iter(("?", "1", usuario, salir, "3"))
            with contextlib.redirect_stdout(salida), patch("builtins.input", side_effect=entradas), \
                    patch("programa_general.leer_secreto", return_value=CLAVE):
                main.menu_principal(self.bd)
            self.assertIn(f"===== {titulo} =====", salida.getvalue())
            self.assertIn("Sesión cerrada.", salida.getvalue())
            self.assertIn("Opción no válida.", salida.getvalue())
            self.assertIn("Gracias por utilizar Viajes Aventura.", salida.getvalue())

    def test_27_asignacion_sencilla_y_solo_un_administrador(self):
        self.catalogo()
        segundo = self.bd.registrar("Segundo", "agente2", "a2@example.test", CLAVE, CLAVE, self.admin, AGENTE)
        for _ in range(2):
            reserva = self.reservar()
            self.assertEqual(self.bd.detalle_reserva(self.admin, reserva)["agente_id"], self.agente_id)
        self.assertNotEqual(segundo, self.agente_id)
        with self.assertRaises(PermissionError):
            self.bd.registrar("Otro", "admin2", "a@example.test", CLAVE, CLAVE, self.admin, ADMIN)

    def test_28_clave_folio_persistente_y_auditoria_sin_secretos(self):
        self.catalogo()
        reserva = self.reservar()
        pasajero = self.pasajero(reserva)
        documento = self.bd.registrar_documento(
            self.agente, pasajero, "Pasaporte", "FOLIO", self.regreso + timedelta(days=1),
        )
        clave_original = self.ruta_clave.read_bytes()
        otra = BaseDatos(self.ruta, self.ruta_clave)
        self.addCleanup(otra.cerrar)
        self.assertEqual(otra.ver_folio(otra.autenticar("agente", CLAVE), documento), "FOLIO")
        self.assertEqual(self.ruta_clave.read_bytes(), clave_original)
        if os.name == "posix":
            self.assertEqual(self.ruta_clave.stat().st_mode & 0o777, 0o600)
        ruta_ausente = self.ruta.with_name("ausente.key")
        with self.assertRaisesRegex(ValueError, "Falta la clave"):
            BaseDatos(self.ruta, ruta_ausente)
        self.assertFalse(ruta_ausente.exists())
        ruta_incorrecta = self.ruta.with_name("incorrecta.key")
        ruta_incorrecta.write_bytes(Fernet.generate_key())
        ruta_incorrecta.chmod(0o600)
        with self.assertRaisesRegex(ValueError, "autenticar"):
            BaseDatos(self.ruta, ruta_incorrecta)
        self.assertEqual(self.bd.ver_folio(self.agente, documento), "FOLIO")
        self.assertIn("guardar_documento", [fila["operacion"] for fila in self.bd.bitacora(self.admin)])
        registro = repr([tuple(fila) for fila in self.bd.bitacora(self.admin)])
        self.assertNotIn("FOLIO", registro)
        self.assertNotIn(CLAVE, registro)

    def test_29_credencial_objeto_y_token_alterado(self):
        fila = self.bd._filas("SELECT * FROM usuarios WHERE id=?", (self.cliente_id,))[0]
        usuario = Usuario(fila["id"], fila["nombre"], fila["usuario"], fila["correo"], fila["huella"])
        self.assertTrue(usuario.validar_contrasena(CLAVE))
        self.assertFalse(usuario.validar_contrasena("incorrecta"))
        self.catalogo()
        documento = self.bd.registrar_documento(self.agente, self.pasajero(self.reservar()),
                                                "Pasaporte", "FOLIO", self.regreso + timedelta(days=1))
        self.bd._conexion.execute("UPDATE documentos SET folio=? WHERE id=?", (b"token alterado", documento))
        with self.assertRaisesRegex(ValueError, "autenticar"):
            self.bd.ver_folio(self.agente, documento)


if __name__ == "__main__":
    unittest.main()
