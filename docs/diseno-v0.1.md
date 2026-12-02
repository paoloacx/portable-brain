# Instrucciones, memoria y rutinas portables entre agentes

Diseño · Versión 0.1

Este documento recoge los acuerdos y propone un camino para llevarlos a la práctica. No es una implementación ni una especificación cerrada. El estado actual y el trabajo previsto se siguen en [README.md](../README.md) y [PLAN.md](../PLAN.md).

## Ampliación prioritaria del flujo

Requisito: una vez configurado MCP, el cambio debe ser lo más cercano posible a un clic. La persona entrega al agente antiguo un enlace o instrucciones de exportación, recibe un paquete y lo pasa al nuevo. En el destino elige reactivar todos los trabajos, uno a uno o por bloques. Es un objetivo de experiencia, no una capacidad construida ni garantía para cualquier agente.

Importar contexto no activa trabajos. La selección debe respetar compatibilidad, permisos y límites vigentes, mostrar exclusiones y verificar el corte para evitar duplicados. El recorrido y sus simulaciones se desarrollan en [FLUJO-DE-TRASPASO.md](../FLUJO-DE-TRASPASO.md).

## 1. Propósito

Que una persona pueda cambiar de agente sin empezar de cero ni perder sus instrucciones, recuerdos explícitos y rutinas.

La información debe pertenecer a la persona y poder guardarse en una carpeta local o en una nube elegida por ella. No se busca monetizar el proyecto ni crear otra aplicación de notas. Se busca una metodología comprensible, portable y comprobable.

Este es un diseño original e independiente, planteado desde cero. No documenta ni reproduce la construcción interna de ningún servicio existente.

## 2. Acuerdos y límites

Queda acordado como orientación del proyecto:

- Preparar una metodología para trasladar instrucciones, memoria y rutinas entre agentes.
- Admitir almacenamiento local o en la nube, sin obligar a subir los datos a GitHub.
- Mantener el propósito no comercial.
- Incluir la posibilidad de una utilidad local que facilite el proceso.
- Separar conservar una rutina de dejarla funcionando en el destino.
- No ocultar pérdidas o incompatibilidades durante un traspaso.

La licencia y la distribución del código siguen pendientes; ver [estado actual](../README.md).

Los formatos, nombres de archivos y pasos técnicos de las siguientes secciones son propuestas, no decisiones definitivas.

## 3. Qué se quiere transportar

### Instrucciones

Preferencias de trato, idioma, forma de trabajar, límites y criterios que la persona quiera aplicar con su agente.

### Memoria explícita

Información que la persona haya decidido conservar: contexto, decisiones y antecedentes útiles. Debe poder revisarla, corregirla y borrarla.

No equivale a copiar el aprendizaje interno de un modelo ni estados inaccesibles de un producto. Solo podremos trasladar información que esté disponible y que la persona tenga derecho a usar.

### Rutinas

Acciones que la persona quiera repetir o ejecutar bajo una condición: un recordatorio semanal, una revisión periódica o un aviso ante un evento.

La rutina debe conservar tanto lo que se quiere hacer como las condiciones para hacerlo. Cambiar de agente no debe ampliar sus permisos.

## 4. Los archivos como base

Propuesta: una carpeta que se pueda leer sin el programa del proyecto. Markdown serviría para la parte explicativa; un formato estructurado, todavía por elegir, ayudaría a validar y activar las rutinas.

Una organización posible, no obligatoria:

```text
mi-paquete/
  LEEME.md
  instrucciones.md
  recuerdos.md
  rutinas.json
  traspaso.md
```

El diseño tendrá que fijar una versión de formato y reglas de lectura para que un importador sepa qué entiende y qué no. No basta con que un archivo sea legible: también hay que conservar su significado.

La información importante no debería quedar encerrada en una base de datos que solo pueda abrir la utilidad del proyecto. Si la utilidad deja de existir, los archivos deberían seguir siendo aprovechables.

## 5. Qué sería el programa local

Una ayuda opcional para gestionar esos archivos y preparar el cambio de agente. No sería el lugar del que depende la existencia de los recuerdos.

Podría permitir:

- Elegir una carpeta local o sincronizada.
- Leer y editar su contenido de forma sencilla.
- Detectar campos incompletos o instrucciones contradictorias.
- Preparar una exportación o importación.
- Mostrar qué entiende el agente de destino y qué queda fuera.
- Guiar la conexión de cuentas y la activación de rutinas.
- Comprobar el resultado del traspaso.

Se puede empezar con la metodología y los archivos, sin construir el programa. Si después se desarrolla, debería reducir trabajo manual, no obligar a depender de él.

### Qué significa «local»

