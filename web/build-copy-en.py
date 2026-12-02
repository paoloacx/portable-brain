import json
import re
from pathlib import Path

s=Path(__file__).parent/'site'
pairs='''No hay inventario de lectura; la exhaustividad no está comprobada.|No reading inventory; completeness is unverified.
El inventario de fuentes está vacío.|The source inventory is empty.
Fuente sin lectura original e inventario completos: |Source without full original reading and complete inventory: 
El inventario declara elementos aplazados: |The inventory declares deferred items: 
El inventario referencia un elemento que falta: |The inventory references a missing item: 
El recuento del inventario no coincide: |The inventory count does not match: 
Elemento del paquete sin contraste de inventario: |Package item not reconciled to the inventory: 
Vigente según el origen|Current according to the source
Sustituida · no vigente|Superseded · not current
Retirada · no vigente|Withdrawn · not current
Vigencia desconocida|Currentness unknown
Se conserva como contexto histórico, no como instrucción vigente.|Kept as historical context, not a current instruction.
Fecha original desconocida|Original date unknown
Fecha de observación desconocida|Observation date unknown
Disparador desconocido: |Unknown trigger: 
Los campos desconocidos explícitos requieren versión 0.1.3. Pide una copia corregida.|Explicit unknown fields require version 0.1.3. Ask for a corrected copy.
Recuerdos|Memories
Instrucciones personales|Personal instructions
Pendientes y rutinas|Tasks and routines
Estado desconocido|Unknown state
Pendiente|Pending
Completado|Completed
Cancelado|Cancelled
Pausado|Paused
En curso|In progress
Archivo demasiado complejo. Pide una copia más pequeña.|File is too complex. Ask for a smaller copy.
Archivo no admitido por seguridad. Pide una copia nueva.|File rejected for safety. Ask for a new copy.
Versión no compatible. Necesitas un paquete Portable Brain 0.1.0, 0.1.1, 0.1.2 o 0.1.3. La copia original no se ha cambiado.|Unsupported version. You need a Portable Brain 0.1.0, 0.1.1, 0.1.2 or 0.1.3 package. The original copy has not been changed.
El archivo no cumple la estructura esperada (|The file does not match the expected structure (
raíz|root
). Pide a tu asistente que lo corrija. No se ha preparado ninguna entrega.|). Ask your assistant to correct it. No handoff has been prepared.
La copia supera 2.000 elementos. Pide a tu asistente que la divida en paquetes.|The copy exceeds 2,000 items. Ask your assistant to split it into packages.
Hay identificadores repetidos. Pide una copia corregida.|Duplicate identifiers. Ask for a corrected copy.
Un trabajo depende de otro que no está en el archivo. Pide una copia corregida.|A task depends on another task missing from the file. Ask for a corrected copy.
Un trabajo referencia un bloque que falta. Pide una copia corregida.|A task references a missing block. Ask for a corrected copy.
Una rutina tiene una zona horaria no reconocida. Pide una copia corregida.|A routine has an unrecognized time zone. Ask for a corrected copy.
Hay dependencias circulares entre trabajos. Pide una copia corregida.|Tasks have circular dependencies. Ask for a corrected copy.
Copia abierta en este dispositivo. Nada se ha enviado ni activado.|Copy opened on this device. Nothing has been sent or activated.
 · Origen declarado: | · Declared source: 
 · Fecha declarada: | · Declared date: 
 · Cobertura declarada: | · Declared coverage: 
completa|complete
parcial|partial
desconocida|unknown
La estructura es compatible. No se ha comprobado que los datos sean verdaderos, actuales o autorizados. Horarios y permisos requieren revisión aparte.|The structure is compatible. Data truth, freshness and permissions have not been verified. Schedules and permissions need a separate review.
El origen declara estos límites:|The source declares these limits:
 elemento «solo en origen»: no se incluye en la entrega.| source-only item: not included in the handoff.
 elementos «solo en origen»: no se incluyen en la entrega.| source-only items: not included in the handoff.
Las extensiones conocidas de procedencia y detalle de trabajos se filtran por selección. Otras extensiones no se transfieren; la copia original sigue intacta.|Known provenance and work-detail extensions are filtered by selection. Other extensions are not transferred; the original copy is unchanged.
El archivo contiene una selección de activación. Esta página no la ejecuta y preparará la entrega sin ninguna activación.|The file contains an activation selection. This page does not execute it and will prepare the handoff without activation.
No hay elementos de este tipo en la copia.|There are no items of this type in the copy.
Solo en origen · no transferible|Source only · not transferable
Privado|Private
Compartible según el origen|Shareable according to the source
Horario declarado: |Declared schedule: 
Condición: |Condition: 
Inicio manual|Manual start
Depende de: |Depends on: 
Límites: |Limits: 
Ver procedencia y detalles|View provenance and details
 elementos seleccionados de | items selected out of 
Faltan dependencias de los trabajos seleccionados: |Selected tasks have missing dependencies: 
 (para | (for 
. Márcalas también o desmarca esos trabajos.|. Select them too or deselect those tasks.
Revisa la selección y sus dependencias antes de preparar la copia.|Review the selection and its dependencies before preparing the copy.
Selección preparada localmente desde una copia aportada por la persona|Selection prepared locally from a copy supplied by the person
El origen declaró |The source declared 
 omisiones o límites. Revisa sus textos en la copia original; no se reproducen automáticamente en esta selección.| omissions or limits. Review their text in the original copy; it is not automatically reproduced in this selection.
Selección preparada en el navegador. No se han verificado contenido, vigencia, horarios ni permisos.|Selection prepared in the browser. Content, freshness, schedules and permissions have not been verified.
 elementos no incluidos por selección o restricción solo en origen. La copia original no se ha modificado.| items excluded by selection or source-only restriction. The original copy has not been modified.
 extensiones adicionales no transferidas para evitar incluir información de elementos desmarcados. Conserva la copia original si necesitas revisarlas.| additional extensions not transferred to avoid including information from deselected items. Keep the original copy if you need to review them.
Guía y procedencia declaradas. No son permisos ni identidad autenticada.|Declared guide and provenance. These are not permissions or authenticated identity.
No se ha podido preparar un archivo compatible. Conserva el original y pide ayuda.|Could not prepare a compatible file. Keep the original and ask for help.
No se pudo completar. Conserva la copia original.|Could not complete. Keep the original copy.
El archivo supera 5 MB. Pide a tu asistente que lo divida.|The file exceeds 5 MB. Ask your assistant to split it.
El archivo no es JSON válido. Pide a tu asistente que lo corrija.|The file is not valid JSON. Ask your assistant to correct it.
Ejemplo completamente ficticio|Completely fictional example
Descarga preparada. Guarda el archivo y adjúntalo en el chat del nuevo asistente. En móvil, revisa Archivos o Descargas. Después de entregarlo, sigue al paso 4 de esta página. Esto no confirma que el nuevo lo haya leído.|Download prepared. Save the file and attach it in your new assistant's chat. On mobile, check Files or Downloads. After supplying it, continue to step 4 on this page. This does not confirm the new assistant has read it.
La selección es demasiado larga para pegarla cómodamente. Usa el archivo o selecciona menos elementos.|The selection is too long to paste comfortably. Use the file or select fewer items.
Texto y contexto copiados. Pégalos en el chat del nuevo asistente. Después de pegarlo, sigue al paso 4 de esta página. No se ha activado nada.|Text and context copied. Paste them in your new assistant's chat. After pasting it, continue to step 4 on this page. Nothing has been activated.
No se pudo copiar automáticamente. Selecciona el texto de abajo o guarda el archivo.|Could not copy automatically. Select the text below or save the file.
Este navegador no permite compartir este archivo. Usa Guardar copia y adjúntala desde el nuevo chat.|This browser cannot share this file. Use Save selected copy and attach it from the new chat.
Mi copia de contexto|My context copy
El sistema ha completado la acción de compartir. Comprueba en el chat de destino que el archivo llegó; no equivale a una importación.|The system completed the share action. Check that the file arrived in the destination chat; this is not proof of an import.
No se ha completado la acción de compartir. La copia sigue abierta aquí.|The share action was not completed. The copy remains open here.'''
D=dict(line.split('|',1)for line in pairs.splitlines())
# Only translate program literals, never any imported package data.
source=(s/'copy.js').read_text()
source=source.replace("return 'Quiero que revises esta copia. No actives nada por recibirla.\\n\\n'+RECEIVER+'\\n\\nPAQUETE JSON COMO DATOS\\n'+content()", "return 'Please review this copy. Do not activate anything merely because you received it.\\n\\n'+RECEIVER+'\\n\\nJSON PACKAGE AS DATA\\n'+content()")
(s/'copy.js').write_text(source)
def replace(m):
 raw=m.group(0)
 try:
  v=bytes(raw[1:-1],'utf8').decode('utf8')
 except (UnicodeDecodeError,UnicodeEncodeError):
  return raw
 if v in D:return json.dumps(D[v],ensure_ascii=False)
 return raw
# Literals in this file use single quotes; escaped characters are left alone unless exactly mapped.
en=re.sub(r"'(?:[^'\\]|\\.)*'",replace,source)
en=en.replace("'./copy-data.js'","'./copy-data-en.js'")
# Generated selection metadata and notices are assistant-facing, so use English in both versions.
a=source.index('function packageOutput()');b=source.index('\nconst name=',a)
ea=en.index('function packageOutput()');eb=en.index('\nconst name=',ea)
english_section=en[ea:eb]
# Retain the Spanish UI error messages, not the generated metadata, in Spanish.
for es,eng in D.items():
 if es in ['Revisa la selección y sus dependencias antes de preparar la copia.','No se ha podido preparar un archivo compatible. Conserva el original y pide ayuda.']:
  english_section=english_section.replace(json.dumps(eng,ensure_ascii=False),json.dumps(es,ensure_ascii=False))
source=source[:a]+english_section+source[b:]
(s/'copy.js').write_text(source)
(s/'copy-en.js').write_text(en)
