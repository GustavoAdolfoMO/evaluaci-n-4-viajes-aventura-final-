# Resultados de pruebas

## Entorno y datos

- macOS, Python 3.13.3, bcrypt 5.0.0, cryptography 51.0.1.
- Pruebas automatizadas ejecutadas con el intérprete existente de EVA4 y bases nuevas en directorios temporales. El archivo de clave Fernet también fue temporal y externo al proyecto.
- La suite adapta las pruebas de regresión de Viajes_Aventura, desarrolladas previamente con IA. En los fixtures se reduce el coste de bcrypt a 4 para acelerar pruebas de reglas de negocio; se generan sales distintas. El caso 05 y la pseudoterminal usan coste real 12, como el programa.
- Comando reproducible desde la carpeta final con las dependencias instaladas: `python evidencias/pruebas_final.py -v`.

## Resultado

**29 de 29 pruebas automatizadas aprobadas**, más ejecución interactiva real en una copia independiente con los cuatro módulos Python y una clave privada temporal.

| Casos | Operaciones verificadas | Resultado |
|---|---|---|
| 01–05 | Registro, sesión, duplicados, credenciales inválidas, validación de campos, BLOB, salt y coste 12 | Aprobado |
| 06–08 | Permisos por rol, propietario y agente asignado; SQL parametrizado | Aprobado |
| 09–12 | CRUD de destinos, relaciones protegidas, proveedores, servicios polimórficos, paquetes, fechas, precio y eliminación | Aprobado |
| 13–17 | Cupos, cancelación, abonos, saldo total, deudas, comisión, margen en detalle e historial congelado | Aprobado |
| 18–19 | Pagos a proveedores y liquidación mensual sin duplicados | Aprobado |
| 20–22 | Documento vencido, faltante, pasaje con vigencia límite, cifrado, recuperación y bloqueo de viaje | Aprobado |
| 23–25 | Persistencia, claves foráneas, rollback si falla la comisión y concurrencia por el último cupo | Aprobado |
| 26–27 | Tres intentos, menús por rol, asignación al primer agente y segundo administrador rechazado | Aprobado |
| 28–29 | Persistencia de clave, permisos POSIX, clave ausente e incorrecta, auditoría sin secretos, token manipulado y objeto Usuario | Aprobado |

## Salida real automatizada

