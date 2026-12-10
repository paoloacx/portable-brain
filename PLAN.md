# Hoja de ruta de Portable Brain

Esta hoja de ruta separa lo ya disponible de lo pendiente. Lo pendiente describe objetivos técnicos, no compromisos de fecha.

## Base disponible

- [x] Formato legible `0.1.0-draft` (núcleo Python) y `0.1.3-draft` (web), ejemplos ficticios y plantillas.
- [x] Núcleo Python (`0.1.0-draft`): validación de esquema, revisión/selección, conservación local recuperable, procedencia declarativa y preflight simulado de accesos.
- [x] Simulación local de horarios `DAILY`/`WEEKLY`, estados, omisiones, deduplicación, corte y vuelta atrás (sin efectos externos).
- [x] Prototipo de escritorio Qt en Linux: vistas de contexto y tareas, edición acotada y exportación de copias nuevas.
- [x] Web pública ES/EN en `portablebrain.mirloapps.es`: guía sencilla (`/facil.html`, `/easy.html`), preparación con el asistente actual, traslado a otro asistente, lector local, selector, comparador de revisiones (`/diff.html`), acuse opcional y descarga empaquetada en `.zip`.
- [x] Buscador/filtros locales, aviso heurístico de posibles datos sensibles y petición de reparación JSON en un clic en `/copy.html`.
- [x] MCP público de solo lectura (cinco recursos/herramientas) y adaptador MCP privado `stdio` probado en local con datos ficticios.

## 1. Continuidad de principio a fin

- [ ] Completar exportación y entrega en destinos reales sin convertir resúmenes o cobertura parcial en «todo transferido».
- [ ] Verificar un archivo organizado recuperable en destino, su índice y revisión, y recuperarlo después fuera del contexto inicial cuando la plataforma lo permita.
- [ ] Confirmar correcciones, actualizar el registro y exportar una nueva instantánea desde el archivo mantenido con IDs estables, estados actuales y huecos explícitos.
- [ ] Registrar por separado trabajos seleccionados y autorizados, leer de vuelta su configuración real y preservar pausa, completado y cancelación.
- [ ] Probar falta de permisos, estado incierto, pausa, recuperación y corte entre dos destinos sin duplicados.

## 2. Cliente de escritorio puente (macOS y Windows) y MCP privado

- [x] Adaptador MCP privado `stdio`: separación fuente/receptor, ID y huella fijos, alcances separados de lectura y acuse, y fallo cerrado sin configuración válida.
- [ ] Cliente ligero para macOS y Windows que actúe como bóveda local única y puente MCP hacia asistentes de escritorio, evitando copias sueltas en carpetas distintas.
- [ ] Firma/notarización, instalación limpia, accesibilidad y desinstalación sin pérdida de archivos (los archivos siguen siendo legibles si se deja de usar la app).
- [ ] Bandeja de aprobación visual de cambios propuestos por asistentes antes de escribir en la copia local.

## 3. Compatibilidad y revisión

- [ ] Pruebas reales en iPhone (Safari) y Android (Chrome) para guardar, abrir, adjuntar y compartir archivos.
- [ ] Ampliar la matriz de [COMPATIBILIDAD.md](COMPATIBILIDAD.md) con ensayos reproducibles documentando versión, entrada ficticia, resultado y límites.
- [ ] Confirmar vigencia y autoría cuando exista evidencia suficiente (las etiquetas y huellas por sí solas no autentican al origen).

## 4. Extensiones opcionales

- [ ] Sincronización opcional elegida por la persona con resolución explícita de conflictos; el formato seguirá funcionando 100 % en local.
- [ ] Reducir pasos manuales mediante conectores MCP allí donde los asistentes ofrezcan soporte real.

La guía de continuidad `brain-continuity/0.1-draft` propone seis secciones (índice, instrucciones, contexto, trabajos, accesos y cambios). Reutiliza campos e IDs del paquete sin añadir un esquema nuevo ni programar mantenimiento automático.
