"""Interfaz de terminal de Viajes Aventura."""

from __future__ import annotations

import sqlite3
from datetime import date

from base_datos import BaseDatos
from clases import MAX_CUPOS, TIPOS_DOCUMENTO, TIPOS_PROVEEDOR, TIPOS_SERVICIO
from seguridad import ADMIN, AGENTE, CLIENTE, LIMITE_INTENTOS, leer_secreto

MONTOS = (
    "costo", "costo_base", "precio", "precio_unitario", "costo_unitario", "pagado",
    "saldo", "precio_total", "tarifa", "sueldo_base", "monto", "total", "comisiones",
    "venta", "comision", "margen_estimado",
)


def pesos(monto: int) -> str:
    return "$" + f"{monto:,}".replace(",", ".")


def mostrar(filas: list) -> None:
    if not filas:
        print("No hay registros.")
    for fila in filas:
        campos = []
        for clave, valor in dict(fila).items():
            if clave in MONTOS and isinstance(valor, int):
                valor = pesos(valor)
            elif clave in ("activo", "disponible", "validado"):
                valor = "Sí" if valor else "No"
            campos.append(f"{clave.replace('_', ' ')}: {valor}")
        print(" | ".join(campos))


def numero(mensaje: str, minimo: int = 1, maximo: int = 10**15) -> int:
    try:
        valor = int(input(mensaje))
    except ValueError as error:
        raise ValueError("Ingresa un número entero.") from error
    if not minimo <= valor <= maximo:
        raise ValueError(f"El valor debe estar entre {minimo} y {maximo}.")
    return valor


def fecha(mensaje: str) -> date:
    aviso = "Ingresa una fecha válida con formato AAAA-MM-DD."
    entrada = input(mensaje).strip()
    try:
        resultado = date.fromisoformat(entrada)
    except ValueError:
        raise ValueError(aviso) from None
    if resultado.isoformat() != entrada:
        raise ValueError(aviso)
    return resultado


def si_no(mensaje: str) -> bool:
    opcion = input(mensaje + " (s/n): ").strip().lower()
    if opcion == "s":
        return True
    if opcion == "n":
        return False
    raise ValueError("Responde s o n.")


def identificadores(mensaje: str, vacio_permitido: bool = False) -> list[int]:
    entrada = input(mensaje).strip()
    if vacio_permitido and not entrada:
        return []
    try:
        valores = [int(valor.strip()) for valor in entrada.split(",")]
    except ValueError as error:
        raise ValueError("Ingresa identificadores numéricos separados por comas.") from error
    if any(not 1 <= valor <= 2**63 - 1 for valor in valores):
        raise ValueError("Cada identificador debe ser un entero positivo válido.")
    return list(dict.fromkeys(valores))


def mostrar_opciones(opciones: tuple, titulo: str = "") -> str:
    if titulo:
        print(f"\n===== {titulo} =====")
    for indice, etiqueta in enumerate(opciones, 1):
        print(f"{indice}. {etiqueta}")
    return input("Seleccione una opción: ").strip()


def elegir(opciones: tuple) -> str:
    try:
        numero_opcion = int(mostrar_opciones(opciones))
    except ValueError:
        numero_opcion = 0
    if not 1 <= numero_opcion <= len(opciones):
        raise ValueError("Opción no válida.")
    return opciones[numero_opcion - 1]


def capturar_registro() -> tuple:
    return (input("Nombre completo: "), input("Nombre de usuario: "), input("Correo: "),
            leer_secreto("Crea tu contraseña: "), leer_secreto("Confirma la contraseña: "))


def registrar(bd: BaseDatos, sesion: str | None = None, rol: str = CLIENTE) -> None:
    datos = capturar_registro()
    if rol == AGENTE:
        sueldo = numero("Sueldo base en CLP: ", 0)
        tasa = numero("Comisión en porcentaje entero: ", 0, 100)
    else:
        sueldo, tasa = 0, 0
    usuario_id = bd.registrar(*datos, sesion, rol, sueldo, tasa)
    print(f"Usuario registrado correctamente. ID {usuario_id}.")


