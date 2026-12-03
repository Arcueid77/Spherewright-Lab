import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from blueprint_evidence import audit_progress, construction_budget, explicit_blueprint


class BlueprintEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.site = [dict(index=0, itemId=2001), dict(index=1, itemId=2001), dict(index=2, itemId=2011)]
        self.completed = dict(index=0, state='completed', prebuildId=1, entityId=10,
            submittedAtGameTick=100, completedAtGameTick=110, inventoryBefore=8, inventoryAfter=7,
            beforeInventoryHash='before', afterInventoryHash='after')
        self.unsubmitted = lambda i: dict(index=i, state='not_submitted', prebuildId=None, entityId=None,
            inventoryBefore=None, inventoryAfter=None)
        self.progress = dict(buildId='exact-build', blueprintHash='exact-code', persistenceHealthy=True,
            freshWorldReconciled=True, doNotReplayWholeBlueprint=True, blockers=[], phase='paused',
            submittedCount=1, completedCount=1, objects=[self.completed, self.unsubmitted(1), self.unsubmitted(2)],
            site=dict(objects=self.site))

    def test_file_source_is_explicit_and_byte_bound(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'given.txt'; path.write_text('BLUEPRINT:sample\n', encoding='utf-8')
            digest = hashlib.sha256(path.read_bytes()).hexdigest().upper()
            self.assertEqual('BLUEPRINT:sample', explicit_blueprint({'filePath': str(path), 'sha256': digest}))
            self.assertEqual('BLUEPRINT:literal', explicit_blueprint({'code': 'BLUEPRINT:literal'}))
            path.write_text('BLUEPRINT:changed', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'file_changed'):
                explicit_blueprint({'filePath': str(path), 'sha256': digest})
            with self.assertRaisesRegex(ValueError, 'source_required'):
                explicit_blueprint({'filePath': str(path), 'sha256': digest, 'code': 'BLUEPRINT:other'})

    def test_exact_remaining_budget_cannot_spend_reserved_or_extra_material(self):
        budget = [dict(itemId=2001, count=1, direction='consume'), dict(itemId=2011, count=1, direction='consume')]
        self.assertEqual({2001: 1, 2011: 1}, construction_budget(self.site, {0}, budget,
            {'2001': 8, '2011': 3}, {2001: 6}, {'other': dict(itemId=2001, count=1)}))
        with self.assertRaisesRegex(ValueError, 'ceiling_exceeded'):
            construction_budget(self.site, {0}, budget, {'2001': 7, '2011': 3}, {2001: 6},
                                {'other': dict(itemId=2001, count=1)})
        with self.assertRaisesRegex(ValueError, 'budget_mismatch'):
            construction_budget(self.site, {0}, budget + [budget[0]], {'2001': 20, '2011': 3}, {}, {})

    def test_native_action_budget_keeps_exact_blueprint_cost_and_unknown_quarantine(self):
        budget = [dict(itemId=2001, count=1, direction='consume'), dict(itemId=2011, count=1, direction='consume')]
        self.assertEqual({2001: 1, 2011: 1}, construction_budget(
            self.site, {0}, budget, {}, {2001: 100}, {}, 'native_action_budget'))
        with self.assertRaisesRegex(ValueError, 'reservation'):
            construction_budget(self.site, {0}, budget, {}, {}, {'unknown': dict(itemId=2303, count=1)}, 'native_action_budget')
        with self.assertRaisesRegex(ValueError, 'budget_mismatch'):
            construction_budget(self.site, {0}, budget[:1], {}, {}, {}, 'native_action_budget')
        with self.assertRaisesRegex(ValueError, 'unknown_material_policy'):
            construction_budget(self.site, {0}, budget, {}, {}, {}, 'other')

    def test_cold_resume_requires_the_same_paid_objects_and_unique_debits(self):
        first = audit_progress(self.progress, 'exact-build', 'exact-code')
        self.assertEqual({2001: 1}, first['paidByItem']); self.assertEqual(2, first['remaining'])
        interrupted = copy.deepcopy(self.progress); interrupted['phase'] = 'interrupted_requires_fresh_prepare'
        self.assertEqual(2, audit_progress(interrupted, 'exact-build', 'exact-code')['remaining'])
        later = copy.deepcopy(self.progress)
        later['objects'][1] = dict(self.completed, index=1, prebuildId=2, entityId=11,
                                   submittedAtGameTick=120, completedAtGameTick=130,
                                   inventoryBefore=7, inventoryAfter=6)
        later['submittedCount'] = later['completedCount'] = 2
        self.assertEqual({2001: 2}, audit_progress(later, 'exact-build', 'exact-code', first['completed'])['paidByItem'])
        recycled = copy.deepcopy(later); recycled['objects'][1]['prebuildId'] = 1
        self.assertEqual(2, len(audit_progress(recycled, 'exact-build', 'exact-code', first['completed'])['completed']))
        recycled['objects'][1]['submittedAtGameTick'] = 105
        with self.assertRaisesRegex(ValueError, 'prebuild_reuse_unresolved'):
            audit_progress(recycled, 'exact-build', 'exact-code', first['completed'])
        for key, value, reason in (('entityId', 10, 'identity_unproved'), ('prebuildId', 0, 'debit_unproved'),
                                   ('inventoryAfter', 7, 'debit_unproved')):
            changed = copy.deepcopy(later); changed['objects'][1][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, reason):
                audit_progress(changed, 'exact-build', 'exact-code', first['completed'])
        later['objects'][0]['entityId'] = 12
        with self.assertRaisesRegex(ValueError, 'previous_object_changed'):
            audit_progress(later, 'exact-build', 'exact-code', first['completed'])

    def test_pending_or_unknown_work_is_never_claimed_settled(self):
        self.progress['objects'][1] = dict(self.completed, index=1, state='pending_construction', prebuildId=2,
            entityId=None, completedAtGameTick=None, inventoryBefore=7, inventoryAfter=6)
        self.progress['submittedCount'] = 2
        with self.assertRaisesRegex(ValueError, 'not_safely_settled'):
            audit_progress(self.progress, 'exact-build', 'exact-code')
        self.assertEqual({2001: 2}, audit_progress(self.progress, 'exact-build', 'exact-code', require_settled=False)['paidByItem'])
        self.progress['objects'][1]['state'] = 'outcome_unknown'
        with self.assertRaisesRegex(ValueError, 'not_safely_settled'):
            audit_progress(self.progress, 'exact-build', 'exact-code', require_settled=False)


if __name__ == '__main__':
    unittest.main()
