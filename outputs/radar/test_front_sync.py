"""Offline publication tests. No real views, feeds or user files are opened."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import refresh


def workspace(data):
    return '<script id="state" type="application/json">'+refresh.pack(data)+'</script>'


class FrontSyncTests(unittest.TestCase):
    def setUp(self):
        scratch=tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(scratch.cleanup)
        self.root=Path(scratch.name)
        self.paths=[self.root/name for name in ('总览.html','简报.md','交流.html','工作台.html')]
        self.front=SimpleNamespace(FILE=self.paths[0],BRIEF=self.paths[1],
                                   render=lambda d:'首页 '+d['stamp'],brief=lambda d:'简报 '+d['stamp'])
        self.board=SimpleNamespace(FILE=self.paths[2],render=lambda d:'交流 '+d['stamp'])
        self.base={'stamp':'old','items':[{'title':'原有'}],'pulse':{'rows':[{'id':'7'}]}}
        self.snap={'stamp':'new','items':[{'title':'新内容 <>&','change':'新增'}],'live':1}
        for target in self.paths[:-1]:
            target.write_bytes(('old '+target.name+'\r\n').encode())
        self.paths[-1].write_bytes(workspace(self.base).encode())
        self.original=self.files()
        self.start(patch.dict(sys.modules,front=self.front,valueboard=self.board))
        self.start(patch.object(refresh,'OUT',self.paths[-1]))
        self.start(patch.object(refresh,'render',workspace))

    def start(self,context):
        result=context.start()
        self.addCleanup(context.stop)
        return result

    def files(self):
        return {p:p.read_bytes() for p in self.root.iterdir()}

    def test_same_snapshot_in_all_four_views(self):
        refresh.publish(self.snap,self.base)
        self.assertEqual(self.files(),dict(zip(self.paths,[
            b.encode() for b in ('首页 new','简报 new','交流 new',workspace(self.snap))])))
        self.assertEqual(refresh.prior(refresh.OUT),self.snap)

    def test_first_run(self):
        for p in self.paths:p.unlink()
        refresh.publish(self.snap,{})
        self.assertEqual(set(self.files()),set(self.paths))
        self.assertEqual(refresh.prior(refresh.OUT),self.snap)

    def test_rollback_if_any_replacement_fails(self):
        replace=Path.replace
        for target in self.paths:
            def fail_one(path,destination):
                if destination==target and '.writing.' in path.name:
                    raise PermissionError('busy')
                return replace(path,destination)
            with self.subTest(target=target.name),patch.object(Path,'replace',fail_one):
                with self.assertRaises(PermissionError):
                    refresh.publish(self.snap,self.base)
                self.assertEqual(self.files(),self.original)

    def test_rollback_removes_newly_created_pages(self):
        for p in self.paths[:2]:p.unlink()
        expected=self.files()
        replace=Path.replace
        def fail_commit(path,destination):
            if destination==refresh.OUT:raise OSError('snapshot locked')
            return replace(path,destination)
        with patch.object(Path,'replace',fail_commit),self.assertRaises(OSError):
            refresh.publish(self.snap,self.base)
        self.assertEqual(self.files(),expected)

    def test_stale_snapshot_including_same_second(self):
        for old in (dict(self.base,stamp='older'),dict(self.base,items=[])):
            with self.assertRaises(RuntimeError):refresh.publish(self.snap,old)
            self.assertEqual(self.files(),self.original)

    def test_existing_lock_is_not_deleted(self):
        lock=refresh.OUT.with_suffix('.publishing')
        lock.write_bytes(b'another writer')
        expected=self.files()
        with self.assertRaises(RuntimeError):refresh.publish(self.snap,self.base)
        self.assertEqual(self.files(),expected)

    def test_external_edit_mid_publication_not_overwritten(self):
        replace=Path.replace
        def change_other_file(path,destination):
            result=replace(path,destination)
            if destination==self.front.FILE and '.writing.' in path.name:
                self.board.FILE.write_bytes(b'external edit')
            return result
        with patch.object(Path,'replace',change_other_file),self.assertRaises(RuntimeError):
            refresh.publish(self.snap,self.base)
        self.assertEqual(self.files(),{**self.original,self.board.FILE:b'external edit'})

    def test_failed_restore_keeps_recovery_copy(self):
        replace=Path.replace
        def busy(path,destination):
            if destination==refresh.OUT or (destination==self.front.BRIEF and '.previous.' in path.name):
                raise PermissionError('busy')
            return replace(path,destination)
        with patch.object(Path,'replace',busy),self.assertRaises(refresh.RollbackError):
            refresh.publish(self.snap,self.base)
        copies=list(self.root.glob('*.previous.*'))
        self.assertEqual(len(copies),1)
        self.assertEqual(copies[0].read_bytes(),self.original[self.front.BRIEF])
        for p in self.paths:
            if p!=self.front.BRIEF:self.assertEqual(p.read_bytes(),self.original[p])

    def test_wrong_snapshot_same_length_rejected(self):
        with patch.object(refresh,'render',lambda _:workspace(self.base)),self.assertRaises(RuntimeError):
            refresh.publish(self.snap,self.base)
        self.assertEqual(self.files(),self.original)

    def test_incomplete_brief_cannot_be_published(self):
        write=Path.write_text
        def truncate(path,body,**kw):
            return write(path,body[:-1] if path.name.startswith('简报.writing.') else body,**kw)
        with patch.object(Path,'write_text',truncate),self.assertRaises(RuntimeError):
            refresh.publish(self.snap,self.base)
        self.assertEqual(self.files(),self.original)

    def run_offline(self,collect):
        # Stub every external source, including enrichment and lifecycle checks.
        modules=dict(lifecycle=SimpleNamespace(collect=lambda *_:{'records':[{}]}),
                     enrich=SimpleNamespace(enrich=lambda *_:{}),
                     catalog=SimpleNamespace(build=lambda *_:{'rows':[]}),
                     deltas=SimpleNamespace(update=lambda *_:{}),
                     front_pulse=SimpleNamespace(collect=collect))
        with patch.dict(sys.modules,modules),patch.object(refresh,'collect',return_value=([],[])), \
             patch.object(refresh,'combine',return_value=self.snap),patch.object(refresh,'load',return_value=[]), \
             patch.object(refresh,'fetch',side_effect=AssertionError('network disabled')), \
             patch.object(sys,'argv',['refresh.py','--open']),patch('builtins.print'), \
             patch.object(refresh.os,'startfile',create=True,side_effect=OSError('no viewer')) as launch:
            refresh.run()
        launch.assert_called_once_with(str(self.front.FILE))
        return refresh.prior(refresh.OUT)

    def test_pulse_and_failed_launch_after_success(self):
        collect=Mock(return_value={'rows':[{'id':'9'}]})
        new=self.run_offline(collect)
        collect.assert_called_once_with(self.base['pulse'])
        self.assertEqual(new['pulse'],collect.return_value)
        self.assertEqual(self.front.BRIEF.read_text(encoding='utf-8'),'简报 new')

    def test_pulse_failure_preserves_previous_rows_and_warns(self):
        def fail(previous):
            previous['rows'].clear()
            raise TimeoutError()
        pulse=self.run_offline(fail)['pulse']
        self.assertEqual(pulse['rows'],self.base['pulse']['rows'])
        self.assertIn('TimeoutError',pulse['warning'])


if __name__=='__main__':
    unittest.main(verbosity=2)
