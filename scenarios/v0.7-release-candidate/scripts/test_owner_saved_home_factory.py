import json
from pathlib import Path
import sys
import tempfile
import unittest

support = Path(__file__).resolve().parents[2] / 'v0.5-voyager' / 'scripts'
sys.path[:0] = [str(support / 'live'), str(support)]
from owner_saved_home_factory import completed_handcraft, verify_completed_actions
from evidence import sha


class SavedHomeReconciliationTests(unittest.TestCase):
    def test_first_work_requires_original_native_completion_and_real_output(self):
        receipt = dict(actionKind='handcraft', terminal=True, state='completed', succeeded=True,
            itemDeltas=[dict(itemId=2308, delta=2)],
            handcraftReadback=dict(version=1, recipeId=15, requestedExecutions=2,
                originalTaskBound=True, remainingExecutions=0, nativeTaskInQueue=False,
                undeliveredProductCount=0, inventoryProductsObserved=True))
        self.assertTrue(completed_handcraft(receipt, 15, 2, 2308))
        receipt['handcraftReadback']['nativeTaskInQueue'] = True
        self.assertFalse(completed_handcraft(receipt, 15, 2, 2308))
        receipt['handcraftReadback']['nativeTaskInQueue'] = False
        receipt['itemDeltas'][0]['delta'] = 1
        self.assertFalse(completed_handcraft(receipt, 15, 2, 2308))

    def test_one_original_can_be_reconciled_from_its_exact_external_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def write(name, value):
                path = root/name
                path.write_text(json.dumps(value), encoding='utf-8')
                return path
            write('first-accepted.private.json', {'actionId': 'one'})
            write('second-accepted.private.json', {'actionId': 'two'})
            write('terminal-one.private.json', {'actionId': 'one', 'terminal': True, 'state': 'completed'})
            external = write('external.json', {'actionId': 'two', 'terminal': True,
                                               'state': 'completed', 'succeeded': True})
            reference = dict(path=str(external), sha256=sha(external))
            self.assertEqual(2, verify_completed_actions(root, reference))
            external.write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'reconciled_original_changed'):
                verify_completed_actions(root, reference)
