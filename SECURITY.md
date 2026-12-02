# Seguridad

Este documento explica cómo informar de un problema de seguridad en Portable
Brain y qué se considera, y qué no, un fallo de este repositorio.

## Cómo informar

Usa el canal privado de GitHub cuando el repositorio lo tenga activado: pestaña
**Security** → **Report a vulnerability** (avisos de seguridad del repositorio).
Ese canal mantiene el informe privado hasta que exista una corrección. Si el
repositorio aún no ofrece ese canal, abre un issue sin detalles técnicos
sensibles y pide un contacto privado.

Incluye lo que puedas de esto:

- versión o commit (`git log -1`), sistema y navegador o versión de Python;
- qué esperabas y qué ocurrió, con pasos mínimos;
- datos **ficticios** que reproduzcan el caso, nunca un paquete real;
- si el problema afecta a la web publicada o solo a la ejecución local.

Este no es un proyecto comercial y no hay un plazo de respuesta garantizado. Se
agradece la divulgación coordinada: espera a una corrección o a una respuesta
antes de publicar el detalle.

## Alcance

Entra en el alcance:

- **Web pública** en https://portablebrain.mirloapps.es/ : páginas ES/EN, el
  worker, la reconstrucción de `web/site` y la analítica opcional (consentimiento,
  retirada y cookies `_pb_ga`).
- **MCP público de solo lectura**: cinco herramientas/recursos (guía de
  exportación, guía de recepción, acuerdo de continuidad, esquema y ejemplo
  ficticio). Cualquier vía que permita transportar paquetes privados o modificar
  datos entra en el alcance.
- **Núcleo Python y prototipo Qt** de la raíz: comprobador, revisión/edición,
  conservación local recuperable, simulaciones y preflight de accesos.
- **Adaptador MCP privado stdio** (`web/private-mcp.mjs`): conservación en disco
  y alcance de un solo paquete, aunque solo se ejecuta en local y no está
  desplegado como servicio.

## Lo que no es un fallo de este repositorio

Estas cosas están documentadas como límites conocidos, no como vulnerabilidades:

- Que el asistente de destino no cumpla el acuerdo de continuidad, no recuerde
  entre conversaciones o no ejecute un trabajo: no hay memoria del proveedor ni
  ejecutor universal implementados.
- Que no exista migración automática, exportación íntegra de memoria/historial
  nativos, sincronización entre agentes ni corte operativo sin duplicados.
- Que la web no suba contenido, no guarde paquetes tras recargar, no autentique
  el origen de un archivo y no convierta un recibo en prueba de entrega.
- Que una extracción sea parcial o que las fuentes excluidas no se recuperen.
- Que la analítica mida visitas **después** de un consentimiento explícito, o
  que no mida las pantallas de copia local y recibo.
- Los límites anunciados (5 MB, 2.000 elementos, estados y activación vacía).
- La falta de instaladores firmados de escritorio, de validación en
  Windows/macOS o de prueba en iPhone/Android reales.
- El comportamiento de modelos de terceros, la facturación o los términos de
  Claude, ChatGPT, Cloudflare u otros proveedores.
- Datos ficticios de ejemplos, capturas y pruebas manuales ya registradas.

Si dudas si algo es un fallo, informa igualmente: es preferible revisarlo a
dejarlo sin reportar. Para el estado declarado del producto, consulta
[README.md](README.md), [COMPATIBILIDAD.md](COMPATIBILIDAD.md) y
[web/PRIVATE-MCP.md](web/PRIVATE-MCP.md).
