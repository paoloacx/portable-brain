"""Local preservation tests with temporary fictional data only."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import local_store
from local_store import preserve, verify
from validate import Invalid

ROOT = Path(__file__).parent


class LocalStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root/'chosen.json'
        self.raw = (ROOT/'examples/paquete-demo.json').read_bytes()
        self.source.write_bytes(self.raw)
        self.schema = json.loads((ROOT/'portable-brain.schema.json').read_text())
        self.store = self.root/'private-store'

    def save(self):
        return preserve(self.source, self.store, self.schema)

    def change_package(self, fn):
        value = json.loads(self.raw); fn(value)
        self.source.write_text(json.dumps(value, ensure_ascii=False))

    def test_exact_bytes_and_inactive_receipt(self):
        r = self.save(); folder = Path(r['folder'])
        self.assertEqual((folder/'package.json').read_bytes(), self.raw)
        self.assertEqual(self.source.read_bytes(), self.raw)
        self.assertEqual(verify(folder,self.schema),r['receipt'])
        self.assertEqual(r['receipt']['review']['active_count'],0)
        self.assertEqual(r['receipt']['kind'],'local_preservation_only')

    def test_repeated_same_bytes_no_duplicate(self):
        a=self.save(); b=self.save()
        self.assertEqual(b['status'],'already_preserved')
        self.assertEqual(a['folder'],b['folder'])
        self.assertEqual(a['receipt'],b['receipt'])
        self.assertEqual(len(list(self.store.iterdir())),1)

    def test_changed_id_content_conflict(self):
        a=self.save()
        self.change_package(lambda p:p['extensions'].update(new='different'))
        with self.assertRaises(Invalid):self.save()
        self.assertEqual((Path(a['folder'])/'package.json').read_bytes(),self.raw)
        self.assertEqual(len(list(self.store.iterdir())),1)

    def test_new_export_identity_allowed(self):
        self.save(); self.change_package(lambda p:p.update(package_id='new-export'))
        self.assertEqual(self.save()['status'],'preserved')
        self.assertEqual(len(list(self.store.iterdir())),2)

    def test_different_formatting_same_values_keeps_both_raw_copies(self):
        a=self.save(); self.source.write_text(json.dumps(json.loads(self.raw),indent=None))
        b=self.save();self.assertNotEqual(a['folder'],b['folder'])
        self.assertEqual(a['receipt']['canonical_sha256'],b['receipt']['canonical_sha256'])

    def test_invalid_before_store_created(self):
        self.source.write_text('{}')
        with self.assertRaises(Invalid):self.save()
        self.assertFalse(self.store.exists())

    def test_duplicate_json_rejected(self):
        self.source.write_text('{"x":1,"x":2}')
        with self.assertRaises(Invalid):self.save()
        self.assertFalse(self.store.exists())

    def test_unknown_version_intact(self):
        self.change_package(lambda p:p.update(format_version='future'))
        before=self.source.read_bytes()
        with self.assertRaises(Invalid):self.save()
        self.assertEqual(self.source.read_bytes(),before)
        self.assertFalse(self.store.exists())

    def test_failed_second_write_cleanup_then_retry(self):
        original=local_store.sync_write
        calls=[]
        def fail(path,data):
            calls.append(path)
            if len(calls)==2:raise OSError('simulated disk failure')
            return original(path,data)
        with patch('local_store.sync_write',side_effect=fail):
            with self.assertRaises(OSError):self.save()
        self.assertEqual(list(self.store.iterdir()),[])
        self.assertEqual(self.save()['status'],'preserved')

    def test_rename_failure_old_data_unaffected(self):
        with patch('local_store.os.rename',side_effect=OSError('simulated rename failure')):
            with self.assertRaises(OSError):self.save()
        self.assertEqual(list(self.store.iterdir()),[])
        self.assertEqual(self.source.read_bytes(),self.raw)
        self.assertEqual(self.save()['status'],'preserved')

    def test_response_lost_after_commit_retry_verifies(self):
        original=local_store.verify
        def failed(folder,schema):
            if Path(folder).exists():raise OSError('simulated postcommit response loss')
            return original(folder,schema)
        with patch('local_store.verify',side_effect=failed):
            with self.assertRaises(OSError):self.save()
        self.assertEqual(self.save()['status'],'already_preserved')
        self.assertEqual(len(list(self.store.iterdir())),1)

    def test_stale_lock_not_forced(self):
        self.store.mkdir(mode=0o700);(self.store/'.preserve.lock').write_text('')
        with self.assertRaises(Invalid):self.save()
        self.assertTrue((self.store/'.preserve.lock').exists())

    def test_pending_crash_folder_not_committed_or_deleted(self):
        self.store.mkdir(mode=0o700); pending=self.store/'.pending-fictional';pending.mkdir()
        (pending/'package.json').write_bytes(self.raw)
        self.assertEqual(self.save()['status'],'preserved')
        self.assertTrue(pending.exists())
        with self.assertRaises(Invalid):verify(pending,self.schema)

    def test_changed_package_detected(self):
        r=self.save();f=Path(r['folder']);(f/'package.json').write_bytes(self.raw+b' ')
        with self.assertRaises(Invalid):verify(f,self.schema)
        with self.assertRaises(Invalid):self.save()

    def test_changed_receipt_activation_detected(self):
        r=self.save();f=Path(r['folder']);p=f/'receipt.json'
        receipt=json.loads(p.read_text());receipt['review']['active_count']=1;p.write_text(json.dumps(receipt))
        with self.assertRaises(Invalid):verify(f,self.schema)

    def test_informative_review_fields_do_not_invalidate(self):
        # Un aviso nuevo del comprobador no puede invalidar almacenes ya sanos.
        r=self.save();f=Path(r['folder']);p=f/'receipt.json'
        receipt=json.loads(p.read_text())
        receipt['review']['warnings']=receipt['review']['warnings']+['Aviso ficticio de una versión posterior.']
        receipt['review']['notice']='Texto informativo posterior.'
        p.write_text(json.dumps(receipt,ensure_ascii=False))
        self.assertEqual(verify(f,self.schema)['review']['notice'],'Texto informativo posterior.')

    def test_changed_review_hash_detected(self):
        r=self.save();f=Path(r['folder']);p=f/'receipt.json'
        receipt=json.loads(p.read_text());receipt['review']['canonical_sha256']='0'*64;p.write_text(json.dumps(receipt))
        with self.assertRaises(Invalid):verify(f,self.schema)

    @unittest.skipIf(os.name=='nt','POSIX modes only; Windows permissions not claimed')
    def test_public_store_record_refused_by_verify(self):
        r=self.save();f=Path(r['folder']);f.chmod(0o755)
        with self.assertRaises(Invalid):verify(f,self.schema)

    @unittest.skipUnless(os.name=='posix','fsync de directorio sólo en POSIX')
    def test_store_directory_entry_synced(self):
        # El contenido se sincronizaba, pero la entrada de directorio del registro
        # podía perderse tras un corte de energía.
        synced=[]
        original=os.fsync
        def spy(fd):
            synced.append(stat.S_ISDIR(os.fstat(fd).st_mode))
            return original(fd)
        with patch('local_store.os.fsync',side_effect=spy):
            self.save()
        self.assertIn(True,synced)

    def test_changed_receipt_identity_detected(self):
        r=self.save();f=Path(r['folder']);p=f/'receipt.json';receipt=json.loads(p.read_text());receipt['package_id']='other';p.write_text(json.dumps(receipt))
        with self.assertRaises(Invalid):verify(f,self.schema)

    def test_missing_receipt_detected(self):
        r=self.save();f=Path(r['folder']);(f/'receipt.json').unlink()
        with self.assertRaises(Invalid):verify(f,self.schema)

    def test_unexpected_file_detected(self):
        r=self.save();f=Path(r['folder']);(f/'extra.txt').write_text('unexpected')
        with self.assertRaises(Invalid):verify(f,self.schema)

    def test_symlink_source_refused(self):
        target=self.root/'other.json';target.write_bytes(self.raw);self.source.unlink();self.source.symlink_to(target)
        with self.assertRaises(Invalid):self.save()

    def test_symlink_store_refused(self):
        target=self.root/'elsewhere';target.mkdir();self.store.symlink_to(target,target_is_directory=True)
        with self.assertRaises(Invalid):self.save()
        self.assertEqual(list(target.iterdir()),[])

    def test_symlink_committed_file_refused(self):
        r=self.save();f=Path(r['folder']);p=f/'package.json';p.unlink();p.symlink_to(self.source)
        with self.assertRaises(Invalid):verify(f,self.schema)

    def test_no_network_process_or_resource_resolution(self):
        self.change_package(lambda p:p['works'][0]['action'].update(resource_refs=['https://fictional.invalid/never-open','../../not-opened']))
        with patch('socket.socket',side_effect=AssertionError('network forbidden')),patch('subprocess.Popen',side_effect=AssertionError('process forbidden')):
            self.assertEqual(self.save()['receipt']['review']['active_count'],0)

    @unittest.skipIf(os.name=='nt','POSIX modes only; Windows permissions not claimed')
    def test_private_posix_modes(self):
        r=self.save();f=Path(r['folder'])
        self.assertEqual(self.store.stat().st_mode & 0o777,0o700)
        self.assertEqual(f.stat().st_mode & 0o777,0o700)
        self.assertEqual((f/'package.json').stat().st_mode & 0o777,0o600)
        self.assertEqual((f/'receipt.json').stat().st_mode & 0o777,0o600)

    def test_cli_preserve_verify(self):
        a=subprocess.run([sys.executable,str(ROOT/'local_store.py'),'preserve',str(self.source),'--store',str(self.store)],capture_output=True,text=True)
        self.assertEqual(a.returncode,0,a.stdout+a.stderr);r=json.loads(a.stdout)
        b=subprocess.run([sys.executable,str(ROOT/'local_store.py'),'verify',r['folder']],capture_output=True,text=True)
        self.assertEqual(b.returncode,0,b.stdout+b.stderr)
        self.assertEqual(json.loads(b.stdout)['status'],'verified')

    def test_oversize_source_rejected(self):
        self.source.write_bytes(b' ' * 5_000_001)
        with self.assertRaises(Invalid):self.save()
        self.assertFalse(self.store.exists())

    def test_receipt_time_requires_offset(self):
        r=self.save();f=Path(r['folder']);p=f/'receipt.json'
        receipt=json.loads(p.read_text());receipt['stored_at']='2026-11-13T09:00:00';p.write_text(json.dumps(receipt))
        with self.assertRaises(Invalid):verify(f,self.schema)

    @unittest.skipIf(os.name=='nt','POSIX permissions only')
    def test_public_existing_store_refused(self):
        self.store.mkdir();self.store.chmod(0o755)
        with self.assertRaises(Invalid):self.save()
        self.assertEqual(list(self.store.iterdir()),[])

    def test_cli_missing_input(self):
        self.source.unlink();r=subprocess.run([sys.executable,str(ROOT/'local_store.py'),'preserve',str(self.source),'--store',str(self.store)],capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout)['status'],'error')


if __name__=='__main__':unittest.main()