# Reutilización EVA3/login_con_bycript.py: captura, comprobación y cierre después de tres intentos.
def login(bd: BaseDatos) -> None:
    intentos = LIMITE_INTENTOS
    sesion = None
    while intentos > 0 and sesion is None:
        usuario = input("Ingresa tu usuario: ")
        clave = leer_secreto("Ingresa tu contraseña: ")
        sesion = bd.autenticar(usuario, clave)
        if sesion is None:
            intentos -= 1
            print(f"Usuario o contraseña incorrectos. Intentos restantes: {intentos}.")
    if sesion is not None:
        try:
            # La identidad se obtiene de la sesión verificada y del rol guardado en SQLite.
            persona = bd.identidad(sesion)
            print(f"Sesión iniciada. {persona.nombre} ({persona.rol}).")
            if persona.rol == ADMIN:
                menu_administrador(bd, sesion)
            elif persona.rol == AGENTE:
                menu_agente(bd, sesion)
            else:
                menu_cliente(bd, sesion)
        finally:
            bd.cerrar_sesion(sesion)
        print("Sesión cerrada.")


def mostrar_error(error: Exception) -> None:
    if isinstance(error, sqlite3.IntegrityError):
        print("Operación rechazada. Revisa duplicados y registros relacionados.")
    elif isinstance(error, sqlite3.Error):
        print("SQLite no pudo completar la operación. Revisa el acceso al archivo o vuelve a intentar.")
    else:
        print(f"Operación rechazada. {error}")


ERRORES_OPERACION = (ValueError, OSError, sqlite3.Error, OverflowError)


# Reutilización EVA3/programa_general.py: ciclo de opciones y sesión independiente.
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


def ver_destinos(bd: BaseDatos, sesion: str) -> None:
    buscar = input("Nombre a buscar (Enter para listar): ").strip()
    mostrar(bd.destinos(sesion, buscar))


