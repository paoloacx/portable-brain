import json
from pathlib import Path

s=Path(__file__).parent/'site'
steps_es='Guarda este archivo. No tienes que abrirlo ni editarlo. Si quieres revisar o seleccionar, abre https://portablebrain.mirloapps.es/copy.html y elige el archivo: se lee localmente, sin enviarlo al sitio. Adjunta la copia en el chat del nuevo asistente. Si no admite archivos, usa Copiar texto y contexto. Recibirás una respuesta breve. Pide después que organice y mantenga tu cerebro portable si su almacenamiento lo permite, y elige qué trabajos preparar. La copia incluye instrucciones de organización, mantenimiento y próxima exportación; no concede permisos por sí misma. El acuse técnico es opcional. Nada se activa ni se apaga por recibir el archivo.'
steps_en='Save this file. You do not need to open or edit it. To review or select items, open https://portablebrain.mirloapps.es/copy-en.html and choose the file: it is read locally without being sent to the site. Attach the copy in the new assistant\'s chat. If files are unsupported, use Copy text and context. Expect a brief response. Then ask it to organize and maintain your portable brain if its storage allows it, and choose which work to prepare. The copy includes organization, maintenance and next-export guidance; it grants no authority by itself. The technical receipt is optional. Receiving the file does not activate anything or turn anything off.'
receiver=(s/'receive-guide.txt').read_text()
example=json.loads((s/'example.json').read_text())
example['extensions']['portable-brain.handoff.v1']['for_receiving_assistant']=receiver
example['extensions']['portable-brain.handoff.v1']['for_person']=steps_es
(s/'example.json').write_text(json.dumps(example,ensure_ascii=False,indent=2)+'\n')
schema=json.loads((s/'portable-brain.schema.json').read_text())
schema['description']='Custom draft. Validates structure; does not execute or authorize actions. References, cycles, RRULE and permissions need separate checks.'
(s/'portable-brain.schema.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2)+'\n')
for lang,steps in [('es',steps_es),('en',steps_en)]:
 msg='Prepare a private copy of all my exportable information that you may legitimately access: memories, personal instructions, tasks and routines. Respect my exclusions and your platform limits; state the sources covered and what is missing. Return a private downloadable JSON file here, with handling instructions for me in '+('Spanish' if lang=='es' else 'English')+'. Keep my original data unchanged in its original language. Do not import, activate anything or turn off the source. Read these instructions: '
 full=msg+'https://portablebrain.mirloapps.es/export-guide.txt\n\n'+(s/'export-guide.txt').read_text()+'\n\nJSON SCHEMA\n'+(s/'portable-brain.schema.json').read_text()+'\n\nCOMPLETELY FICTIONAL EXAMPLE\n'+(s/'example.json').read_text()+'\n\nRECEIVING GUIDE\n'+receiver
 app=(s/'app.js').read_text();a=app.index('const request=');b=app.index(';\ndocument.querySelector',a);app=app[:a]+'const request='+json.dumps(msg,ensure_ascii=False)+';\nconst full='+json.dumps(full,ensure_ascii=False)+app[b:]
 if lang=='en':
  app=app.replace("'Copiado'","'Copied'").replace('No se pudo copiar. Abre el texto manual, selecciónalo y cópialo.','Could not copy. Open the manual text, select it and copy it.')
 (s/('app.js' if lang=='es' else 'app-en.js')).write_text(app)
 (s/('copy-data.js' if lang=='es' else 'copy-data-en.js')).write_text('export const DEMO='+json.dumps(example,ensure_ascii=False)+';\nexport const RECEIVER='+json.dumps(receiver,ensure_ascii=False)+';\nexport const USER_STEPS='+json.dumps(steps,ensure_ascii=False)+';\n')
