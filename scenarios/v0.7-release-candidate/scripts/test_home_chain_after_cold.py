"""A later cold-loaded home save must carry earlier isolation and accounting."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import sys
import tempfile
import unittest

root = Path(__file__).resolve().parents[2] / "v0.5-voyager" / "scripts"
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / "live"))
from contracts import home_saved_after_isolated_home
from driver import Live


class HomeChainAfterColdTests(unittest.TestCase):
    def test_new_home_save_preserves_unknown_actions_time_and_caller_spending(self):
        previous = dict(recoveryProfile='ordinary-owned-home', recoveryMode='default', sourceRole='primary',
            sourceTick=1000, planetId=104, spentGameTicks=200, returnReserveGameTicks=54000,
            cleanupReserveGameTicks=3000, originalActionsReconciled=False,
            originalUnknownActionsNeverReplayed=['old-move', 'old-menu'],
            expectedNativeVersion='native', nativeAssemblySha256='assembly',
            closedJourneyHome=dict(phase='completed', homePlanetId=104, completedSaveGameTick=950))
        current = dict(previous, sourceTick=1300, spentGameTicks=500, priorRpcCount=950)
        loaded = dict(sessionId='new-session', gameLoaded=True, ownedBySpherewright=True, writesAllowed=True,
            localPlanetId=104, gameTick=1010, gameVersion='native')
        menu = dict(actionId='distinct-menu', actionKind='return-to-main-menu', terminal=True,
            state='completed', succeeded=True, sessionId='new-session', planetId=104,
            startedAtGameTick=1250, completedAtGameTick=1300,
            mainMenuReturnReadback=dict(savedGameTick=1300, normalSaveConfirmed=True,
                completeSaveVerified=True, nativeEndRequested=True, mainMenuVerified=True))
        caller = dict(normalEof=True, processExitCode=0, readerThreadsStopped=True, priorRpcCount=500, requestCount=400)
        closed = dict(passed=True, gameStopped=True)
        backup = dict(complete=True, verified=True, latest=dict(primary=dict(gameTick=1300), lastExit=dict(gameTick=1300)))
        check = lambda: home_saved_after_isolated_home(current, previous, loaded, menu, caller, closed, backup)
        self.assertTrue(check())
        for obj, key, value in (
            (current, 'spentGameTicks', 499), (current, 'priorRpcCount', 899),
            (current, 'originalUnknownActionsNeverReplayed', ['old-move']),
            (current, 'returnReserveGameTicks', 1), (loaded, 'gameVersion', 'other'),
            (loaded, 'sessionId', 'other'), (menu, 'actionId', 'old-menu'),
            (menu['mainMenuReturnReadback'], 'completeSaveVerified', False),
            (caller, 'normalEof', False), (closed, 'gameStopped', False),
            (backup['latest']['primary'], 'gameTick', 1299),
        ):
            with self.subTest(key=key):
                old = obj[key]; obj[key] = value
                self.assertFalse(check()); obj[key] = old

    def test_driver_verifies_previous_isolation_and_all_extra_read_only_requests(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = {role: str(root / (role + '.dsv')) for role in ('primary', 'lastExit')}
            refs = {}
            for key in ('previousConfig', 'loadedSession', 'menuSave', 'callerClose', 'normalClose'):
                refs[key + 'Path'] = str(root / (key + '.json')); refs[key + 'Sha256'] = 'HASH'
            previous = dict(backupManifest=str(root / 'prior.json'), backupManifestSha256='HASH',
                savePaths=paths, homeAfterRemoteIsolation={'proved': True})
            older = dict(complete=True, verified=True,
                latest={role: dict(sha256='HASH') for role in paths},
                rows=[dict(originalPath=path, backupPath=str(root / (role + '-copy.dsv')), sha256='HASH')
                    for role, path in paths.items()])
            docs = {refs[key + 'Path']: {} for key in ('previousConfig', 'loadedSession', 'menuSave', 'callerClose', 'normalClose')}
            docs[refs['previousConfigPath']] = previous
            docs[previous['backupManifest']] = older
            docs[refs['loadedSessionPath']] = dict(saveName='primary')
            docs[refs['callerClosePath']] = dict(priorRpcCount=10, requestCount=20)
            current = dict(homeAfterHomeIsolation=refs, savePaths=paths, priorRpcCount=33,
                additionalReadOnlyObservers=[{'one': 'frozen'}])
            live = Live(SimpleNamespace(config={}))
            with patch('driver.sha', return_value='HASH'), patch('driver.read', side_effect=lambda p: docs[str(p)]), \
                 patch.object(live, 'assert_home_after_remote_isolated') as remote, \
                 patch('driver.verified_additional_readonly_rpc_count', return_value=3), \
                 patch('driver.home_saved_after_isolated_home', return_value=True) as contract:
                live.assert_home_after_home_isolated(current, {})
                remote.assert_called_once_with(previous, older)
                self.assertIs(contract.call_args.args[0], current)
                current['priorRpcCount'] = 32
                with self.assertRaisesRegex(RuntimeError, 'additional_readonly_rpc_not_carried'):
                    live.assert_home_after_home_isolated(current, {})

    def test_preflight_reuses_resolutions_and_clears_them_after_refusal(self):
        live = Live(SimpleNamespace(config={}))
        first_path = Path('first-target')
        second_path = Path('second-target')

        def refuse():
            self.assertEqual(first_path, live._resolve_historical_save_path('primary.dsv'))
            self.assertEqual(first_path, live._resolve_historical_save_path('primary.dsv'))
            raise RuntimeError('evidence refused')

        def succeed():
            return live._resolve_historical_save_path('primary.dsv')

        with patch.object(Path, 'resolve', side_effect=[first_path, second_path]) as resolve:
            with patch.object(live, '_offline_preflight', side_effect=refuse):
                with self.assertRaisesRegex(RuntimeError, 'evidence refused'):
                    live.offline_preflight()
            with patch.object(live, '_offline_preflight', side_effect=succeed):
                self.assertEqual(second_path, live.offline_preflight())
            self.assertEqual(2, resolve.call_count)

    def test_driver_checks_each_link_of_a_long_home_chain_and_rejects_a_cycle(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            paths = {role: str(directory / (role + '.dsv')) for role in ('primary', 'lastExit')}
            backup_path = str(directory / 'backup.json')
            backup = dict(complete=True, verified=True,
                latest={role: dict(sha256='HASH') for role in paths},
                rows=[dict(originalPath=path, backupPath=str(directory / (role + '-copy.dsv')), sha256='HASH')
                      for role, path in paths.items()])
            base = dict(savePaths=paths, backupManifest=backup_path, backupManifestSha256='HASH')
            earliest = dict(base, homeAfterRemoteIsolation={'proved': True})
            current = earliest
            documents = {backup_path: backup}
            records = dict(loadedSession=dict(saveName='primary'), menuSave={},
                           callerClose=dict(priorRpcCount=10, requestCount=20), normalClose={})
            for number in range(18):
                link_records = dict(records, previousConfig=current)
                refs = {}
                for key, record in link_records.items():
                    path = str(directory / f'{number}-{key}.json')
                    documents[path] = record
                    refs[key + 'Path'] = path
                    refs[key + 'Sha256'] = 'HASH'
                current = dict(base, homeAfterHomeIsolation=refs, priorRpcCount=30)

            live = Live(SimpleNamespace(config={}))
            with (
                patch('driver.sha', return_value='HASH'),
                patch('driver.read', side_effect=lambda path: documents[str(path)]),
                patch.object(live, 'assert_home_after_remote_isolated') as remote,
                patch('driver.home_saved_after_isolated_home', return_value=True) as contract,
            ):
                live.assert_home_after_home_isolated(current, backup)
                self.assertEqual(18, contract.call_count)
                remote.assert_called_once_with(earliest, backup)
                documents[current['homeAfterHomeIsolation']['previousConfigPath']] = current
                with self.assertRaisesRegex(RuntimeError, 'home_save_chain_cycle'):
                    live.assert_home_after_home_isolated(current, backup)


if __name__ == '__main__':
    unittest.main()
