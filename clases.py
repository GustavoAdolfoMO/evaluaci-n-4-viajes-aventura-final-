"""Objetos del negocio y reglas que no dependen de SQLite."""

from abc import ABC, abstractmethod
from datetime import date

from seguridad import ADMIN, AGENTE, CLIENTE, verificar_contrasena

PENDIENTE = "Pendiente"
CONFIRMADA = "Confirmada"
LISTA = "Lista para viajar"
CANCELADA = "Cancelada"
TIPOS_DOCUMENTO = (
    "Carnet de identidad", "Pasaporte", "Licencia de conducir", "Pasaje",
)
TIPOS_PROVEEDOR = ("Aerolínea", "Hotel", "Operador turístico", "Transporte")
TIPOS_SERVICIO = ("Vuelo", "Alojamiento", "TourAventura")
# Límites académicos para mantener productos y acumulados en el rango de SQLite.
MAX_MONTO = 10**15
MAX_CUPOS = 10_000


def entero(valor: int, nombre: str, minimo: int = 0, maximo: int = MAX_MONTO) -> int:
    if type(valor) is not int or not minimo <= valor <= maximo:
        raise ValueError(f"{nombre} debe ser un entero entre {minimo} y {maximo}.")
    return valor


def texto(valor: str, nombre: str, maximo: int = 250) -> str:
    if not isinstance(valor, str) or not 1 <= len(valor.strip()) <= maximo:
        raise ValueError(f"{nombre} es obligatorio y admite hasta {maximo} caracteres.")
    return valor.strip()


def porcentaje(monto: int, tasa: int) -> int:
    # Redondeo al peso más cercano. Las mitades se redondean hacia arriba.
    return (monto * tasa + 50) // 100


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


class Administrador(Usuario):
    """Perfil que administra catálogos y cuentas de agentes."""
    rol = ADMIN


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


class Cliente(Usuario):
    """Perfil titular de las reservas."""
    rol = CLIENTE


class Destino:
    """Destino turístico y costo validado mediante encapsulamiento."""
    def __init__(self, id_destino: int | None, nombre: str, pais: str, ciudad: str,
                 descripcion: str, costo_base: int, disponible: bool) -> None:
        self.id: int | None = id_destino
        self.nombre: str = texto(nombre, "Destino", 100)
        self.pais: str = texto(pais, "País", 100)
        self.ciudad: str = texto(ciudad, "Ciudad", 100)
        self.descripcion: str = texto(descripcion, "Descripción", 500)
        self.costo_base = costo_base
        self.disponible: bool = bool(disponible)

    @property
    def costo_base(self) -> int:
        return self.__costo_base

    @costo_base.setter
    def costo_base(self, costo: int) -> None:
        self.__costo_base: int = entero(costo, "Costo del destino")


class Proveedor:
    """Contacto comercial y saldo de cuentas por pagar."""
    def __init__(self, id_proveedor: int | None, nombre: str, tipo: str,
                 correo: str, telefono: str, saldo: int = 0) -> None:
        self.id: int | None = id_proveedor
        self.nombre: str = texto(nombre, "Proveedor", 100)
        if tipo not in TIPOS_PROVEEDOR:
            raise ValueError("Tipo de proveedor desconocido.")
        self.tipo: str = tipo
        self.correo: str = correo
        self.telefono: str = texto(telefono, "Teléfono", 30)
        self.__saldo: int = entero(saldo, "Deuda del proveedor")

    @property
    def saldo(self) -> int:
        return self.__saldo

    def saldo_despues_de_pago(self, monto: int) -> int:
        entero(monto, "Pago al proveedor", 1, self.saldo)
        return self.saldo - monto


