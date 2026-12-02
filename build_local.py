"""Development-only native build. Explicit source allowlist; no upload or release."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

SOURCES=('desktop_app.py','desktop_model.py','context_edit.py','context_state.py',
         'access_preflight.py','import_review.py','local_store.py','simulate.py','validate.py',
         'frozen_smoke.py','build_hooks/hook-PySide6.QtGui.py','portable-brain.schema.json','examples/paquete-demo.json','examples/paquete-contexto-demo.json')
VERSIONS={'PySide6':'6.8.3','tzdata':'2026.6','pyinstaller':'6.22.3'}


def build(source,output):
    source=Path(source).resolve();output=Path(output).resolve()
    if output.exists():raise ValueError('El destino de construcción debe ser nuevo, sin sobrescribir.')
    if source==output or source in output.parents:raise ValueError('Construye fuera del árbol de fuentes.')
    for name,version in VERSIONS.items():
        if metadata.version(name)!=version:raise ValueError('Versión de desarrollo incorrecta: '+name)
    for name in SOURCES:
        path=source/name
        if any(parent.is_symlink() for parent in [path,*path.parents] if parent!=source.parent) or not path.is_file():raise ValueError('Fuente ausente o enlace simbólico: '+name)
    output.mkdir(parents=True);stage=output/'source';stage.mkdir()
    inventory=[]
    for name in SOURCES:
        target=stage/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,target)
        inventory.append({'path':name,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size})
    packages=sorted([{'name':d.metadata['Name'],'version':d.version,'license':d.metadata.get('License','not specified')} for d in metadata.distributions()],key=lambda p:p['name'].lower())
    manifest={'kind':'local_development_build_only','platform':platform.platform(),'python':sys.version,
              'sources':inventory,'environment_packages':packages,'network_requested':False,
              'release_authorized':False,'native_platforms_verified':[],
              'notice':'No instalador, firma, notarización, revisión completa de licencias ni validación de otro sistema.'}
    (output/'build-inventory.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    command=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed','--name','PortableBrainPrototype',
             '--distpath',str(output/'dist'),'--workpath',str(output/'work'),'--specpath',str(output/'spec'),
             '--add-data',str(stage/'portable-brain.schema.json')+':.',
             '--add-data',str(stage/'examples/paquete-demo.json')+':examples',
             '--add-data',str(stage/'examples/paquete-contexto-demo.json')+':examples',
             '--additional-hooks-dir',str(stage/'build_hooks'),'--collect-all','tzdata','--exclude-module','PySide6.QtWebEngineCore',
             '--exclude-module','PySide6.QtWebEngineWidgets',str(stage/'desktop_app.py')]
    with (output/'build.log').open('w') as log:subprocess.run(command,cwd=stage,stdout=log,stderr=subprocess.STDOUT,check=True)
    artifacts=[]
    for path in sorted((output/'dist').rglob('*')):
        if path.is_file() and not path.is_symlink():artifacts.append({'path':str(path.relative_to(output/'dist')),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest['artifacts']=artifacts;(output/'build-inventory.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    return {'output':str(output),'files':len(artifacts),'bytes':sum(a['bytes'] for a in artifacts),'published':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source',type=Path,default=Path(__file__).parent);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    print(json.dumps(build(args.source,args.output),ensure_ascii=False))
