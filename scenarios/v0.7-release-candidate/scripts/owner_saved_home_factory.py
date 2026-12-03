"""Cold-continue a normally closed owned Home without replaying prior actions."""
from pathlib import Path
from collections.abc import Mapping
import subprocess
import time

from contracts import home_saved_after_isolated_home, home_saved_after_isolated_remote, validate_native_calls, validate_steps
from evidence import need, native_file_proof, read, sha, verified_additional_readonly_rpc_count
from factory import Factory
from driver import ToolRefused
from mcp_client import Client
import startup_to_action as gate


def verify_completed_actions(directory, reconciled):
    """One retained external read may settle a caller whose pipe closed mid-action."""
    accepted = {}
    for path in Path(directory).glob('*-accepted.private.json'):
        receipt = read(path)
        if receipt.get('actionId'):
            accepted[receipt['actionId']] = receipt
    reconciled_action = read(reconciled['path'])
    need(sha(reconciled['path']) == reconciled['sha256'], 'reconciled_original_changed')
    used_reconciliation = False
    for action_id, original in accepted.items():
        terminal_path = Path(directory) / ('terminal-' + action_id + '.private.json')
        if terminal_path.is_file():
            result = read(terminal_path)
        else:
            need(action_id == reconciled_action.get('actionId'), 'accepted_original_not_reconciled')
            result = reconciled_action
            used_reconciliation = True
        need(result.get('actionId') == action_id and result.get('terminal') is True
             and result.get('state') != 'outcome_unknown', 'accepted_original_unresolved')
    need(used_reconciliation and reconciled_action.get('succeeded') is True
         and reconciled_action.get('state') == 'completed', 'faulted_caller_outcome_not_proved')
    return len(accepted)


def verify_known_terminal_actions(directory, isolated):
    """Every accepted action of a normally closed successor keeps its own terminal."""
    directory = Path(directory).resolve()
    accepted = set()
    for path in directory.glob('*-accepted.private.json'):
        receipt = read(path)
        action_id = receipt.get('actionId')
        need(isinstance(action_id, str) and action_id and action_id not in accepted
             and action_id not in isolated, 'successor_accepted_action_identity_invalid')
        accepted.add(action_id)
        terminal_path = (directory / ('terminal-' + action_id + '.private.json')).resolve()
        need(terminal_path.parent == directory, 'successor_terminal_path_outside_writer')
        terminal = read(terminal_path)
        need(terminal.get('actionId') == action_id and terminal.get('terminal') is True
             and terminal.get('state') not in (None, 'outcome_unknown'),
             'successor_original_action_unresolved')
    need(bool(accepted), 'successor_original_actions_missing')
    return len(accepted)


def verify_saved_home_successor(config, backup):
    """Carry a later healthy Home session without weakening its older isolation."""
    total = 0
    seen = set()
    while config.get('savedHomeSuccessor') is not None:
        link = config['savedHomeSuccessor']
        need(isinstance(link, Mapping), 'successor_evidence_invalid')

        def frozen(name):
            ref = link[name]
            need(sha(ref['path']) == ref['sha256'], 'successor_evidence_changed:' + name)
            return read(ref['path'])

        previous_path = Path(link['previousConfig']['path']).resolve()
        need(previous_path not in seen, 'successor_config_cycle')
        seen.add(previous_path)
        previous = frozen('previousConfig')
        loaded = frozen('loadedSession')
        menu = frozen('menuSave')
        caller = frozen('callerClose')
        closed = frozen('normalClose')
        directory = Path(link['writerDirectory']).resolve()
        config_ref = read(directory / 'run-config-reference.private.json')
        need(Path(config_ref['path']).resolve() == previous_path
             and config_ref['sha256'] == link['previousConfig']['sha256'], 'successor_writer_config_changed')
        need(Path(link['loadedSession']['path']).resolve() == directory / 'loaded-session.private.json'
             and Path(link['menuSave']['path']).resolve() == directory / ('terminal-' + menu.get('actionId', '') + '.private.json')
             and Path(link['callerClose']['path']).resolve() == directory / 'client-close.private.json'
             and Path(link['normalClose']['path']).resolve() == directory / 'normal-close-result.private.json',
             'successor_evidence_mixed_between_callers')
        need(all(Path(previous['savePaths'][role]).resolve() == Path(config['savePaths'][role]).resolve()
                 for role in ('primary', 'lastExit'))
             and loaded.get('saveName') == Path(config['savePaths']['primary']).stem,
             'successor_save_identity_changed')
        need(sha(previous['backupManifest']) == previous['backupManifestSha256'], 'successor_previous_backup_changed')
        older = read(previous['backupManifest'])
        need(older.get('complete') is True and older.get('verified') is True, 'successor_previous_backup_unproved')
        for role in ('primary', 'lastExit'):
            source = Path(previous['savePaths'][role]).resolve()
            rows = [row for row in older['rows'] if Path(row['originalPath']).resolve() == source]
            need(len(rows) == 1 and rows[0]['sha256'] == older['latest'][role]['sha256']
                 and sha(rows[0]['backupPath']) == rows[0]['sha256'], 'successor_previous_backup_copy_changed')
        need(home_saved_after_isolated_home(config, previous, loaded, menu, caller, closed, backup),
             'successor_normal_save_chain_unproved')
        already = list(previous.get('alreadyCountedRpcEventPaths', ()))
        already += [ref['events']['path'] for ref in previous.get('additionalReadOnlyObservers', ())]
        extra = verified_additional_readonly_rpc_count(link.get('additionalReadOnlyObservers', ()), already)
        need(config['priorRpcCount'] >= caller['priorRpcCount'] + caller['requestCount'] + extra,
             'successor_observer_rpc_not_carried')
        total += verify_known_terminal_actions(directory, set(config['originalUnknownActionsNeverReplayed']))
        config, backup = previous, older
    return total