class ServicioTuristico(ABC):
    """La clase abstracta obliga a que cada servicio sepa calcular su costo."""

    tipo: str

    def __init__(self, id_servicio: int | None, nombre: str, proveedor_id: int,
                 destino_id: int, tarifa: int, adicional: int,
                 activo: bool = True) -> None:
        self.id: int | None = id_servicio
        self.nombre: str = texto(nombre, "Servicio", 120)
        self.proveedor_id: int = entero(proveedor_id, "Proveedor", 1)
        self.destino_id: int = entero(destino_id, "Destino", 1)
        self.__tarifa: int = entero(tarifa, "Tarifa")
        self.adicional: int = entero(adicional, "Dato adicional")
        self.activo: bool = bool(activo)

    @property
    def tarifa(self) -> int:
        return self.__tarifa

    @abstractmethod
    def calcular_precio(self) -> int:
        """Devuelve el costo del servicio por pasajero en CLP."""
        raise NotImplementedError


class Vuelo(ServicioTuristico):
    """Polimorfismo: suma tarifa y tasas."""
    tipo: str = "Vuelo"

    def calcular_precio(self) -> int:
        return entero(self.tarifa + self.adicional, "Costo de vuelo")


class Alojamiento(ServicioTuristico):
    """Polimorfismo: calcula tarifa por noches."""
    tipo: str = "Alojamiento"

    def calcular_precio(self) -> int:
        noches = entero(self.adicional, "Noches", 1, 365)
        return entero(self.tarifa * noches, "Costo de alojamiento")


class TourAventura(ServicioTuristico):
    """Polimorfismo: suma tarifa y equipamiento."""
    tipo: str = "TourAventura"

    def calcular_precio(self) -> int:
        return entero(self.tarifa + self.adicional, "Costo del tour")


class ComponentePaquete:
    """Copia contractual de un servicio reutilizable seleccionado del catálogo."""

    def __init__(self, servicio: ServicioTuristico) -> None:
        self.servicio_id: int | None = servicio.id
        self.proveedor_id: int = servicio.proveedor_id
        self.destino_id: int = servicio.destino_id
        self.nombre: str = servicio.nombre
        self.tipo: str = servicio.tipo
        self.tarifa: int = servicio.tarifa
        self.adicional: int = servicio.adicional
        self.__costo: int = servicio.calcular_precio()

    def calcular_precio(self) -> int:
        return self.__costo


