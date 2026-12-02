"""Build recipe tests use a fake builder, never package or contact a service."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from build_local import SOURCES, VERSIONS, build

ROOT=Path(__file__).parent
class BuildRecipeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.source=self.root/'source';self.source.mkdir()
        for name in SOURCES:
            path=self.source/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/name).read_bytes())
        self.output=self.root/'build'
    def fake_run(self,command,**kw):
        self.command=command;dist=self.output/'dist';dist.mkdir();(dist/'fictional-binary').write_text('not a real binary')
    def execute(self):
        with patch('build_local.metadata.version',side_effect=lambda n:VERSIONS[n]),patch('build_local.metadata.distributions',return_value=[]),patch('build_local.platform.platform',return_value='fictional-platform'),patch('build_local.subprocess.run',side_effect=self.fake_run):return build(self.source,self.output)
    def test_explicit_allowlist_only(self):
        (self.source/'private-do-not-copy.txt').write_text('fictional sentinel');self.execute();self.assertFalse((self.output/'source/private-do-not-copy.txt').exists());self.assertEqual(len(list((self.output/'source').rglob('*.py'))),len([s for s in SOURCES if s.endswith('.py')]))
    def test_manifest_source_hashes_and_no_release(self):
        self.execute();m=json.loads((self.output/'build-inventory.json').read_text());self.assertEqual(len(m['sources']),len(SOURCES));self.assertFalse(m['release_authorized']);self.assertEqual(m['native_platforms_verified'],[]);self.assertEqual(len(m['artifacts']),1)
    def test_existing_output_not_overwritten(self):
        self.output.mkdir();(self.output/'keep').write_text('keep')
        with self.assertRaises(ValueError):self.execute()
        self.assertEqual((self.output/'keep').read_text(),'keep')
    def test_missing_source_rejected_before_build(self):
        (self.source/'desktop_app.py').unlink()
        with self.assertRaises(ValueError):self.execute()
        self.assertFalse(self.output.exists())
    def test_symlink_source_rejected(self):
        p=self.source/'desktop_app.py';p.unlink();p.symlink_to(ROOT/'desktop_app.py')
        with self.assertRaises(ValueError):self.execute()
    def test_output_inside_source_rejected(self):
        self.output=self.source/'build'
        with self.assertRaises(ValueError):self.execute()
    def test_wrong_version_rejected(self):
        with patch('build_local.metadata.version',return_value='0'):
            with self.assertRaises(ValueError):build(self.source,self.output)
        self.assertFalse(self.output.exists())
    def test_symlink_directory_rejected(self):
        target=self.root/'elsewhere';(self.source/'examples').rename(target);(self.source/'examples').symlink_to(target,target_is_directory=True)
        with self.assertRaises(ValueError):self.execute()

    def test_no_onefile_or_webengine(self):
        self.execute();self.assertIn('--onedir',self.command);self.assertNotIn('--onefile',self.command);self.assertIn('PySide6.QtWebEngineCore',self.command);self.assertIn('tzdata',self.command)
    def test_virtualkeyboard_collection_policy_is_explicit(self):
        self.execute();self.assertIn('--additional-hooks-dir',self.command);self.assertIn('build_hooks/hook-PySide6.QtGui.py',SOURCES)
        import runpy
        import sys
        import types
        qt=types.ModuleType('PyInstaller.utils.hooks.qt');qt.add_qt6_dependencies=lambda _: ([],[('/fictional/libqtvirtualkeyboardplugin.so','plugins'),('/fictional/libcomposeplatforminputcontextplugin.so','plugins')],[])
        modules={name:types.ModuleType(name) for name in ['PyInstaller','PyInstaller.utils','PyInstaller.utils.hooks']};modules['PyInstaller.utils.hooks.qt']=qt
        with patch.dict(sys.modules,modules):result=runpy.run_path(str(ROOT/'build_hooks/hook-PySide6.QtGui.py'))
        self.assertEqual(result['binaries'],[('/fictional/libcomposeplatforminputcontextplugin.so','plugins')])
if __name__=='__main__':unittest.main()
