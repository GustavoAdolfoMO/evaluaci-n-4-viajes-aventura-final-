# Viajes Aventura Final

Aplicación de consola para TI3021, Evaluación Sumativa 4 de INACAP. Gestiona el catálogo turístico, la venta de reservas, la documentación de viajeros y la operación financiera básica.

## Ejecutar

Requiere Python 3.11 o superior. La versión fue probada en macOS con Python 3.13.3, bcrypt 4.3.0 y cryptography 51.0.1.

Desde una terminal en esta carpeta, en Windows, macOS o Linux:

```bash
python -m pip install -r requirements.txt
python programa_general.py
```

En los equipos que usan `python3`, sustituye `python` por ese comando. En Windows también puedes usar `py -3`. Se recomienda instalar las dependencias dentro de un entorno virtual para evitar conflictos con otros proyectos.

El programa crea automáticamente `datos/viajes_aventura.db`, sus tablas y la clave Fernet si es una instalación nueva. La primera ejecución solicita los datos del único administrador inicial. Usa una terminal interactiva para que getpass pueda ocultar la contraseña. Después de crear el administrador, registra al menos un agente para poder recibir reservas.

## Operación

| Perfil | Acciones principales |
|---|---|
| Administrador | Registrar agentes, consultar usuarios, CRUD de destinos, gestionar proveedores y servicios, paquetes, historial y cancelación de reservas pendientes, pagos, liquidaciones y bitácora. |
| Agente de ventas | Registrar clientes, consultar catálogo, reservar en nombre del cliente, registrar pagos de las reservas asignadas, validar documentos y consultar comisiones. |
| Cliente | Registro público, consulta de destinos y paquetes, solicitud, historial y cancelación de reservas propias pendientes. |

El administrador crea dos destinos disponibles como mínimo, registra un proveedor y uno o más servicios y luego arma un paquete con fechas, cupos y margen. El cliente solicita una reserva pendiente y el sistema bloquea sus plazas. Las solicitudes directas se asignan al agente de menor ID; si el agente crea una reserva, queda asignado a ella.

En el menú del agente, **Registrar pago** permite introducir un monto parcial o pulsar Enter para completar el saldo. La confirmación genera automáticamente deudas y comisión. Para marcar la reserva lista para viajar, debe estar pagada y todos los documentos exigidos deben estar validados y vencer después del regreso. El pasaje también requiere inicio de vigencia igual o anterior a la salida. Las liquidaciones se generan por mes cerrado.

## Seguridad y datos

- bcrypt con costo 12 y salt individual. Se acepta contraseña de al menos 10 caracteres y hasta 72 bytes UTF-8. Se permiten tres intentos por invocación del procedimiento de inicio de sesión.
- La clave Fernet se guarda por defecto en `~/.viajes_aventura_final/clave_fernet.key` (fuera del proyecto). En macOS y Linux se crea con permisos 600. En Windows queda sujeta a los permisos de acceso de la carpeta del usuario.
- Para una instalación independiente, se puede definir `VIAJES_ARCHIVO_CLAVE` con una ruta a un archivo de clave privado fuera del repositorio. Guarda una copia de la clave en un lugar privado separado de la base. Si existen documentos y falta la clave, el sistema detiene la apertura. Al reabrir comprueba la clave contra un folio existente.
- Si cambias de equipo, conserva la base y restaura la misma clave en la ruta privada correspondiente. Perder la clave impide recuperar los folios. El acceso directo al archivo SQLite y a la clave depende de los permisos del sistema operativo.
- El archivo .gitignore excluye bases, claves y archivos locales. Los datos reales y las claves nunca deben publicarse.

Referencias verificadas de las bibliotecas:

- [bcrypt 5.0.0 en PyPI](https://pypi.org/project/bcrypt/5.0.0/) (instalación, salt, hash y límite de bytes).
- [Instalación de cryptography 51](https://cryptography.io/en/51.0.0/installation/) y [Fernet](https://cryptography.io/en/51.0.0/fernet/) (generación de clave, cifrado, autenticación y recuperación).

## Evidencias y defensa

- [Reutilización de código y comparaciones](evidencias/REUTILIZACION_DE_CODIGO.md)
- [Evidencias del uso de IA y cambios en los documentos](evidencias/EVIDENCIAS_USO_IA.md)
- [Resultados de pruebas](evidencias/RESULTADOS_PRUEBAS.md)

Para repetir las pruebas automatizadas con bases temporales y datos ficticios:

```bash
python evidencias/pruebas_final.py -v
```

La aplicación se inicia únicamente con `programa_general.py`. La carpeta de evidencias contiene documentación y la suite de verificación.
