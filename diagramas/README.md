# Diagramas UML de Viajes Aventura Final

Las imágenes PNG de alta resolución están preparadas para visualización en el informe o la presentación.

- [Casos de uso (PNG)](./diagrama_casos_uso.png) · [Fuente Mermaid editable](./diagrama_casos_uso.mmd)
- [Clases (PNG)](./diagrama_clases.png) · [Fuente Mermaid editable](./diagrama_clases.mmd)

## Casos de uso

Se organizan por administrador (azul), agente (verde) y cliente (naranjo). La sección morada detalla las relaciones UML de los procesos.

- `«include»` indica un comportamiento obligatorio, por ejemplo, verificar cupos al crear una reserva.
- `«extend»` indica un comportamiento condicional, por ejemplo, confirmar la reserva cuando el saldo llega a cero. La flecha apunta al caso base Registrar pago.
- Los casos comunes se repiten por vista para facilitar la lectura.

## Clases

Se distinguen identidad (azul), catálogo (verde), ventas (naranjo) y persistencia (morado). Las relaciones se indican con triángulos, rombos, asociaciones y dependencias, además de multiplicidades como 1, 0..* y 1..*. Los cuadros identificados como referencia repiten una clase del mismo modelo para reducir los cruces de líneas. Se muestran atributos y métodos principales.

Los PNG tienen una disposición manual para el documento. Los archivos Mermaid contienen los mismos casos y relaciones y se pueden editar en un editor compatible con Mermaid. Las imágenes se pueden abrir directamente sin instalar extensiones.
