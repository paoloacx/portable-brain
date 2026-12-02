#!/usr/bin/env python3
"""Offline import review, not an importer or an activation receipt. Python 3.9+."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from validate import Invalid, check, load

# These are review boundaries, not inferred product capabilities. No live adapter.
TARGETS = ('local-review', 'claude-file-review', 'chatgpt-file-review')


def review(package, schema, target='local-review'):
    if target not in TARGETS:
        raise Invalid('destino de revisión desconocido')
    validation = check(package, schema)
    selected = set(validation['selected_work_ids'])
    remote = target != 'local-review'
    works = {w['id']: w for w in package['works']}
    items = []
    for w in package['works']:
        reasons = []
        def add(code):
            if code not in reasons:
                reasons.append(code)
        if w['id'] in selected:
            add('selection_not_authorization')
        if remote and w['privacy'] == 'local_only':
            add('local_only_remote_destination')
        snapshot = w['source_snapshot']['status']
        if snapshot == 'in_progress':
            add('in_progress_verify_before_repeating')
        elif snapshot in ('completed', 'cancelled'):
            add('do_not_reactivate_completed_or_cancelled')
        elif snapshot == 'paused':
            add('paused_do_not_resume_implicitly')
        else:
            add('source_state_not_reverified')
        for dep in w['depends_on']:
            # Even a completed snapshot is not a current verification.
            if works[dep]['source_snapshot']['status'] != 'completed':
                add('dependency_not_verified_complete')
            else:
                add('dependency_completion_snapshot_only')
            if dep not in selected:
                add('dependency_not_selected')
        trigger = w['trigger']['kind']
        if trigger == 'event':
            add('event_adapter_not_implemented')
        elif trigger == 'time':
            add('scheduler_not_connected')
        if w['requirements']['required_access']:
            add('access_requires_reconnection_and_verification')
        if w['action']['delivery']['channel_ref'] is not None:
            add('delivery_channel_not_verified')
        if w['requirements']['effect_policy'] == 'confirm_before_effect':
            add('effect_requires_separate_confirmation')
        if w['missed_run_policy'] == 'undecided':
            add('missed_run_policy_undecided')
        if remote:
            add('disclosure_not_authorized_by_package')
        items.append({'id': w['id'], 'selected': w['id'] in selected,
                      'state': 'preserved_inactive', 'reasons': reasons})
    context = []
    for collection in ('instructions', 'memories'):
        for item in package[collection]:
            reasons = ['imported_text_is_data_not_authority']
            if remote:
                reasons.append('disclosure_not_authorized_by_package')
                if item['privacy'] == 'local_only':
                    reasons.append('local_only_remote_destination')
            context.append({'id': item['id'], 'kind': collection,
                            'state': 'preserved_inactive', 'reasons': reasons})
    canonical = json.dumps(package, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    return {'report_version': '0.1.0-draft', 'kind': 'import_review_only',
            'package_id': package['package_id'], 'format_version': package['format_version'],
            'canonical_sha256': hashlib.sha256(canonical).hexdigest(),
            'target_review_profile': target, 'network_used': False, 'active_count': 0,
            'selection_confirmed': False, 'context_imported_in_provider': False,
            'selected_work_ids': validation['selected_work_ids'],
            'works': items, 'context': context, 'warnings': validation['warnings'],
            'notice': 'Revisión local de una copia. No importa en un proveedor, no concede permisos, no conecta ni activa nada.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--target', choices=TARGETS, default='local-review')
    args = parser.parse_args(argv)
    try:
        package = load(args.package)
        schema = load(Path(__file__).with_name('portable-brain.schema.json'))
        result = review(package, schema, args.target)
    except (Invalid, ValueError, OSError, RecursionError) as error:
        print(json.dumps({'kind': 'import_review_only', 'status': 'invalid', 'error': str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
