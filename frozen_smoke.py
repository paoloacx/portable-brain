"""Development smoke for the frozen executable. Uses bundled fictional examples only."""
import datetime as dt
import hashlib
import json
from pathlib import Path

from access_preflight import access_preflight
from context_edit import edited_export, write_new_export
from context_state import annotate_context, context_review
from local_store import preserve, verify
from simulate import schedule_preview


def run(window,app,output):
    output=Path(output)
    if output.exists():raise ValueError('El destino de humo debe ser nuevo.')
    output.mkdir(parents=True);base=Path(__file__).parent;source=base/'examples/paquete-demo.json';original=source.read_bytes();schema=window.schema
    assert window.load_package(source)
    assert window.report['active_count']==0
    window.mode.setCurrentIndex(1);app.processEvents();assert len(window.report['selected_work_ids'])==9
    window.target.setCurrentIndex(2);app.processEvents();assert not window.report['context_imported_in_provider']
    now=dt.datetime(2026,11,16,7,0,tzinfo=dt.timezone.utc)
    package=window.model.package
    changed=edited_export(package,schema,{'memory-001':'Recuerdo ficticio de humo.'},hashlib.sha256(original).hexdigest())
    changed=annotate_context(changed,'memory-001',origin='inferred',status='current',source_ref='fictional-frozen-smoke',reviewed_at=now.isoformat())
    copy_path=output/'edited-demo.json';write_new_export(changed,copy_path,schema)
    assert source.read_bytes()==original and window.load_package(copy_path)
    assert any(row['declared_origin']=='inferred' for row in context_review(window.model.package))
    receipt=preserve(copy_path,output/'local-store',schema);verify(receipt['folder'],schema)
    preflight=access_preflight(changed,schema,phase='upcoming',now=now,destination='fictional-smoke-target',selected_ids=['work-1'])
    assert preflight['works'][0]['state']=='held_for_access' and preflight['real_requests_sent']==0
    date=schedule_preview(changed['works'][0]['trigger'],now);assert date['next_utc']=='2026-11-16T08:00:00+00:00'
    app.processEvents();window.tabs.setCurrentIndex(0);window.grab().save(str(output/'window.png'))
    report={'kind':'frozen_development_smoke_only','checks':['open_bundled_demo','all_selection_9','remote_profile_no_import','new_context_copy','origin_metadata','original_unchanged','preservation_verified','upcoming_access_held','timezone_data','pixels_captured'],
            'passed':True,'actual_active':False,'external_effects':0,'secrets_used':False,'output':str(output)}
    (output/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));return report
