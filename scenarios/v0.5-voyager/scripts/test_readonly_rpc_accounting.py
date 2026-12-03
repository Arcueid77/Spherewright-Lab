from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'live'))
from evidence import sha, verified_additional_readonly_rpc_count


class ReadOnlyRpcAccountingTests(unittest.TestCase):
    def fixture(self, base, tool='spherewright_get_session_state', count=2):
        root = Path(base) / 'observer'
        (root / 'client').mkdir(parents=True)
        close = {'requestCount': count, 'normalEof': True, 'processExitCode': 0,
                 'readerThreadsStopped': True, 'phaseClosed': True}
        complete = {'passed': True, 'gameCommits': 0, 'prepares': 0, 'saves': 0, 'loads': 0,
                    'noGameWriterCreated': True}
        paths = {'close': root / 'client-close.private.json', 'complete': root / 'read-only-complete.private.json',
                 'events': root / 'client/client-events.private.jsonl', 'rpc': root / 'client/rpc.jsonl'}
        paths['close'].write_text(json.dumps(close), encoding='utf-8')
        paths['complete'].write_text(json.dumps(complete), encoding='utf-8')
        paths['events'].write_text('\n'.join(json.dumps({'kind': 'request_dispatch', 'requestCount': i})
                                             for i in (1, 2)) + '\n', encoding='utf-8')
        requests = [{'method': 'initialize'}, {'method': 'tools/call', 'params': {'name': tool}}]
        paths['rpc'].write_text('\n'.join(json.dumps({'request': req}) for req in requests) + '\n', encoding='utf-8')
        return {key: {'path': str(path), 'sha256': sha(path)} for key, path in paths.items()}

    def test_closed_read_only_requests_are_added_once(self):
        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp)
            self.assertEqual(2, verified_additional_readonly_rpc_count([ref]))
            self.assertEqual(2, verified_additional_readonly_rpc_count((ref,)))
            with self.assertRaisesRegex(RuntimeError, 'already_counted'):
                verified_additional_readonly_rpc_count([ref, ref])
            with self.assertRaisesRegex(RuntimeError, 'already_counted'):
                verified_additional_readonly_rpc_count([ref], [ref['events']['path']])

    def test_many_distinct_observers_remain_bounded_and_deduplicated(self):
        with tempfile.TemporaryDirectory() as temp:
            refs = [self.fixture(Path(temp) / str(index)) for index in range(70)]
            self.assertEqual(140, verified_additional_readonly_rpc_count(refs))
            with self.assertRaisesRegex(RuntimeError, 'already_counted'):
                verified_additional_readonly_rpc_count(refs + [refs[0]])
            with self.assertRaisesRegex(RuntimeError, 'additional_observer_list_invalid'):
                verified_additional_readonly_rpc_count(refs + [refs[0]] * 187)

    def test_write_requests_and_count_mismatch_refuse(self):
        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp, tool='spherewright_commit_build')
            with self.assertRaisesRegex(RuntimeError, 'not_read_only'):
                verified_additional_readonly_rpc_count([ref])

        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp)
            path = Path(ref['complete']['path'])
            data = json.loads(path.read_text(encoding='utf-8'))
            data['saves'] = 1
            path.write_text(json.dumps(data), encoding='utf-8')
            ref['complete']['sha256'] = sha(path)
            with self.assertRaisesRegex(RuntimeError, 'not_closed_read_only'):
                verified_additional_readonly_rpc_count([ref])
        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp, count=3)
            with self.assertRaisesRegex(RuntimeError, 'dispatch_count_mismatch'):
                verified_additional_readonly_rpc_count([ref])

    def test_changed_receipt_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp)
            Path(ref['close']['path']).write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'evidence_changed'):
                verified_additional_readonly_rpc_count([ref])

    def test_legacy_read_only_receipt_without_save_counters_still_requires_read_only_rpc(self):
        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp)
            path = Path(ref['complete']['path'])
            data = json.loads(path.read_text(encoding='utf-8'))
            del data['saves'], data['loads']
            path.write_text(json.dumps(data), encoding='utf-8')
            ref['complete']['sha256'] = sha(path)
            self.assertEqual(2, verified_additional_readonly_rpc_count([ref]))

            rpc = Path(ref['rpc']['path'])
            rows = [json.loads(line) for line in rpc.read_text(encoding='utf-8').splitlines()]
            rows[1]['request']['params']['name'] = 'spherewright_commit_save'
            rpc.write_text('\n'.join(json.dumps(row) for row in rows) + '\n', encoding='utf-8')
            ref['rpc']['sha256'] = sha(rpc)
            with self.assertRaisesRegex(RuntimeError, 'not_read_only'):
                verified_additional_readonly_rpc_count([ref])

    def test_failed_but_closed_read_only_observer_is_counted_without_claiming_success(self):
        with tempfile.TemporaryDirectory() as temp:
            ref = self.fixture(temp)
            old = Path(ref.pop('complete')['path']); old.unlink()
            failure = old.with_name('read-only-failure.private.json')
            failure.write_text(json.dumps({'error': 'STALE_CURSOR', 'gameCommits': 0, 'prepares': 0,
                                           'noGameWriterCreated': True}), encoding='utf-8')
            ref['failure'] = {'path': str(failure), 'sha256': sha(failure)}
            self.assertEqual(2, verified_additional_readonly_rpc_count([ref]))
            failure.write_text(json.dumps({'error': 'STALE_CURSOR', 'gameCommits': 1, 'prepares': 0,
                                           'noGameWriterCreated': True}), encoding='utf-8')
            ref['failure']['sha256'] = sha(failure)
            with self.assertRaisesRegex(RuntimeError, 'not_closed_read_only'):
                verified_additional_readonly_rpc_count([ref])


if __name__ == '__main__':
    unittest.main()