Guardar y editar los datos en el ordenador no obliga a enviarlos a GitHub ni a otro almacenamiento remoto. Pero si después se entregan a un agente en la nube, ese uso sí implica una salida de datos.

Por tanto, habrá que distinguir dos objetivos:

1. Archivos guardados localmente, aunque se usen con un agente remoto.
2. Funcionamiento completamente local, que también requiere un agente y un ejecutor locales adecuados.

Lo primero no debe presentarse como si garantizara lo segundo.

## 6. GitHub y nube: opciones, no requisitos

Hay dos cosas diferentes:

- **El método y las plantillas:** podrían compartirse públicamente en el futuro para que otras personas los usen.
- **Los datos de cada persona:** permanecerían privados, donde esa persona elija.

No hace falta publicar los datos personales para distribuir el método. También se podría descargar una plantilla y usarla sin crear una cuenta en GitHub.

La nube podría usarse para almacenar o sincronizar archivos. Eso no activa por sí mismo ninguna rutina. Si se quiere ejecución en la nube, habrá que elegir y conectar un servicio que la realice.

La publicación del código y su licencia siguen siendo decisiones pendientes; la web de uso está publicada. Un propósito no comercial tampoco define automáticamente una licencia: habrá que decidir qué usos se permiten y con qué condiciones.

## 7. Por qué «avísame cada lunes» no se activa solo

La frase conserva una intención. Para que llegue un aviso aunque la persona no abra el chat, tiene que existir algo que lo ejecute en el momento correspondiente.

El destino debe saber, por ejemplo:

- A qué hora y en qué zona horaria.
- Qué debe hacer o decir.
- Por qué canal debe entregar el resultado.
- Qué permisos y accesos necesita.
- Qué hacer si el equipo está apagado o se pierde una ejecución.

Un agente puede entender la frase y no disponer de programación en segundo plano. Otro puede disponer de ella, pero necesitar que se registre la rutina y se autorice el canal.

Un traspaso puede diseñarse para que lo haga. Lo que no puede prometerse es que cualquier agente lo admita por el mero hecho de recibir el archivo.

## 8. Propuesta de definición portable de una rutina

Cada rutina debería conservar, como mínimo:

| Dato | Para qué sirve |
| --- | --- |
| Identificador estable | Reconocer la misma rutina durante un cambio y evitar duplicados. |
| Descripción y acción | Conservar lo que la persona pidió, sin alterar su intención. |
| Horario o condición | Saber cuándo corresponde ejecutarla. |
| Zona horaria | Interpretar el horario y sus cambios estacionales. |
| Canal de entrega | Saber dónde debe llegar el resultado. |
| Dependencias | Identificar cuentas, servicios o recursos necesarios. |
| Permisos y límites | Conservar restricciones; no otorgar accesos por copiar el archivo. |
| Política ante fallos | Decidir si se reintenta, se avisa o se omite una ejecución perdida. |

Ejemplo ficticio:

> Cada lunes a las 09:00, en la zona Europe/Madrid, enviar un recordatorio por el canal elegido. Si no puede ejecutarse, mostrarlo como pendiente en el informe de traspaso.

El estado operativo se registraría aparte: dónde está activada, última ejecución conocida y próxima ejecución comprobada. Un estado exportado de «activa» no prueba que la nueva instalación la haya activado.

## 9. Propuesta de traspaso comprobable

1. **Preparar una copia recuperable.** Conservar la versión anterior antes de transformar archivos.
2. **Revisar el paquete.** Detectar datos incompletos, contradicciones y material que no deba trasladarse.
3. **Comprobar el destino.** Ver qué formatos, programación y canales admite realmente.
4. **Mostrar el resultado previsto.** Separar lo compatible, lo que requiere atención y lo no compatible.
5. **Conectar accesos.** La persona autoriza lo necesario mediante vías seguras. No se incluyen contraseñas ni claves dentro del paquete.
6. **Importar y activar.** Registrar las rutinas donde vayan a ejecutarse, dentro de la autorización disponible.
7. **Verificar.** Consultar el registro creado, comprobar la próxima ejecución y realizar una prueba cuando sea posible y esté autorizada.
8. **Coordinar el cambio.** Elegir el momento de corte y pausar la rutina anterior para evitar avisos duplicados. Si el destino no puede verificarse, no presentar el cambio como terminado.
9. **Entregar un informe.** Mostrar qué se trasladó, qué está activo, qué queda pendiente y qué no se pudo trasladar.

No hay que prometer una transición instantánea sin fallos entre servicios independientes. El diseño deberá decidir cómo reducir tanto los duplicados como los huecos de ejecución y cómo volver atrás si algo falla.

Estados propuestos para cada rutina:

- Conservada, pendiente de activar.
- Activada y verificada en el destino.
- Requiere permiso o conexión.
- No compatible con este destino.
- En pausa o con error por revisar.

