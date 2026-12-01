import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

root = Path(__file__).resolve().parents[2] / 'v0.5-voyager' / 'scripts'
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / 'live'))
from driver import Live
from evidence import sha
from test_primary_save_policy import fixture


class HomePrimaryChainTests(unittest.TestCase):
    def setup_chain(self, folder):
        root = Path(folder)
        values = fixture()
        historical = {'originalActionsReconciled': False, 'originalUnknownActionsNeverReplayed': ['old-unknown']}
        prior_backup = {'complete': True, 'verified': True}

        def write(name, value):
            path = root / name
            path.write_text(json.dumps(value), encoding='utf-8')
            return str(path)

        history_path = write('history.json', historical)
        backup_path = write('prior-backup.json', prior_backup)
        roles = ('pausedCut', 'hydrogen', 'blue', 'red', 'research', 'pausedSave', 'menuSave', 'normalClose')
        evidence = {}
        for role, value in zip(roles, values[:8]):
            path = write(role + '.json', value)
            evidence[role] = {'path': path, 'sha256': sha(path)}
        old_writer = root / 'old-writer'
        old_writer.mkdir()
        (old_writer / 'client-close.private.json').write_text(json.dumps(
            {'normalEof': True, 'processExitCode': 0, 'readerThreadsStopped': True}), encoding='utf-8')
        previous = {'continuationProfile': 'rc07-saved-primary', 'sourceTick': 105,
                    'historicalIsolationConfigPath': history_path, 'historicalIsolationConfigSha256': sha(history_path),
                    'previousCompleteBackupPath': backup_path, 'previousCompleteBackupSha256': sha(backup_path),
                    'originalActionsReconciled': False, 'originalUnknownActionsNeverReplayed': ['old-unknown'],
                    'rc07Evidence': evidence, 'rc07OriginalWriter': str(old_writer), 'rc07QuarantineActionId': 'guard'}
        adapter = Live.__new__(Live)
        checked = []
        adapter.assert_remote_healthy_saved_isolated = lambda config, backup: checked.append((config, backup))
        return adapter, previous, values[8], checked

    def test_original_saved_cut_is_rechecked_before_home_continuation(self):
        with tempfile.TemporaryDirectory() as temp:
            adapter, previous, backup, checked = self.setup_chain(temp)
            adapter.assert_rc07_primary_history_isolated(previous, backup)
            self.assertEqual(1, len(checked))
            changed = copy.deepcopy(previous)
            changed['originalUnknownActionsNeverReplayed'] = ['different']
            with self.assertRaisesRegex(RuntimeError, 'unknowns_not_retained'):
                adapter.assert_rc07_primary_history_isolated(changed, backup)
            Path(previous['rc07Evidence']['hydrogen']['path']).write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'original_evidence_changed'):
                adapter.assert_rc07_primary_history_isolated(previous, backup)

    def test_missing_accepted_terminal_blocks_the_prior_caller(self):
        with tempfile.TemporaryDirectory() as temp:
            adapter, previous, backup, _ = self.setup_chain(temp)
            accepted = Path(previous['rc07OriginalWriter']) / 'old-accepted.private.json'
            accepted.write_text(json.dumps({'actionId': 'unresolved'}), encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'accepted_action_terminal_missing'):
                adapter.assert_rc07_primary_history_isolated(previous, backup)


if __name__ == '__main__':
    unittest.main()
