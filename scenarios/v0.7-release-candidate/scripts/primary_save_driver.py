"""Single-writer continuation from the 0.7 saved primary, without action replay."""
import datetime as dt
import subprocess
from pathlib import Path

from factory import Factory
from driver import Live, ordinary_remote_prepare_arguments
from evidence import need, read, sha, native_file_proof
from mcp_client import Client
from contracts import validate_native_calls, validate_steps
from preserve_quarantined import closed_caller_for_preservation
from primary_save_policy import saved_primary_cut
import startup_to_action as gate


class PrimarySavedFactory(Factory):
    def offline_preflight(self):
        r, c = self.runtime, self.runtime.config
        r.stopped(); r.cohort(); r.verify_revision_stamps()
        lock = read(c['labSourceLock']); installed = lock.get('installed') or {}
        need((lock.get('spherewright') or {}).get('sourceSha') == c['sourceSha']
             and installed.get('sourceSha') == c['sourceSha'] and installed.get('verification') == 'disk_verified'
             and installed.get('runtimeState') == 'not_running', 'selected_or_installed_source_lock_mismatch')
        current = r.verify_backup()
        for ref in c['qualifiedInputs']:
            need(sha(ref['path']) == ref['sha256'], 'qualified_input_changed')
        historical = read(c['historicalIsolationConfigPath'])
        previous = read(c['previousCompleteBackupPath'])
        need(sha(c['historicalIsolationConfigPath']) == c['historicalIsolationConfigSha256']
             and sha(c['previousCompleteBackupPath']) == c['previousCompleteBackupSha256'], 'historic_isolation_input_changed')
        self.assert_remote_healthy_saved_isolated(historical, previous)
        need(historical.get('originalActionsReconciled') is False and c.get('originalActionsReconciled') is False
             and set(historical.get('originalUnknownActionsNeverReplayed') or ())
                 == set(c.get('originalUnknownActionsNeverReplayed') or ())
             and bool(c.get('originalUnknownActionsNeverReplayed')), 'original_unknowns_not_retained')
        refs = c['rc07Evidence']
        def frozen(key):
            row = refs[key]
            need(sha(row['path']) == row['sha256'], 'rc07_original_evidence_changed:' + key)
            return read(row['path'])
        need(saved_primary_cut(*(frozen(key) for key in ('pausedCut', 'hydrogen', 'blue', 'red', 'research',
                                                          'pausedSave', 'menuSave', 'normalClose')),
                               current, c['sourceTick']), 'current_saved_primary_chain_unproved')
        origin = Path(c['rc07OriginalWriter'])
        closed_caller_for_preservation(origin, c['rc07QuarantineActionId'])
        for original in c.get('terminalOriginalActions', ()):
            receipt = read(original['path'])
            need(sha(original['path']) == original['sha256'] and receipt.get('terminal') is True
                 and receipt.get('state') != 'outcome_unknown', 'terminal_original_evidence_changed')
        identity = Path(c['savePaths']['primary']).stem
        primary = native_file_proof(c['savePaths']['primary'], identity, include_world_identity=True)
        last_exit = native_file_proof(c['savePaths']['lastExit'], identity, include_world_identity=True)
        need(primary['gameTick'] == last_exit['gameTick'] == c['sourceTick']
             and primary['nativeWorldIdentitySha256'] == last_exit['nativeWorldIdentitySha256']
             and primary['sha256'] == current['latest']['primary']['sha256']
             and last_exit['sha256'] == current['latest']['lastExit']['sha256'], 'newest_native_source_changed')
        need(c['spentGameTicks'] == historical['spentGameTicks'] + c['sourceTick'] - historical['sourceTick']
             and c['returnReserveGameTicks'] == historical['returnReserveGameTicks']
             and c['cleanupReserveGameTicks'] == historical['cleanupReserveGameTicks']
             and c['maximumCumulativeGameTicks'] > c['spentGameTicks'] + c['returnReserveGameTicks'] + c['cleanupReserveGameTicks'],
             'actual_spending_or_reserve_not_carried_forward')
        qualified, sdk = read(c['qualificationPath']), read(c['sdkQualificationPath'])
        work = c['firstOperation']
        need(qualified.get('passed') is True and qualified.get('sourceSha') == c['sourceSha']
             and sdk.get('passed') is True and c['firstOperationReady'] is True
             and dict(work) == dict(kind='storage-transfer', direction='storage-to-player', entityId=271, itemId=1106, count=10),
             'source_sdk_or_first_operation_unqualified')
        need(type(self.prior_rpc_count) is int and 0 <= self.prior_rpc_count < c['maximumRpc'], 'rpc_budget_exhausted')
        self.c = Client(r.mcp_executable(), r.output / 'client', maximum=c['maximumRpc'] - self.prior_rpc_count,
                        seconds=c['maximumWallSeconds'], total_stdout_limit=c.get('maximumStdoutBytes', 64 * 1024 * 1024),
                        total_stderr_limit=c.get('maximumStderrBytes', 1024 * 1024))
        _, tools, _, _ = self.c.initialize()
        self.schemas = {tool['name']: tool['inputSchema'] for tool in tools}
        validate_steps(c['initialSteps']); validate_native_calls(c['initialSteps'], self.schemas)
        ctx = dict(sessionId='synthetic-session', planetId=c['planetId'])
        shape = [
            dict(kind='prepare-only', prepareTool='spherewright_prepare_resume_owned_game', arguments=
                 ordinary_remote_prepare_arguments(c, 'synthetic-token', dt.datetime.now(dt.timezone.utc))),
            dict(kind='prepare-only', prepareTool='spherewright_prepare_transfer', arguments=dict(
                **ctx, direction=work['direction'], storageEntityId=work['entityId'], itemId=work['itemId'],
                count=work['count'], expectedPlayerStateHash='synthetic-hash', expectedStorageStateHash='synthetic-hash')),
            dict(kind='prepare-only', prepareTool='spherewright_commit_transfer', arguments=dict(
                **ctx, planToken='synthetic-plan', idempotencyKey='00000000-0000-4000-8000-000000000001')),
        ]
        validate_native_calls(shape, self.schemas)
        self.steam = subprocess.check_output(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
            "(Get-ItemProperty -LiteralPath 'HKCU:/Software/Valve/Steam' -Name SteamExe).SteamExe"], text=True, timeout=10).strip()
        need(Path(self.steam).is_file(), 'steam_missing')
        limit = gate.startup_limit(c.get('startupLimitSeconds'))
        need(limit == 1200 and limit <= c['maximumWallSeconds'], 'startup_budget_not_predeclared')
        proof = {key: True for key in gate.READINESS_FLAGS if key != 'original_actions_reconciled'}
        proof.update(original_actions_reconciled=False, original_unknowns_isolated=True, sourceSha=c['sourceSha'],
                     completeBackupFiles=len(current['rows']), knownFloor=c['sourceTick'], startup_limit_seconds=limit)
        r.put('offline-ready.private.json', proof)
        return proof

    def verify_loaded(self, result, deadline):
        session = Live.verify_loaded(self, result, deadline)
        player = self.player()
        progression = self.call('spherewright_get_progression_state', self.ctx)
        need(progression.get('techQueue') == [1523] and progression.get('currentTechId') == 1523
             and player.get('mechaResearchItemBuffer') == []
             and not any(row.get('itemId') in (6001, 6002, 6003, 6004, 6005) and row.get('count', 0) > 0
                         for row in player.get('inventory', [])), 'cold_queue_or_empty_mecha_inputs_unproved')
        self.runtime.put('cold-queue-readback.private.json', dict(session=session, player=player, progression=progression,
            originalQueueNotReplayed=True))
        return session

    def retain_healthy_world_after_startup_failure(self, report):
        if report.unresolved_commit or self.active is not None or not self.loaded or self.c is None:
            return
        session = self.call('spherewright_get_session_state', {})
        if (session.get('gameLoaded') is True and session.get('ownedBySpherewright') is True
                and session.get('writesAllowed') is True and session.get('sessionId') == self.ctx.get('sessionId')
                and session.get('localPlanetId') == self.ctx.get('planetId')):
            self.runtime.put('startup-failure-healthy-hold.private.json', dict(
                retainedOriginalFailure=True, noReload=True, sameWriter=True, session=session))
            self.await_next_plan()