def completed_handcraft(result, recipe_id, executions, item_id):
    proof = result.get('handcraftReadback') or {}
    return (result.get('actionKind') == 'handcraft' and result.get('terminal') is True
            and result.get('state') == 'completed' and result.get('succeeded') is True
            and proof.get('version') == 1 and proof.get('recipeId') == recipe_id
            and proof.get('requestedExecutions') == executions and proof.get('originalTaskBound') is True
            and proof.get('remainingExecutions') == 0 and proof.get('nativeTaskInQueue') is False
            and proof.get('undeliveredProductCount') == 0 and proof.get('inventoryProductsObserved') is True
            and sum(row.get('delta', 0) for row in result.get('itemDeltas', [])
                    if row.get('itemId') == item_id) == executions)


class OwnerSavedHomeFactory(Factory):
    def offline_preflight(self):
        r, c = self.runtime, self.runtime.config
        r.stopped()
        r.cohort()
        r.verify_revision_stamps()
        current = r.verify_backup()
        lock = read(c['labSourceLock'])
        need(lock['spherewright']['sourceSha'] == c['sourceSha']
             and lock['installed']['sourceSha'] == c['sourceSha']
             and lock['installed']['verification'] == 'disk_verified', 'installed_source_changed')
        for item in c['qualifiedInputs']:
            need(sha(item['path']) == item['sha256'], 'qualified_input_changed')
        need(read(c['qualificationPath'])['passed'] and read(c['sdkQualificationPath'])['passed'],
             'source_or_sdk_unqualified')

        links = c['ownerSavedHomeEvidence']
        def frozen(name):
            reference = links[name]
            need(sha(reference['path']) == reference['sha256'], 'source_evidence_changed:' + name)
            return read(reference['path'])

        previous = frozen('previousConfig')
        old_home = frozen('priorHomeConfig')
        old_backup = read(old_home['backupManifest'])
        need(sha(old_home['backupManifest']) == old_home['backupManifestSha256'],
             'previous_home_backup_changed')
        # Preserve the original authorized discard and every older isolation.
        self._historical_save_paths = {}
        try:
            self.assert_home_primary_discard_source(old_home, old_backup)
        finally:
            self._historical_save_paths = None
        need(set(c['originalUnknownActionsNeverReplayed']) == set(previous['originalUnknownActionsNeverReplayed'])
             == set(old_home['originalUnknownActionsNeverReplayed']), 'isolated_actions_changed')
        for role in ('primary', 'lastExit'):
            need(Path(previous['savePaths'][role]).resolve() == Path(c['savePaths'][role]).resolve(),
                 'saved_world_path_changed')

        need(home_saved_after_isolated_remote(c, previous, frozen('loadedRemoteSession'),
             frozen('returnFlight'), frozen('homeSave'), frozen('menuSave'),
             frozen('normalClose'), current), 'latest_home_return_and_save_not_proved')
        pause = frozen('pauseIntent')
        before = frozen('beforeSave')
        terminal = frozen('reconciledAction')
        need(pause['suspendFurtherWork'] and pause['originalFinishedAction'] == terminal['actionId']
             and terminal['terminal'] and terminal['succeeded'] and terminal['state'] == 'completed'
             and before['gameTick'] >= pause['observedLiveFloor']
             and before['sessionId'] == frozen('menuSave')['sessionId']
             and before['ownedBySpherewright'] and before['writesAllowed'],
             'paused_action_or_live_progress_not_preserved')
        closed = frozen('callerClose')
        need(closed['normalEof'] and closed['readerThreadsStopped'] and closed['processExitCode'] == 0,
             'preservation_caller_not_closed')
        count = verify_completed_actions(links['originalWriter']['path'], links['reconciledAction'])
        successor_count = verify_saved_home_successor(c, current)
        need(c['priorRpcCount'] >= closed['priorRpcCount'] + closed['requestCount']
             and c['maximumCumulativeGameTicks'] > c['spentGameTicks']
                 + c['returnReserveGameTicks'] + c['cleanupReserveGameTicks'], 'actual_budget_not_carried')

        identity = Path(c['savePaths']['primary']).stem
        primary = native_file_proof(c['savePaths']['primary'], identity, include_world_identity=True)
        last_exit = native_file_proof(c['savePaths']['lastExit'], identity, include_world_identity=True)
        need(primary['gameTick'] == last_exit['gameTick'] == c['sourceTick']
             and primary['nativeWorldIdentitySha256'] == last_exit['nativeWorldIdentitySha256']
             and all(proof['sha256'] == current['latest'][role]['sha256']
                     for role, proof in (('primary', primary), ('lastExit', last_exit))),
             'latest_complete_save_identity_changed')

        work = c['firstOperation']
        need(work.get('kind') == 'handcraft' and work['recipeId'] > 0 and work['count'] > 0
             and work['itemId'] > 0, 'first_actual_handcraft_invalid')
        self.c = Client(r.mcp_executable(), r.output/'client',
                        maximum=c['maximumRpc']-c['priorRpcCount'], seconds=c['maximumWallSeconds'],
                        total_stdout_limit=c['maximumStdoutBytes'], total_stderr_limit=c['maximumStderrBytes'])
        _, tools, _, _ = self.c.initialize()
        self.schemas = {tool['name']: tool['inputSchema'] for tool in tools}
        validate_steps(c['initialSteps'])
        validate_native_calls(c['initialSteps'], self.schemas)
        validate_native_calls([dict(kind='prepare-only', prepareTool='spherewright_prepare_handcraft',
             arguments=dict(recipeId=work['recipeId'], count=work['count'],
                            expectedPlayerStateHash='offline-shape'))], self.schemas)
        self.steam = subprocess.check_output(['powershell.exe','-NoProfile','-NonInteractive','-Command',
            "(Get-ItemProperty -LiteralPath 'HKCU:/Software/Valve/Steam' -Name SteamExe).SteamExe"],
            text=True, timeout=10).strip()
        need(Path(self.steam).is_file(), 'steam_missing')
        proof = {key: True for key in gate.READINESS_FLAGS}
        proof.update(original_actions_reconciled=False, original_unknowns_isolated=True,
                     sourceSha=c['sourceSha'], completeBackupFiles=len(current['rows']),
                     knownFloor=c['sourceTick'], startup_limit_seconds=c['startupLimitSeconds'],
                     reconciledCurrentActions=count, successorTerminalActions=successor_count)
        r.put('offline-ready.private.json', proof)
        return proof

    def prepare_first_work(self, loaded, deadline):
        work = self.runtime.config['firstOperation']
        for attempt in range(16):
            need(time.monotonic() < deadline, 'first_handcraft_startup_deadline_exhausted')
            player = self.player()
            self.first_before = player
            need(player.get('handcraftQueue') == [], 'saved_replicator_queue_is_not_idle')
            try:
                plan = self.call('spherewright_prepare_handcraft',
                                 dict(self.ctx, recipeId=work['recipeId'], count=work['count'],
                                      expectedPlayerStateHash=player['stateHash']))
                break
            except ToolRefused as error:
                if error.error.get('code') != 'STALE_STATE' or self.active is not None or attempt == 15:
                    raise
                self.runtime.put(f'first-handcraft-unaccepted-stale-{attempt:02d}.private.json',
                                 dict(error=error.error, actionAccepted=False))
                time.sleep(.1)
        need(plan.get('prepared') is True and plan.get('commitAllowedNow') is True
             and not plan.get('commitBlockers') and plan.get('handcraftReadbackVersion') == 1,
             'normal_refinery_handcraft_not_ready')
        self.runtime.put('first-handcraft-plan.private.json', plan)
        return dict(action_kind='handcraft', tool='spherewright_commit_handcraft', prepared=plan)

    def verify_progress(self, prepared, result):
        work = self.runtime.config['firstOperation']
        verified = completed_handcraft(result, work['recipeId'], work['count'], work['itemId'])
        self.runtime.put('actual-progress.private.json', dict(
            verified=verified, actionId=result['actionId'], originalSameTickReceipt=result, noReplay=True))
        return verified

    def retain_healthy_world_after_startup_failure(self, report):
        if report.unresolved_commit or self.active is not None or not self.loaded or self.c is None:
            return
        state = self.call('spherewright_get_session_state', {})
        if (state.get('gameLoaded') is True and state.get('ownedBySpherewright') is True
                and state.get('writesAllowed') is True and state.get('sessionId') == self.ctx['sessionId']):
            self.runtime.put('startup-failure-healthy-hold.private.json',
                             dict(noReload=True, sameWriter=True, state=state))
            self.await_next_plan()