def menu_destinos(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "5":
        opcion = mostrar_opciones(("Listar o buscar", "Crear", "Modificar", "Eliminar", "Volver"), "DESTINOS")
        try:
            if opcion == "1":
                ver_destinos(bd, sesion)
            elif opcion in ("2", "3"):
                id_destino = numero("ID del destino: ") if opcion == "3" else None
                destino = bd.guardar_destino(
                    sesion, input("Nombre: "), input("País: "), input("Ciudad: "),
                    input("Descripción: "), numero("Costo base en CLP: ", 0),
                    si_no("¿Disponible?"), id_destino,
                )
                print(f"Destino guardado. ID {destino}.")
            elif opcion == "4":
                bd.eliminar_destino(sesion, numero("ID del destino: "))
                print("Destino eliminado.")
            elif opcion != "5":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


def menu_proveedores(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "7":
        opcion = mostrar_opciones(("Listar proveedores y saldos", "Registrar", "Actualizar",
                                   "Pagar deuda", "Historial de pagos", "Origen de las deudas", "Volver"), "PROVEEDORES")
        try:
            if opcion == "1":
                mostrar(bd.proveedores(sesion))
            elif opcion in ("2", "3"):
                proveedor_id = numero("ID del proveedor: ") if opcion == "3" else None
                proveedor = bd.guardar_proveedor(
                    sesion, input("Nombre: "), elegir(TIPOS_PROVEEDOR), input("Correo: "),
                    input("Teléfono: "), proveedor_id,
                )
                print(f"Proveedor guardado. ID {proveedor}.")
            elif opcion == "4":
                saldo = bd.pagar_proveedor(sesion, numero("ID del proveedor: "), numero("Monto en CLP: "))
                print(f"Pago registrado. Deuda restante {pesos(saldo)}.")
            elif opcion == "5":
                mostrar(bd.historial_proveedores(sesion))
            elif opcion == "6":
                mostrar(bd.deudas_proveedores(sesion))
            elif opcion != "7":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


def menu_servicios(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "4":
        opcion = mostrar_opciones(("Listar", "Registrar", "Actualizar o desactivar", "Volver"), "SERVICIOS")
        try:
            if opcion == "1":
                mostrar(bd.servicios(sesion))
            elif opcion in ("2", "3"):
                servicio_id = numero("ID del servicio: ") if opcion == "3" else None
                tipo = elegir(TIPOS_SERVICIO)
                nombre = input("Nombre: ")
                proveedor_id = numero("ID del proveedor: ")
                destino_id = numero("ID del destino: ")
                tarifa = numero("Tarifa en CLP: ", 0)
                if tipo == "Alojamiento":
                    adicional = numero("Cantidad de noches: ", 1, 365)
                elif tipo == "Vuelo":
                    adicional = numero("Tasas en CLP: ", 0)
                else:
                    adicional = numero("Equipamiento en CLP: ", 0)
                servicio = bd.guardar_servicio(sesion, tipo, nombre, proveedor_id, destino_id,
                                               tarifa, adicional, si_no("¿Activo?"), servicio_id)
                print(f"Servicio guardado. ID {servicio}.")
            elif opcion != "4":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


def ver_paquetes(bd: BaseDatos, sesion: str, paquete_id: int | None = None) -> None:
    paquetes = bd.paquetes(sesion, paquete_id)
    if not paquetes:
        print("No hay paquetes para esta consulta.")
    administrador = bd.identidad(sesion).rol == ADMIN
    for paquete in paquetes:
        print(f"\n#{paquete['id']} {paquete['nombre']} · {paquete['descripcion']}")
        print(f"{paquete['salida']} a {paquete['regreso']} · {pesos(paquete['precio'])} por pasajero")
        estado = "En venta" if paquete["vendible"] else "Sin venta disponible"
        print(f"{estado} · Disponibles {paquete['disponibles']} de {paquete['cupos']}")
        print("Destinos: " + ", ".join(d["nombre"] for d in paquete["destinos"]))
        print("Servicios: " + ", ".join(s["nombre"] for s in paquete["servicios"]))
        print("Documentos obligatorios: " + (", ".join(paquete["documentos"]) or "ninguno"))
        if administrador:
            print(f"Costo {pesos(paquete['costo'])} · recargo {paquete['ganancia']}% · "
                  f"bloqueados {paquete['bloqueados']} · vendidos {paquete['vendidos']}")
            mostrar(paquete["destinos"])
            mostrar(paquete["servicios"])


def capturar_paquete(bd: BaseDatos, sesion: str, paquete_id: int | None) -> int:
    nombre = input("Nombre: ")
    descripcion = input("Descripción: ")
    mostrar(bd.destinos(sesion))
    destinos = identificadores("IDs de destinos separados por comas: ")
    mostrar(bd.servicios(sesion))
    servicios = identificadores("IDs de servicios separados por comas: ")
    salida = fecha("Salida (AAAA-MM-DD): ")
    regreso = fecha("Regreso (AAAA-MM-DD): ")
    cupos = numero("Cupos totales: ", 1, MAX_CUPOS)
    ganancia = numero("Recargo en porcentaje entero: ", 0, 1000)
    for indice, tipo in enumerate(TIPOS_DOCUMENTO, 1):
        print(f"{indice}. {tipo}")
    indices = identificadores("Documentos por número (Enter si no aplica): ", True)
    if any(indice > len(TIPOS_DOCUMENTO) for indice in indices):
        raise ValueError("Documento fuera de la lista.")
    documentos = [TIPOS_DOCUMENTO[indice - 1] for indice in indices]
    return bd.guardar_paquete(sesion, nombre, descripcion, destinos, servicios, salida, regreso,
                              cupos, ganancia, documentos, si_no("¿Activo?"), paquete_id)


def menu_paquetes(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "5":
        opcion = mostrar_opciones(("Listar", "Crear", "Modificar", "Eliminar o desactivar", "Volver"), "PAQUETES")
        try:
            if opcion == "1":
                ver_paquetes(bd, sesion)
            elif opcion in ("2", "3"):
                paquete_id = numero("ID del paquete: ") if opcion == "3" else None
                paquete_id = capturar_paquete(bd, sesion, paquete_id)
                print(f"Paquete guardado. ID {paquete_id}.")
            elif opcion == "4":
                accion = bd.eliminar_paquete(sesion, numero("ID del paquete: "))
                print("Paquete eliminado." if accion == "eliminar_paquete" else "Paquete desactivado.")
            elif opcion != "5":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


def crear_reserva(bd: BaseDatos, sesion: str, para_cliente: bool) -> None:
    ver_paquetes(bd, sesion)
    paquete_id = numero("ID del paquete: ")
    opciones = bd.paquetes(sesion, paquete_id)
    if not opciones or not opciones[0]["vendible"]:
        raise ValueError("Elige un paquete disponible para reservar.")
    paquete = opciones[0]
    cliente_id = numero("ID del cliente: ") if para_cliente else None
    cantidad = numero("Cantidad de pasajeros: ", 1, paquete["disponibles"])
    nombres = [input(f"Nombre del pasajero {indice}: ") for indice in range(1, cantidad + 1)]
    print(f"Precio total {pesos(cantidad * paquete['precio'])}. Los cupos quedarán bloqueados.")
    if si_no("¿Registrar la reserva pendiente?"):
        reserva = bd.crear_reserva(sesion, paquete_id, nombres, paquete["precio"], cliente_id)
        print(f"Reserva pendiente. ID {reserva}.")


def ver_reservas(bd: BaseDatos, sesion: str) -> None:
    resumen = ("id", "nombre_paquete", "fecha", "cantidad", "precio_total", "pagado", "saldo", "estado")
    reservas = bd.reservas(sesion)
    mostrar([{campo: fila[campo] for campo in resumen} for fila in reservas])
    if not reservas:
        return
    codigo = input("ID para ver detalle (Enter para volver): ").strip()
    if not codigo:
        return
    detalle = bd.detalle_reserva(sesion, int(codigo))
    campos = ("id", "cliente_id", "agente_id", "nombre_paquete", "salida", "regreso",
              "precio_total", "pagado", "saldo", "estado")
    mostrar([{campo: detalle[campo] for campo in campos}])
    if detalle["destinos"]:
        print("Itinerario reservado: " + ", ".join(detalle["destinos"]))
    print("Documentos obligatorios: " + (", ".join(detalle["exigidos"]) or "ninguno"))
    if "margen_estimado" in detalle:
        print(f"Margen estimado: {pesos(detalle['margen_estimado'])}")
    print("Historial de pagos")
    mostrar(detalle["pagos"])
    if "pasajeros" in detalle:
        print("Pasajeros")
        mostrar(detalle["pasajeros"])


def cancelar_reserva(bd: BaseDatos, sesion: str) -> None:
    reserva_id = numero("ID de reserva pendiente: ")
    detalle = bd.detalle_reserva(sesion, reserva_id)
    if detalle["pagado"]:
        print(f"Hay abonos por {pesos(detalle['pagado'])}. La agencia debe gestionar la devolución por separado.")
    if si_no("¿Cancelar y liberar sus cupos?"):
        bd.cancelar_reserva(sesion, reserva_id)
        print("Reserva cancelada. Cupos liberados.")


def menu_documentos(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "6":
        opcion = mostrar_opciones(("Listar por reserva", "Registrar o reemplazar", "Consultar folio",
                                   "Validar documento", "Marcar reserva lista para viajar", "Volver"), "DOCUMENTOS DE PASAJEROS")
        try:
            if opcion == "1":
                mostrar(bd.documentos(sesion, numero("ID de reserva: ")))
            elif opcion == "2":
                pasajero_id = numero("ID de pasajero: ")
                tipo = elegir(TIPOS_DOCUMENTO)
                folio = leer_secreto("Folio: ")
                inicio = fecha("Inicio de vigencia (AAAA-MM-DD): ") if tipo == "Pasaje" else None
                documento = bd.registrar_documento(
                    sesion, pasajero_id, tipo, folio, fecha("Vencimiento (AAAA-MM-DD): "), inicio,
                )
                print(f"Documento #{documento} registrado. Pendiente de validar.")
            elif opcion == "3":
                folio = bd.ver_folio(sesion, numero("ID de documento: "))
                print(f"Folio: {folio}")
            elif opcion == "4":
                documento_id = numero("ID de documento: ")
                if si_no("¿Revisaste el documento y su correspondencia con el pasajero y el viaje?"):
                    bd.validar_documento(sesion, documento_id)
                    print("Documento validado.")
            elif opcion == "5":
                bd.marcar_lista(sesion, numero("ID de reserva: "))
                print("Reserva lista para viajar.")
            elif opcion != "6":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


def menu_liquidaciones(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "4":
        opcion = mostrar_opciones(("Consultar comisiones", "Generar liquidación de un mes cerrado",
                                   "Consultar liquidaciones", "Volver"), "COMISIONES Y LIQUIDACIONES")
        try:
            if opcion == "1":
                mostrar(bd.comisiones(sesion))
            elif opcion == "2":
                liquidacion = bd.generar_liquidacion(
                    sesion, numero("ID de agente: "), input("Período (AAAA-MM): ").strip(),
                )
                print(f"Liquidación registrada. ID {liquidacion}.")
            elif opcion == "3":
                mostrar(bd.liquidaciones(sesion))
            elif opcion != "4":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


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


def menu_agente(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "10":
        opcion = mostrar_opciones(("Registrar cliente", "Destinos", "Paquetes", "Crear reserva",
                                   "Reservas asignadas e historial", "Registrar pago",
                                   "Documentos", "Mis comisiones",
                                   "Cancelar reserva pendiente", "Cerrar sesión"), "AGENTE DE VENTAS")
        try:
            if opcion == "1":
                registrar(bd, sesion)
            elif opcion == "2":
                ver_destinos(bd, sesion)
            elif opcion == "3":
                ver_paquetes(bd, sesion)
            elif opcion == "4":
                crear_reserva(bd, sesion, True)
            elif opcion == "5":
                ver_reservas(bd, sesion)
            elif opcion == "6":
                # IA: una sola opción admite tanto abonos como el saldo total.
                reserva_id = numero("ID de reserva: ")
                detalle = bd.detalle_reserva(sesion, reserva_id)
                print(f"Saldo pendiente: {pesos(detalle['saldo'])}")
                entrada = input("Monto en CLP (Enter para pagar todo el saldo): ").strip()
                monto = int(entrada) if entrada else None
                estado = bd.registrar_pago(sesion, reserva_id, monto)
                print(f"Pago registrado. Estado {estado}.")
            elif opcion == "7":
                menu_documentos(bd, sesion)
            elif opcion == "8":
                mostrar(bd.comisiones(sesion))
                agente = bd.identidad(sesion)
                print(f"Comisiones pendientes de liquidar: {pesos(agente.comisiones_acumuladas)}.")
            elif opcion == "9":
                cancelar_reserva(bd, sesion)
            elif opcion != "10":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


def menu_cliente(bd: BaseDatos, sesion: str) -> None:
    opcion = ""
    while opcion != "6":
        opcion = mostrar_opciones(("Destinos", "Paquetes y precios", "Solicitar reserva",
                                   "Mis reservas, pagos y documentos requeridos",
                                   "Cancelar reserva pendiente", "Cerrar sesión"), "CLIENTE")
        try:
            if opcion == "1":
                ver_destinos(bd, sesion)
            elif opcion == "2":
                ver_paquetes(bd, sesion)
            elif opcion == "3":
                crear_reserva(bd, sesion, False)
            elif opcion == "4":
                ver_reservas(bd, sesion)
            elif opcion == "5":
                cancelar_reserva(bd, sesion)
            elif opcion != "6":
                print("Opción no válida.")
        except ERRORES_OPERACION as error:
            mostrar_error(error)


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


if __name__ == "__main__":
    raise SystemExit(ejecutar())