class PaqueteTuristico:
    """Composición: conserva copias de servicios y reúne destinos del itinerario."""
    def __init__(self, id_paquete: int | None, nombre: str, descripcion: str,
                 destinos: list[Destino], servicios: list[ServicioTuristico],
                 salida: date, regreso: date, cupos: int, ganancia: int,
                 documentos: list[str], activo: bool = True) -> None:
        self.id: int | None = id_paquete
        self.nombre: str = texto(nombre, "Paquete", 120)
        self.descripcion: str = texto(descripcion, "Descripción", 500)
        self.destinos: tuple[Destino, ...] = tuple(destinos)
        self.__componentes: tuple[ComponentePaquete, ...] = tuple(
            ComponentePaquete(servicio) for servicio in servicios
        )
        if len(destinos) < 2 or not servicios:
            raise ValueError("Selecciona al menos dos destinos y un servicio.")
        if regreso < salida:
            raise ValueError("El regreso debe ser igual o posterior a la salida.")
        self.salida: date = salida
        self.regreso: date = regreso
        self.__cupos: int = entero(cupos, "Cupos totales", 1, MAX_CUPOS)
        self.ganancia: int = entero(ganancia, "Recargo (%)", 0, 1000)
        if any(tipo not in TIPOS_DOCUMENTO for tipo in documentos):
            raise ValueError("El paquete contiene un tipo de documento desconocido.")
        self.documentos: tuple[str, ...] = tuple(dict.fromkeys(documentos))
        self.activo: bool = bool(activo)

    @property
    def cupos(self) -> int:
        return self.__cupos

    @property
    def componentes(self) -> tuple[ComponentePaquete, ...]:
        return self.__componentes

    def calcular_costo(self) -> int:
        total = sum(destino.costo_base for destino in self.destinos)
        for componente in self.componentes:
            total += componente.calcular_precio()
        return entero(total, "Costo total por pasajero")

    def calcular_precio(self) -> int:
        costo = self.calcular_costo()
        return entero(costo + porcentaje(costo, self.ganancia),
                      "Precio de venta por pasajero", 1, MAX_MONTO // MAX_CUPOS)

    def cupos_disponibles(self, bloqueados: int, vendidos: int) -> int:
        return entero(self.cupos - bloqueados - vendidos, "Cupos disponibles")


class Pasajero:
    """Identifica a cada viajero de una reserva."""
    def __init__(self, nombre: str, id_pasajero: int | None = None) -> None:
        self.nombre: str = texto(nombre, "Nombre de pasajero", 120)
        self.id: int | None = id_pasajero


class Pago:
    """Representa un cobro positivo registrado por un agente."""
    def __init__(self, monto: int, agente_id: int, fecha: date) -> None:
        self.monto: int = entero(monto, "Monto", 1)
        self.agente_id: int = agente_id
        self.fecha: date = fecha


class Reserva:
    """Conserva pasajeros, precio y transiciones por pago."""
    def __init__(self, id_reserva: int | None, cliente_id: int, paquete_id: int,
                 agente_id: int, pasajeros: list[Pasajero], fecha: date,
                 precio_unitario: int, pagado: int = 0, estado: str = PENDIENTE) -> None:
        self.id: int | None = id_reserva
        self.cliente_id: int = cliente_id
        self.paquete_id: int = paquete_id
        self.agente_id: int = agente_id
        self.pasajeros: list[Pasajero] = pasajeros
        self.fecha: date = fecha
        entero(len(pasajeros), "Cantidad de pasajeros", 1, MAX_CUPOS)
        self.__precio_total: int = entero(precio_unitario * len(pasajeros), "Precio total", 1)
        self.__pagado: int = entero(pagado, "Total pagado", 0, self.precio_total)
        self.estado: str = estado

    @property
    def precio_total(self) -> int:
        return self.__precio_total

    @property
    def saldo(self) -> int:
        return self.precio_total - self.__pagado

    def estado_despues_de_pago(self, pago: Pago) -> str:
        if self.estado != PENDIENTE:
            raise ValueError("Solo se reciben pagos para reservas pendientes.")
        if pago.monto > self.saldo:
            raise ValueError("El pago supera el saldo de la reserva.")
        if pago.monto == self.saldo:
            return CONFIRMADA
        return PENDIENTE


class Documento:
    """Encapsula el folio cifrado y verifica la cobertura de fechas."""
    def __init__(self, id_documento: int | None, pasajero_id: int, tipo: str,
                 folio: bytes, vencimiento: date, inicio_vigencia: date | None,
                 validado: bool, agente_id: int) -> None:
        if tipo not in TIPOS_DOCUMENTO:
            raise ValueError("Tipo de documento desconocido.")
        if tipo == "Pasaje" and (inicio_vigencia is None or inicio_vigencia > vencimiento):
            raise ValueError("El pasaje requiere un período de vigencia válido.")
        self.id: int | None = id_documento
        self.pasajero_id: int = pasajero_id
        self.tipo: str = tipo
        self.__folio: bytes = folio
        self.vencimiento: date = vencimiento
        self.inicio_vigencia: date | None = inicio_vigencia
        self.validado: bool = validado
        self.agente_id: int = agente_id

    @property
    def folio(self) -> bytes:
        return self.__folio

    def vigente_para(self, salida: date, regreso: date) -> bool:
        if self.tipo == "Pasaje":
            return self.inicio_vigencia <= salida and self.vencimiento > regreso
        return self.vencimiento > regreso


class LiquidacionSueldo:
    """Suma sueldo base y comisiones del período."""
    def __init__(self, agente_id: int, periodo: str, sueldo_base: int,
                 comisiones: int) -> None:
        self.agente_id: int = agente_id
        self.periodo: str = periodo
        self.sueldo_base: int = entero(sueldo_base, "Sueldo base")
        self.comisiones: int = entero(comisiones, "Comisiones")

    def calcular_total(self) -> int:
        return entero(self.sueldo_base + self.comisiones, "Liquidación")
