# Diagramas del sistema Viajes Aventura

Esta carpeta contiene los diagramas de:

- [Diagrama de clases](./diagrama_clases.mmd)
- [Diagrama de casos de uso](./diagrama_casos_uso.mmd)

Los archivos `.mmd` utilizan Mermaid y pueden visualizarse en GitHub, VS Code con una extensión compatible o en herramientas web de Mermaid.

## Diagrama de clases

```mermaid
flowchart LR
    Persona["Persona"]
    Usuario["Usuario"]
    Administrador["Administrador"]
    Agente["Agente de ventas"]
    Cliente["Cliente"]
    Destino["Destino"]
    Servicio["Servicio turístico"]
    Paquete["Paquete turístico"]
    Reserva["Reserva"]
    Documento["Documento"]
    Pago["Pago"]

    Persona --> Usuario
    Usuario --> Administrador
    Usuario --> Agente
    Usuario --> Cliente
    Destino --> Servicio
    Proveedor --> Servicio
    Paquete --> Destino
    Paquete --> Servicio
    Cliente --> Reserva
    Agente --> Reserva
    Paquete --> Reserva
    Reserva --> Pago
    Reserva --> Pasajero
    Pasajero --> Documento
```

El diagrama completo se encuentra en `diagrama_clases.mmd`, e incluye atributos, métodos, herencia, composición y relaciones de persistencia.
