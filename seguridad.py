"""Autenticación, permisos y protección de folios."""

import getpass
import os
import re
import warnings
from pathlib import Path

import bcrypt
from cryptography.fernet import Fernet, InvalidToken

ADMIN = "Administrador"
AGENTE = "Agente de ventas"
CLIENTE = "Cliente"
ROLES = (ADMIN, AGENTE, CLIENTE)
RUTA_CLAVE = Path.home() / ".viajes_aventura_final" / "clave_fernet.key"
LIMITE_INTENTOS = 3


def leer_secreto(mensaje: str) -> str:
    # Reutilización EVA3, login_con_bycript.py: getpass oculta lo escrito. Si la terminal no puede ocultarlo, no leemos.
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass(mensaje)
        except getpass.GetPassWarning as error:
            raise ValueError("Usa una terminal interactiva para ingresar la contraseña.") from error


def validar_correo(correo: str) -> str:
    correo = correo.strip()
    if len(correo) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+", correo):
        raise ValueError("Ingresa un correo válido.")
    return correo


def validar_registro(nombre: str, usuario: str, correo: str) -> tuple:
    nombre, usuario = nombre.strip(), usuario.strip().lower()
    if not nombre or len(nombre) > 120:
        raise ValueError("El nombre debe tener entre 1 y 120 caracteres.")
    if not re.fullmatch(r"[a-z0-9_.-]{3,40}", usuario):
        raise ValueError("El usuario requiere de 3 a 40 letras ASCII, dígitos o ._-")
    return nombre, usuario, validar_correo(correo)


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


# Huella sin cuenta asociada para que un usuario inexistente también use bcrypt.
_HASH_AUXILIAR = bcrypt.hashpw(os.urandom(32), bcrypt.gensalt())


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


def exigir_rol(rol: str, permitidos: tuple) -> None:
    if rol not in permitidos:
        raise PermissionError("Esta operación requiere otro rol.")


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


def cifrar_folio(folio: str, fernet: Fernet) -> bytes:
    """Reutilización de security.py (EVA4 con IA): Fernet cifra datos recuperables."""
    folio = folio.strip()
    if not 1 <= len(folio) <= 120:
        raise ValueError("El folio debe tener entre 1 y 120 caracteres.")
    return fernet.encrypt(folio.encode("utf-8"))


def descifrar_folio(token: bytes, fernet: Fernet) -> str:
    """Comprueba integridad con la clave y recupera los bytes originales."""
    try:
        return fernet.decrypt(token).decode("utf-8")
    except InvalidToken as error:
        raise ValueError("El folio no se pudo autenticar con la clave configurada.") from error
