import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent/'live'))
import read_only
from evidence import sha
from read_only import collect_resource_pages


class ResourcePaginationTests(unittest.TestCase):
    def setUp(self):
        self.ctx=dict(sessionId='owned',planetId=104)
        self.spec=dict(kind='vein',productItemId=1005,maximumPages=3)
        self.pages=[dict(sessionId='owned',planetId=104,snapshotId='same',capturedAtGameTick=50,
                         nodes=[dict(kind='vein',nodeId=1)],nextCursor='next'),
                    dict(sessionId='owned',planetId=104,snapshotId='same',capturedAtGameTick=50,
                         nodes=[dict(kind='vein',nodeId=2)],nextCursor=None)]

    def run_pages(self, pages=None, maximum=3):
        values=iter(pages or self.pages);calls=[];saved=[]
        def call(name,args):calls.append((name,args));return next(values)
        proof=collect_resource_pages(call,self.ctx,dict(self.spec,maximumPages=maximum),
                                     lambda i,value:saved.append((i,value)))
        return proof,calls,saved

    def test_same_client_consumes_all_pages_from_one_snapshot(self):
        proof,calls,saved=self.run_pages()
        self.assertEqual(dict(pages=2,nodes=2,complete=True,capturedAtGameTick=50),proof)
        self.assertEqual(['','next'],[call[1]['cursor'] for call in calls])
        self.assertEqual([0,1],[entry[0] for entry in saved])

    def test_mixed_or_duplicate_pages_and_exhausted_bound_fail_closed(self):
        for mutate,reason in (
            (lambda p:p[1].update(snapshotId='different'),'mixed_native_resource_snapshot'),
            (lambda p:p[1]['nodes'][0].update(nodeId=1),'duplicate_or_invalid_node'),
            (lambda p:p[1].update(nextCursor='next'),'cursor_repeated'),
        ):
            pages=copy.deepcopy(self.pages);mutate(pages)
            with self.subTest(reason=reason),self.assertRaisesRegex(RuntimeError,reason):self.run_pages(pages)
        with self.assertRaisesRegex(RuntimeError,'page_bound_reached'):self.run_pages(maximum=1)

    def test_large_explicit_selection_is_bounded_before_a_client_starts(self):
        with tempfile.TemporaryDirectory() as folder:
            plan=Path(folder)/'plan.json';q=dict(name='entity',tool='spherewright_inspect_factory_entity',arguments={'objectId':1})
            def run(count,samples=1):
                plan.write_text(json.dumps({'queries':[q]*count,'sampleCount':samples}),encoding='utf-8')
                args=['read_only.py','unused-config','unused-sha',str(plan),sha(plan),str(Path(folder)/'out')]
                with patch.object(sys,'argv',args),patch.object(read_only,'Runtime',side_effect=RuntimeError('envelope_passed')):
                    read_only.main()
            with self.assertRaisesRegex(RuntimeError,'envelope_passed'):run(154)
            with self.assertRaisesRegex(RuntimeError,'rejects_prepare_or_commit'):run(257)
            with self.assertRaisesRegex(RuntimeError,'query_budget_exceeded'):run(154,7)


if __name__=='__main__':unittest.main()
