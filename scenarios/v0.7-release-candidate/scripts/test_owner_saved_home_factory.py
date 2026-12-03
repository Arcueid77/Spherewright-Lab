import json
from pathlib import Path
import sys
import tempfile
import unittest

support = Path(__file__).resolve().parents[2] / 'v0.5-voyager' / 'scripts'
sys.path[:0] = [str(support / 'live'), str(support)]
from owner_saved_home_factory import (completed_handcraft, verify_completed_actions,
                                      verify_known_terminal_actions, verify_saved_home_successor)
from evidence import sha
from runtime import freeze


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

    def test_successor_actions_retain_known_failures_but_reject_unknown_or_replayed_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def write(name, value):
                path = root / name
                path.write_text(json.dumps(value), encoding='utf-8')
                return path
            write('first-accepted.private.json', {'actionId': 'one'})
            write('terminal-one.private.json', {'actionId': 'one', 'terminal': True, 'state': 'completed'})
            write('second-accepted.private.json', {'actionId': 'two'})
            second = write('terminal-two.private.json', {'actionId': 'two', 'terminal': True, 'state': 'action_failed'})
            self.assertEqual(2, verify_known_terminal_actions(root, {'old-unknown'}))
            with self.assertRaisesRegex(RuntimeError, 'accepted_action_identity_invalid'):
                verify_known_terminal_actions(root, {'two'})
            second.write_text(json.dumps({'actionId': 'two', 'terminal': True, 'state': 'outcome_unknown'}), encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'original_action_unresolved'):
                verify_known_terminal_actions(root, {'old-unknown'})

    def test_later_home_session_requires_exact_normal_close_backup_and_terminal_actions(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            writer = root / 'writer'; writer.mkdir()
            def write(path, value):
                path.write_text(json.dumps(value), encoding='utf-8')
                return {'path': str(path), 'sha256': sha(path)}
            save_paths = {role: str(root / name) for role, name in
                          (('primary', 'owned.dsv'), ('lastExit', '_lastexit_.dsv'))}
            rows = []
            latest = {}
            for role, original in save_paths.items():
                backup_path = root / (role + '-backup.dsv')
                backup_path.write_bytes((role + '-saved').encode())
                digest = sha(backup_path)
                rows.append(dict(originalPath=original, backupPath=str(backup_path), sha256=digest))
                latest[role] = dict(sha256=digest, gameTick=1000)
            old_backup = write(root / 'backup.json', dict(complete=True, verified=True, rows=rows, latest=latest))
            previous = dict(recoveryProfile='ordinary-owned-home', recoveryMode='default', sourceRole='primary',
                sourceTick=1000, planetId=104, spentGameTicks=200, returnReserveGameTicks=54000,
                cleanupReserveGameTicks=3000, originalActionsReconciled=False,
                originalUnknownActionsNeverReplayed=['old-move'], expectedNativeVersion='native',
                nativeAssemblySha256='assembly', savePaths=save_paths, backupManifest=old_backup['path'],
                backupManifestSha256=old_backup['sha256'], alreadyCountedRpcEventPaths=[],
                additionalReadOnlyObservers=[], closedJourneyHome=dict(phase='completed', homePlanetId=104,
                    completedSaveGameTick=950))
            previous_ref = write(root / 'previous.json', previous)
            write(writer / 'run-config-reference.private.json', previous_ref)
            loaded_ref = write(writer / 'loaded-session.private.json', dict(sessionId='session', saveName='owned',
                gameLoaded=True, ownedBySpherewright=True, writesAllowed=True, localPlanetId=104,
                gameTick=1010, gameVersion='native'))
            menu = dict(actionId='menu', actionKind='return-to-main-menu', terminal=True, state='completed',
                succeeded=True, sessionId='session', planetId=104, startedAtGameTick=1250,
                completedAtGameTick=1300, mainMenuReturnReadback=dict(savedGameTick=1300,
                    normalSaveConfirmed=True, completeSaveVerified=True, nativeEndRequested=True, mainMenuVerified=True))
            menu_ref = write(writer / 'terminal-menu.private.json', menu)
            write(writer / 'normal-save-menu-accepted.private.json', {'actionId': 'menu'})
            caller_ref = write(writer / 'client-close.private.json', dict(normalEof=True, processExitCode=0,
                readerThreadsStopped=True, priorRpcCount=500, requestCount=400))
            close_ref = write(writer / 'normal-close-result.private.json', dict(passed=True, gameStopped=True))
            current = dict(previous, sourceTick=1300, spentGameTicks=500, priorRpcCount=900,
                savedHomeSuccessor=dict(previousConfig=previous_ref, loadedSession=loaded_ref,
                    menuSave=menu_ref, callerClose=caller_ref, normalClose=close_ref,
                    writerDirectory=str(writer), additionalReadOnlyObservers=[]))
            backup = dict(complete=True, verified=True, latest=dict(primary=dict(gameTick=1300),
                                                                     lastExit=dict(gameTick=1300)))
            self.assertEqual(1, verify_saved_home_successor(current, backup))
            self.assertEqual(1, verify_saved_home_successor(freeze(current), backup))
            current['priorRpcCount'] = 899
            with self.assertRaisesRegex(RuntimeError, 'normal_save_chain_unproved'):
                verify_saved_home_successor(current, backup)
            current['priorRpcCount'] = 900
            prior_copy = Path(rows[0]['backupPath'])
            content = prior_copy.read_bytes()
            prior_copy.write_bytes(b'changed')
            with self.assertRaisesRegex(RuntimeError, 'previous_backup_copy_changed'):
                verify_saved_home_successor(current, backup)
            prior_copy.write_bytes(content)
            Path(menu_ref['path']).write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'successor_evidence_changed'):
                verify_saved_home_successor(current, backup)