```text
test_01_registro_y_login (__main__.PruebasSistema.test_01_registro_y_login) ... ok
test_02_usuario_duplicado (__main__.PruebasSistema.test_02_usuario_duplicado) ... ok
test_03_credenciales_incorrectas (__main__.PruebasSistema.test_03_credenciales_incorrectas) ... ok
test_04_campos_vacios_correo_y_confirmacion (__main__.PruebasSistema.test_04_campos_vacios_correo_y_confirmacion) ... ok
test_05_bcrypt_blob_y_sales_distintas (__main__.PruebasSistema.test_05_bcrypt_blob_y_sales_distintas) ... ok
test_06_permisos_en_operaciones (__main__.PruebasSistema.test_06_permisos_en_operaciones) ... ok
test_07_reserva_de_otro_cliente_y_agente (__main__.PruebasSistema.test_07_reserva_de_otro_cliente_y_agente) ... ok
test_08_sql_trata_caracteres_como_dato (__main__.PruebasSistema.test_08_sql_trata_caracteres_como_dato) ... ok
test_09_destino_crud (__main__.PruebasSistema.test_09_destino_crud) ... ok
test_10_protege_destino_con_dependencias (__main__.PruebasSistema.test_10_protege_destino_con_dependencias) ... ok
test_11_proveedores_servicios_y_calculo_polimorfico (__main__.PruebasSistema.test_11_proveedores_servicios_y_calculo_polimorfico) ... ok
test_12_paquete_precio_fecha_y_eliminacion (__main__.PruebasSistema.test_12_paquete_precio_fecha_y_eliminacion) ... ok
test_13_reserva_y_bloqueo_de_cupos (__main__.PruebasSistema.test_13_reserva_y_bloqueo_de_cupos) ... ok
test_14_cancelar_retorna_cupos (__main__.PruebasSistema.test_14_cancelar_retorna_cupos) ... ok
test_15_abonos_e_importes_invalidos (__main__.PruebasSistema.test_15_abonos_e_importes_invalidos) ... ok
test_16_confirmacion_cupos_deuda_y_comision_unicos (__main__.PruebasSistema.test_16_confirmacion_cupos_deuda_y_comision_unicos) ... ok
test_17_reserva_conserva_condiciones_historicas (__main__.PruebasSistema.test_17_reserva_conserva_condiciones_historicas) ... ok
test_18_pago_proveedor_y_exceso (__main__.PruebasSistema.test_18_pago_proveedor_y_exceso) ... ok
test_19_liquidacion_mensual_y_comision_asignada (__main__.PruebasSistema.test_19_liquidacion_mensual_y_comision_asignada) ... ok
test_20_documento_vencido_y_limite_estricto (__main__.PruebasSistema.test_20_documento_vencido_y_limite_estricto) ... ok
test_21_documento_faltante_o_sin_validacion (__main__.PruebasSistema.test_21_documento_faltante_o_sin_validacion) ... ok
test_22_lista_para_viajar_y_folio_cifrado (__main__.PruebasSistema.test_22_lista_para_viajar_y_folio_cifrado) ... ok
test_23_persistencia_y_foreign_keys (__main__.PruebasSistema.test_23_persistencia_y_foreign_keys) ... ok
test_24_rollback_si_falla_la_comision (__main__.PruebasSistema.test_24_rollback_si_falla_la_comision) ... ok
test_25_concurrencia_ultima_plaza (__main__.PruebasSistema.test_25_concurrencia_ultima_plaza) ... ok
test_26_intentos_y_menus_por_rol (__main__.PruebasSistema.test_26_intentos_y_menus_por_rol) ... ok
test_27_asignacion_sencilla_y_solo_un_administrador (__main__.PruebasSistema.test_27_asignacion_sencilla_y_solo_un_administrador) ... ok
test_28_clave_folio_persistente_y_auditoria_sin_secretos (__main__.PruebasSistema.test_28_clave_folio_persistente_y_auditoria_sin_secretos) ... ok
test_29_credencial_objeto_y_token_alterado (__main__.PruebasSistema.test_29_credencial_objeto_y_token_alterado) ... ok

----------------------------------------------------------------------
Ran 29 tests in 2.687s

OK
```

## Prueba de referencia de programas anteriores

Se extrajeron por AST las funciones de login de EVA3 para evitar ejecutar menús de importación. Se importaron las clases de pooecotech sin escribir bytecode y se redirigió su conexión SQLite a una base temporal. El security.py de EVA4 se probó con una clave Fernet efímera. Las bases originales no se abrieron para escritura.

Salida real:

```text
REF-01: login propio, registro, hash y acceso correctos.
REF-02: EVA3, tablas, registro persistente, ingreso y cierre del menú correctos.
REF-03/04: Persona y Empleado, inicialización, acceso y herencia correctos.
REF-05/06: Usuario y Administrador, bcrypt, permiso y menú correctos.
REF-07: conexión pooecotech, tablas, FK, escritura y recuperación correctas.
REF-08: EVA4 previa, Fernet cifra y recupera el folio correctamente.
```

## Ejecución real de consola y prueba de reinicio

Se copiaron exclusivamente los cuatro módulos a un directorio temporal. Se ejecutó programa_general.py desde otro directorio en una pseudoterminal con dependencias instaladas. Se verificó el ocultamiento del texto de las contraseñas, los tres rechazos en un procedimiento de login, registro de agente y cliente, creación/modificación/lectura/eliminación de destino, rechazo de fecha inválida, creación de proveedor, servicio y paquete de dos destinos, reserva de una plaza, abono parcial y saldo completo desde una sola opción, registro y validación de pasaporte y estado Lista para viajar. Al reiniciar se recuperaron las cuentas y la reserva, y un segundo reinicio recuperó el folio original mediante Fernet.

Salida real:

```text
Terminal desde otro directorio: alta inicial, contraseñas ocultas, tres roles, errores, CRUD, paquete, reserva, cobro y documentos.
Reinicio: conserva cuentas, itinerario, claves y reserva, sin recrear el administrador.
Reinicio: Fernet recupera el folio con la clave persistida fuera del proyecto.
```

**Límite de la verificación:** ejecución local en macOS; Windows y Linux requieren comprobación directa. Los datos fueron ficticios y quedaron en los directorios temporales, fuera de la carpeta de entrega.