## 10. Cómo podría ejecutarse

### Programación del propio agente

Si el producto dispone de programación y permite registrarla de forma adecuada, un adaptador podría hacerlo y comprobar el resultado.

### Ejecutor local

Un proceso local podría encargarse del horario y llamar al agente o entregar un recordatorio. El equipo tendría que estar disponible cuando corresponda, o aplicar una política explícita para ejecuciones perdidas.

### Ejecutor en la nube

Un servicio remoto podría encargarse de la programación. Habría que valorar privacidad, costes, permisos y dependencia de ese proveedor.

Estas son alternativas a evaluar, no componentes ya elegidos.

## 11. Qué papel podría tener MCP

MCP es una opción para que aplicaciones de IA accedan a recursos y herramientas mediante un protocolo común. Podría ayudar a ofrecer los archivos y ciertas acciones de importación o comprobación.

No garantiza por sí mismo que todos los agentes entiendan este formato, que acepten las mismas instrucciones o que ejecuten rutinas en segundo plano. Haría falta comprobar las capacidades de cada destino y desarrollar los adaptadores necesarios.

Por eso el método no debería depender exclusivamente de MCP: una importación de archivos u otras conexiones también podrían ser válidas.

## 12. Privacidad y control propuestos

- Usar ejemplos ficticios en cualquier plantilla pública.
- Separar los datos de la persona del código y la documentación del proyecto.
- Permitir elegir qué se exporta y revisar el contenido antes de enviarlo.
- No guardar secretos en los archivos de instrucciones o rutinas.
- No interpretar un archivo importado como autorización ilimitada para actuar.
- Conservar la procedencia y la fecha del contexto cuando ayuden a detectar información desactualizada.
- Mostrar incompatibilidades y errores sin ocultarlos.

## 13. Camino propuesto para empezar

### Primera fase: método sin programa

- Definir el formato mínimo y su versión.
- Preparar ejemplos ficticios de instrucciones, recuerdos y rutinas.
- Escribir una guía de exportación, importación y comprobación.
- Elegir dos destinos concretos y verificar qué permiten.
- Probar una rutina sencilla y documentar los límites.

### Segunda fase: utilidad local

- Crear un lector/editor sencillo.
- Añadir validación y un informe de compatibilidad.
- Incorporar el primer adaptador de destino.
- Añadir activación, comprobación y recuperación ante fallos.

### Tercera fase: ampliar con pruebas

- Incorporar más destinos, sin anunciar compatibilidad antes de probarla.
- Evaluar sincronización opcional y MCP si aportan valor.
- Publicar el método y las plantillas solo cuando se decida hacerlo.

Criterio de éxito: una persona puede cambiar entre los destinos probados, entender qué se ha conservado y comprobar cuáles de sus rutinas siguen funcionando, sin volver a explicarlo todo ni descubrir pérdidas en silencio.

## 14. Decisiones pendientes

- Nombre del proyecto.
- Formato estructurado de las rutinas y reglas para evolucionarlo.
- Primeros agentes de origen y destino que se van a probar.
- Alcance de la primera utilidad local y sistemas operativos compatibles.
- Si la primera prueba usará programación del agente o un ejecutor externo.
- Tratamiento de conflictos, fallos, cambios de horario y ejecuciones perdidas.
- Modelo de permisos y forma segura de conectar cuentas.
- Política de copias, sincronización y borrado.
- Licencia y posible publicación del código y material de desarrollo. La web pública existente es una decisión separada.

## 15. Referencias públicas

Las referencias sustentan piezas concretas. No son una garantía de compatibilidad del proyecto ni describen una solución ya construida.

- [RFC 5545: iCalendar](https://www.rfc-editor.org/info/rfc5545/). Estándar para intercambiar información de calendario, incluidas recurrencias. Puede orientar la representación de horarios; no ejecuta por sí solo acciones arbitrarias de un agente.
- [Descripción de MCP](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture). Protocolo y participantes para conectar aplicaciones de IA con recursos y herramientas. No prescribe cómo una aplicación usa el contexto.
- [Crontab: documentación pública](https://man7.org/linux/man-pages/man5/crontab.5.html). Ejemplo de separación entre instrucciones temporales y un servicio que las ejecuta. No se propone como requisito universal.
- [Plantillas de repositorio en GitHub](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository). Posible vía de distribución de plantillas, no requisito para guardar los datos de la persona.
- [Licencias de repositorios](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). Referencia para una decisión futura sobre publicación y derechos de uso.

---

**Punto de partida:** primero definir y probar el método. Los archivos son la base portable; el programa es una ayuda opcional; la ejecución se activa y se verifica en cada destino.
