"""Cold-continue a normally closed owned Home without replaying prior actions."""
from pathlib import Path
import subprocess
import time

from contracts import home_saved_after_isolated_remote, validate_native_calls, validate_steps
from evidence import need, native_file_proof, read, sha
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
                     reconciledCurrentActions=count)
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
