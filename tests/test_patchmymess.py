import importlib.machinery, importlib.util, tempfile, unittest, zipfile, stat
from pathlib import Path
from unittest.mock import patch
loader=importlib.machinery.SourceFileLoader('pmm',str(Path(__file__).resolve().parent.parent / 'patchmymess'))
spec=importlib.util.spec_from_loader(loader.name,loader)
pmm=importlib.util.module_from_spec(spec); loader.exec_module(pmm)
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.archive=self.root/'patch.zip'
        (self.root/'main.py').write_text('original')
    def make(self,items):
        with zipfile.ZipFile(self.archive,'w') as z:
            for name,data in items: z.writestr(name,data)
    def test_success(self):
        self.make([('main.py','new'),('R/日本語.R','added'),('.git/config','ignored')])
        with patch.object(pmm,'recycle') as recycle:
            pmm.apply(self.root,self.archive); recycle.assert_called_once_with(self.archive)
        self.assertEqual((self.root/'main.py').read_text(),'new')
        self.assertEqual((self.root/'R/日本語.R').read_text(),'added')
        self.assertEqual(next((self.root/'_patchmymess').glob('*/main.py')).read_text(),'original')
        self.assertFalse((self.root/'.git').exists())
    def test_dry(self):
        self.make([('main.py','new'),('R/new.R','added')]); pmm.apply(self.root,self.archive,True)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()),['main.py','patch.zip'])
        self.assertEqual((self.root/'main.py').read_text(),'original')
    def test_invalid(self):
        for name in ('../escape','/absolute','C:/escape','a\\b','_patchmymess/x','main.py/child','patch.zip','NUL.txt'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                archive = root / 'patch.zip'
                (root / 'main.py').write_text('original')
                with zipfile.ZipFile(archive, 'w') as z:
                    z.writestr('main.py', 'new')
                    z.writestr('a/b' if name == 'a\\b' else name, 'bad')
                if name == 'a\\b':
                    # Replace equal-length names in local and central ZIP headers.
                    raw = archive.read_bytes()
                    self.assertEqual(raw.count(b'a/b'), 2)
                    archive.write_bytes(raw.replace(b'a/b', b'a\\b'))
                with zipfile.ZipFile(archive) as z:
                    self.assertEqual(z.infolist()[1].orig_filename, name)
                with patch.object(pmm, 'recycle') as recycle:
                    with self.assertRaises(ValueError):
                        pmm.apply(root, archive)
                    recycle.assert_not_called()
                self.assertEqual((root / 'main.py').read_text(), 'original')
                self.assertEqual(sorted(p.name for p in root.iterdir()), ['main.py', 'patch.zip'])
    def test_duplicate(self):
        self.make([('A/x','a'),('a/y','b')]); self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
    def test_link(self):
        info=zipfile.ZipInfo('link'); info.create_system=3; info.external_attr=(stat.S_IFLNK|0o777)<<16
        self.make([(info,'main.py')]); self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
    def test_rollback(self):
        self.make([('main.py','new'),('R/new.R','added'),('last.py','bad')]); original=pmm.os.replace
        def fail(src,dst):
            if dst.name=='last.py': raise OSError('injected failure')
            return original(src,dst)
        with patch.object(pmm.os,'replace',side_effect=fail), patch.object(pmm,'recycle') as recycle:
            self.assertRaises(RuntimeError,pmm.apply,self.root,self.archive); recycle.assert_not_called()
        self.assertEqual((self.root/'main.py').read_text(),'original'); self.assertFalse((self.root/'R').exists()); self.assertTrue(self.archive.exists())
    def test_ownership(self):
        (self.root/pmm.BACKUP).mkdir()
        self.make([('main.py','new')])
        self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
        self.assertEqual((self.root/'main.py').read_text(),'original')
    def test_limits(self):
        self.make([('main.py','new'),('other.py','more')])
        for key,value in [('FILES','1'),('FILE_BYTES','2'),('TOTAL_BYTES','6'),('FILES','0')]:
            with patch.dict(pmm.os.environ,{'PATCHMYMESS_MAX_'+key:value}):
                self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
        self.assertEqual((self.root/'main.py').read_text(),'original')
    def test_reserved(self):
        for name in ('COM¹.txt','LPT².txt','a//','CON .txt'):
            self.make([(name,'')]); self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
    def test_corrupt(self):
        self.archive.write_bytes(b'not zip')
        self.assertRaises(zipfile.BadZipFile,pmm.apply,self.root,self.archive)
    def test_backup_failure(self):
        self.make([('main.py','new')])
        with patch.object(pmm,'digest',side_effect=[b'a',b'b']), patch.object(pmm,'recycle') as recycle:
            self.assertRaises(RuntimeError,pmm.apply,self.root,self.archive); recycle.assert_not_called()
        self.assertEqual((self.root/'main.py').read_text(),'original')
        self.assertFalse(list((self.root/pmm.BACKUP).glob('*/main.py')))
    def test_interrupt_after_replace(self):
        self.make([('main.py','new')]); original=pmm.os.replace
        def interrupt(src,dst):
            original(src,dst)
            if src.name=='0': raise KeyboardInterrupt()
        with patch.object(pmm.os,'replace',side_effect=interrupt), patch.object(pmm,'recycle') as recycle:
            self.assertRaises(RuntimeError,pmm.apply,self.root,self.archive); recycle.assert_not_called()
        self.assertEqual((self.root/'main.py').read_text(),'original')
    def test_repeat(self):
        with patch.object(pmm,'recycle'), patch.object(pmm.time,'strftime',return_value='fixed'):
            for value in ('first','second'):
                self.make([('main.py',value)]); pmm.apply(self.root,self.archive)
        self.assertEqual((self.root/pmm.BACKUP/'fixed'/'main.py').read_text(),'original')
        self.assertEqual((self.root/pmm.BACKUP/'fixed.1'/'main.py').read_text(),'first')
    def test_destination_link(self):
        try: (self.root/'link').symlink_to(self.root/'main.py')
        except OSError: self.skipTest('symlink unavailable')
        self.make([('link','new')]); self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
    def test_permissions(self):
        if pmm.os.name=='nt': self.skipTest('POSIX permissions')
        (self.root/'main.py').chmod(0o751)
        self.make([('main.py','new'),('other.py','new')])
        with patch.object(pmm,'recycle'): pmm.apply(self.root,self.archive)
        self.assertEqual(stat.S_IMODE((self.root/'main.py').stat().st_mode),0o751)
        self.assertEqual(stat.S_IMODE((self.root/'other.py').stat().st_mode),0o600)
    def test_rollback_failure_retains_backup(self):
        self.make([('main.py','new'),('last.py','bad')])
        original=pmm.os.replace
        def fail(src,dst):
            if dst.name=='last.py' or src.name.startswith('restore-'):
                raise OSError('injected failure')
            return original(src,dst)
        with patch.object(pmm.os,'replace',side_effect=fail), patch.object(pmm,'recycle') as recycle:
            with self.assertRaisesRegex(RuntimeError,'Rollback incomplete'):
                pmm.apply(self.root,self.archive)
            recycle.assert_not_called()
        self.assertEqual(next((self.root/pmm.BACKUP).glob('*/main.py')).read_text(),'original')
        self.assertTrue(self.archive.exists())
    def test_unrelated_files(self):
        (self.root/'old').mkdir()
        (self.root/'old'/'keep.txt').write_text('keep')
        self.make([('main.py','new')])
        with patch.object(pmm,'recycle'): pmm.apply(self.root,self.archive)
        self.assertEqual((self.root/'old'/'keep.txt').read_text(),'keep')
    def test_existing_case_alias(self):
        self.make([('MAIN.py','new')])
        self.assertRaises(ValueError,pmm.apply,self.root,self.archive)
        self.assertEqual((self.root/'main.py').read_text(),'original')
    def test_recycle_failure(self):
        self.make([('main.py','new')])
        with patch.object(pmm.subprocess,'run',side_effect=OSError('unavailable')):
            pmm.apply(self.root,self.archive)
        self.assertTrue(self.archive.exists())
        self.assertEqual((self.root/'main.py').read_text(),'new')
if __name__=='__main__': unittest.main()
