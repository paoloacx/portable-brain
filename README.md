<img src="docs/portable-brain.png" alt="" width="132" align="right">

# Portable Brain

Portable Brain prepara instrucciones y permite revisar una copia portable de recuerdos,
instrucciones personales y trabajos para llevarla de un asistente de IA a otro. La web no
extrae por sí misma datos de cuentas ni importa memoria en un proveedor. Una copia
contiene datos y declaraciones, no permisos transferibles ni trabajos activos.

Beta pública: <https://portablebrain.mirloapps.es/>

## Qué hace

- **Versión fácil ES/EN (`/facil.html` y `/easy.html`):** guía en 3 pasos sin tecnicismos
  ni analítica para personas no técnicas que quieren guardar una copia, cambiar de IA o
  explorar qué sabe su asistente, con copia en un clic y preguntas frecuentes.
- **Dos entradas públicas ES/EN:** construir una copia organizada con el asistente actual
  o preparar un traslado a otro. La primera genera una petición; no crea ni mantiene el
  archivo por sí misma.
- **Guía de exportación** con fuentes, inventario, exclusiones y huecos. El asistente de
  origen debe producir el JSON dentro de sus capacidades y reglas.
- **Lector web local:** formato, IDs, referencias y dependencias; revisión y selección;
  JSON, texto o compartir con la guía incluida. No sube el contenido, no conserva el
  paquete tras recargar y deja la activación vacía. Guardar un archivo no confirma su
  entrega al destino.
- **Acuse opcional** comparado con la copia exacta preparada: estructura, IDs, estados,
  huellas de texto y huecos declarados. Una coincidencia no demuestra lectura profunda,
  memoria permanente ni ejecución.
- **MCP público de solo lectura:** guía de exportación, guía de recepción, acuerdo de
  continuidad, esquema y ejemplo ficticio. No es un transportador de copias privadas.
- **Perfil de continuidad** con seis secciones, revisiones y siguiente exportación. Se
  incluye en las instrucciones; su cumplimiento por un asistente receptor no está
  demostrado.

La web publicada incorpora el recorrido de una sola página, los dos caminos y el acuerdo
de continuidad. No confundir la versión de la web (`0.1.3-draft`) con la del paquete raíz
(`0.1.0-draft`) ni con las versiones de acuse.

## Cómo ejecutar en local

Requisitos: Python 3.9 o superior y, para la web, Node.js 20 o superior.

```sh
# Núcleo Python y sus pruebas, desde la raíz del repositorio
python3 -m unittest discover -p "test_*.py" -v

# Web: dependencias, reconstrucción y pruebas, desde web/
cd web
npm ci
npx playwright install chromium
python3 restore-artifacts.py
npm test
```

`python3 restore-artifacts.py` reconstruye `web/site` desde `web/sources/` y
`web/overlays/`, que son archivos de texto normales: lo que se despliega se puede leer y
revisar en el diff. No es un comando de despliegue. Las pruebas de navegador guardan
capturas en un directorio temporal; se puede cambiar con `BRAIN_SHOTS`. Las tareas están
en el `Makefile` (`make test`, `make build`, `make deploy-check`). Entorno completo,
pruebas privadas y estilo: [CONTRIBUTING.md](CONTRIBUTING.md). Despliegue y comprobaciones
del sitio publicado: [DEPLOY.md](DEPLOY.md).

## Núcleo local, separado de la web

El núcleo Python/Qt mantiene su formato raíz `0.1.0-draft`, la revisión y edición local, la
conservación recuperable y las simulaciones sin efectos. Sus comprobaciones son locales,
no una certificación de proveedores. Su contrato no cambia al de la web.

El adaptador privado MCP stdio tiene pruebas locales de protocolo, conservación,
recuperación y alcance de un paquete. No está conectado a un asistente nativo ni desplegado
como servicio público; no implica memoria del proveedor. Ver
[alcance privado](web/PRIVATE-MCP.md).

## Límites conocidos

No hay migración automática, exportación íntegra de memoria o historial nativos,
persistencia universal, sincronización entre agentes ni corte operativo sin duplicados.
Tampoco hay un ejecutor universal de trabajos. La recepción privada nativa MCP, el recorrido
completo de continuidad y el uso nativo de archivos y compartir en iPhone y Android no están
implementados.

Los formatos son borradores propios, no un estándar adoptado. Las pruebas usan contenido
ficticio: una lectura y devolución correctas no demuestran memoria permanente del
proveedor ni permisos.

## Documentación

- [PLAN.md](PLAN.md): hoja de ruta, con lo disponible y lo pendiente separados.
- [COMPATIBILIDAD.md](COMPATIBILIDAD.md): matriz observada y límites por operación.
- [web/README.md](web/README.md): formatos, reconstrucción, pruebas y alcance de la web.
- [FLUJO-DE-TRASPASO.md](FLUJO-DE-TRASPASO.md) y [plantilla](templates/TRASPASO.md):
  objetivo del relevo y controles propuestos; no ejecución automática.
- [Casos y pruebas](CASOS-Y-PRUEBAS.md), [paquete raíz](PAQUETE-MINIMO.md),
  [comprobador](COMPROBADOR.md), [revisión](REVISION-DE-IMPORTACION.md),
  [conservación](CONSERVACION-LOCAL.md), [simulación](SIMULACION.md) y
  [corte simulado](CORTE-SIMULADO.md): contratos y ensayos del prototipo.
- [Origen y vigencia](ORIGEN-Y-VIGENCIA.md) y [accesos](ACCESOS-Y-VAULT.md): declaraciones
  y preparación local; no autenticación ni autorización importadas.
- [Interfaz](INTERFAZ-LOCAL.md) y [empaquetado](EMPAQUETADO-LOCAL.md): alcance del
  desarrollo de escritorio.
- [Contribuir](CONTRIBUTING.md), [seguridad](SECURITY.md) y [cambios](CHANGELOG.md).

No guardar datos personales, credenciales, sesiones ni registros privados de proveedores en
este repositorio.

## Analítica opcional en las páginas públicas

GA4 `G-3V2RL7W2WC` mide solo las páginas públicas de presentación, guía de traslado,
cerebro propio y privacidad, y solo tras consentimiento explícito. Aceptar y rechazar son
igual de accesibles, y el permiso se puede retirar, en español y en inglés. Las pantallas
de copia local y de acuse no se miden y conservan su CSP estricta. La medición mejorada
está desactivada. No se envían contenidos de paquetes, nombres de archivo, formularios,
parámetros de URL ni fragmentos. El consentimiento y las cookies propias `_pb_ga` caducan
en 180 días como máximo. Ver las páginas públicas de privacidad.

## Licencia

El código se publica con licencia MIT. El texto completo y el titular están en
[LICENSE](LICENSE). Las dependencias, los servicios de terceros y los datos de cada persona
no forman parte de esa licencia.
