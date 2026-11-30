"""Single-writer 0.7 continuation through the exact newer fixed LastExit."""
from pathlib import Path
import datetime as dt
import subprocess
import time

from factory import Factory
from driver import ToolRefused
from evidence import need, read, sha, native_file_proof
from mcp_client import Client
from contracts import validate_native_calls, validate_steps, resume_admission_echo
from driver import ordinary_remote_prepare_arguments
from saved_space import exact_last_exit_echo, saved_identity_token
import startup_to_action as gate
from latest_save_policy import latest_source_matches, opened_latest, research_candidate, isolated_research_storage
from menu_backup import create_menu_backup


class LatestSaveFactory(Factory):
    def offline_preflight(self):
        r = self.runtime
        c = r.config
        r.stopped()
        r.cohort()
        r.verify_revision_stamps()
        locked = read(c["labSourceLock"])
        installed = locked.get("installed") or {}
        need((locked.get("spherewright") or {}).get("sourceSha") == c["sourceSha"]
             and installed.get("sourceSha") == c["sourceSha"]
             and installed.get("verification") == "disk_verified" and installed.get("runtimeState") == "not_running",
             "selected_or_installed_source_lock_mismatch")
        current = r.verify_backup()
        historical_path = Path(c["historicalIsolationConfigPath"])
        need(sha(historical_path) == c["historicalIsolationConfigSha256"], "historical_isolation_input_changed")
        historical = read(historical_path)
        previous_path = Path(c["previousCompleteBackupPath"])
        need(sha(previous_path) == c["previousCompleteBackupSha256"], "historical_backup_manifest_changed")
        previous = read(previous_path)
        self.assert_remote_healthy_saved_isolated(historical, previous)
        need(historical.get("originalActionsReconciled") is False
             and c.get("originalActionsReconciled") is False
             and set(historical.get("originalUnknownActionsNeverReplayed") or ())
                 == set(c.get("originalUnknownActionsNeverReplayed") or ())
             and bool(c.get("originalUnknownActionsNeverReplayed")), "original_unknowns_not_retained")
        for original in c.get("terminalOriginalActions", ()):
            receipt = read(original["path"])
            need(sha(original["path"]) == original["sha256"] and receipt.get("terminal") is True
                 and receipt.get("state") != "outcome_unknown", "terminal_original_evidence_changed")
        identity = Path(c["savePaths"]["primary"]).stem
        primary = native_file_proof(c["savePaths"]["primary"], identity, include_world_identity=True)
        last_exit = native_file_proof(c["savePaths"]["lastExit"], identity, include_world_identity=True)
        need(latest_source_matches(primary, last_exit, previous, current, c["sourceTick"]),
             "latest_fixed_save_identity_or_backup_unproved")
        need(c["spentGameTicks"] == historical["spentGameTicks"] + c["sourceTick"] - historical["sourceTick"]
             and c["returnReserveGameTicks"] == historical["returnReserveGameTicks"]
             and c["cleanupReserveGameTicks"] == historical["cleanupReserveGameTicks"]
             and c["maximumCumulativeGameTicks"] > c["spentGameTicks"] + c["returnReserveGameTicks"] + c["cleanupReserveGameTicks"],
             "actual_spending_or_reserve_not_carried_forward")
        for ref in c["qualifiedInputs"]:
            need(sha(ref["path"]) == ref["sha256"], "qualified_input_changed")
        qualified = read(c["qualificationPath"])
        sdk = read(c["sdkQualificationPath"])
        need(qualified.get("passed") is True and qualified.get("sourceSha") == c["sourceSha"]
             and sdk.get("passed") is True and c["firstOperationReady"] is True
             and c["firstOperation"].get("kind") == "research-or-isolated-matrix-transfer"
             and c["firstOperation"].get("maximumPerMatrix") == 6000
             and c["firstOperation"].get("maximumTransfer") == 10000
             and c["firstOperation"].get("maximumStoragePages") == 4, "source_sdk_or_first_operation_unqualified")
        need(type(self.prior_rpc_count) is int and 0 <= self.prior_rpc_count < c["maximumRpc"], "rpc_budget_exhausted")
        self.c = Client(r.mcp_executable(), r.output / "client", maximum=c["maximumRpc"] - self.prior_rpc_count,
                        seconds=c["maximumWallSeconds"], total_stdout_limit=c.get("maximumStdoutBytes", 64 * 1024 * 1024),
                        total_stderr_limit=c.get("maximumStderrBytes", 1024 * 1024))
        _, tools, _, _ = self.c.initialize()
        self.schemas = {t["name"]: t["inputSchema"] for t in tools}
        validate_steps(c["initialSteps"])
        validate_native_calls(c["initialSteps"], self.schemas)
        now = dt.datetime.now(dt.timezone.utc)
        schema_context = dict(sessionId="synthetic-session", planetId=c["planetId"])
        shape = [
            dict(kind="prepare-only", prepareTool="spherewright_prepare_resume_owned_game", arguments=dict(
                resumeToken="synthetic-token", recoveryMode="open_saved_last_exit",
                minimumRecoveryGameTick=c["sourceTick"], expectedRecoveryGameTick=c["sourceTick"])),
            dict(kind="prepare-only", prepareTool="spherewright_prepare_return_to_main_menu", arguments=dict(
                **schema_context, expectedRevision=1, preserveQuarantinedProgress=True)),
            dict(kind="prepare-only", prepareTool="spherewright_prepare_resume_owned_game", arguments=dict(
                resumeToken="synthetic-token", recoveryMode="authorize_remote_primary_recovery",
                minimumRecoveryGameTick=c["sourceTick"], expectedRecoveryGameTick=c["sourceTick"],
                recoveryDeadlineUtc=(now + dt.timedelta(seconds=c["recoveryWindowSeconds"])).isoformat(),
                recoveryScope="continue_original_finite_task", maximumChargeGameTicks=18000,
                maximumChargeWallSeconds=300, additionalVoyagerGameTicks=c["additionalVoyagerGameTicks"])),
            dict(kind="prepare-only", prepareTool="spherewright_prepare_select_research", arguments=dict(
                **schema_context, techId=1523, expectedSelectionStateHash="synthetic-hash")),
            dict(kind="read", tool="spherewright_get_player_state", arguments=schema_context),
            dict(kind="read", tool="spherewright_list_factory_entities", arguments=dict(
                **schema_context, objectKind="entity", componentKind="storage", limit=100, cursor="")),
            dict(kind="read", tool="spherewright_inspect_factory_entity", arguments=dict(**schema_context, objectId=1)),
            dict(kind="prepare-only", prepareTool="spherewright_prepare_transfer", arguments=dict(
                **schema_context, direction="player-to-storage", storageEntityId=1, itemId=6001, count=1,
                expectedPlayerStateHash="synthetic-hash", expectedStorageStateHash="synthetic-hash")),
            dict(kind="prepare-only", prepareTool="spherewright_commit_transfer", arguments=dict(
                **schema_context, planToken="synthetic-plan", idempotencyKey="00000000-0000-4000-8000-000000000005")),
            dict(kind="prepare-only", prepareTool="spherewright_commit_resume_owned_game", arguments=dict(
                planToken="synthetic-plan", idempotencyKey="00000000-0000-4000-8000-000000000001",
                userConfirmedInConversation=True, confirmationDigest="synthetic-digest")),
            dict(kind="prepare-only", prepareTool="spherewright_commit_return_to_main_menu", arguments=dict(
                **schema_context, planToken="synthetic-plan", idempotencyKey="00000000-0000-4000-8000-000000000002")),
            dict(kind="prepare-only", prepareTool="spherewright_commit_select_research", arguments=dict(
                **schema_context, planToken="synthetic-plan", idempotencyKey="00000000-0000-4000-8000-000000000003")),
            dict(kind="read", tool="spherewright_get_action_result", arguments=dict(actionId="00000000-0000-4000-8000-000000000004")),
        ]
        validate_native_calls(shape, self.schemas)
        self.steam = subprocess.check_output(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
            "(Get-ItemProperty -LiteralPath 'HKCU:/Software/Valve/Steam' -Name SteamExe).SteamExe"], text=True, timeout=10).strip()
        need(Path(self.steam).is_file(), "steam_missing")
        limit = gate.startup_limit(c.get("startupLimitSeconds"))
        need(limit == 1200 and limit <= c["maximumWallSeconds"], "startup_budget_not_predeclared")
        proof = {key: True for key in gate.READINESS_FLAGS if key != "original_actions_reconciled"}
        proof.update(original_actions_reconciled=False, original_unknowns_isolated=True,
                     sourceSha=c["sourceSha"], completeBackupFiles=len(current["rows"]),
                     knownFloor=c["sourceTick"], startup_limit_seconds=limit)
        r.put("offline-ready.private.json", proof)
        return proof

    def prepare_resume(self, ready, deadline):
        c = self.runtime.config
        token = saved_identity_token(c, ready["session"])
        need(bool(token), "saved_identity_token_unavailable")
        args = dict(resumeToken=token, recoveryMode="open_saved_last_exit",
                    minimumRecoveryGameTick=c["sourceTick"], expectedRecoveryGameTick=c["sourceTick"])
        plan = gate.retry_read_only(lambda: self.call("spherewright_prepare_resume_owned_game", args), deadline,
            lambda e: any(k in str(e) for k in ("BRIDGE_NOT_READY", "BRIDGE_UNAVAILABLE", "REQUEST_TIMEOUT")))
        need(exact_last_exit_echo(c, plan), "exact_last_exit_disclosure_changed")
        self.runtime.put("fresh-resume-plan.private.json", plan)
        return plan

    def verify_loaded(self, result, deadline):
        c = self.runtime.config
        opened = self.call("spherewright_get_session_state", {})
        need(opened_latest(result, opened, c["sourceTick"]), "exact_paused_last_exit_open_unproved")
        need(opened.get("restartResumeAvailable") is True and bool(opened.get("restartResumeToken")),
             "opened_saved_data_credential_unavailable")
        self.loaded = True
        self.ctx = dict(sessionId=opened["sessionId"], planetId=opened["localPlanetId"])
        self.runtime.put("opened-latest-session.private.json", opened)
        self.runtime.put("opened-latest-player.private.json", self.player())
        identity = Path(c["savePaths"]["primary"]).stem
        prior = read(c["backupManifest"])
        primary = native_file_proof(c["savePaths"]["primary"], identity, include_world_identity=True)
        last_exit = native_file_proof(c["savePaths"]["lastExit"], identity, include_world_identity=True)
        need(latest_source_matches(primary, last_exit, read(c["previousCompleteBackupPath"]), prior, c["sourceTick"]),
             "save_files_changed_after_open")
        # A stable paused-save guard may require subsequent render frames. Retry
        # only its explicit unaccepted tail-not-observed refusal, never a commit.
        save_plan = None
        while time.monotonic() < deadline:
            session = self.call("spherewright_get_session_state", {})
            need(opened_latest(result, session, c["sourceTick"]), "opened_source_changed_before_save")
            try:
                save_plan = self.call("spherewright_prepare_return_to_main_menu", dict(
                    self.ctx, expectedRevision=session["revision"], preserveQuarantinedProgress=True))
                break
            except ToolRefused as error:
                transient = {"paused_save_tail_not_observed", "paused_save_load_or_journal_pending",
                             "The loaded game, menu interface or loader is not ready for a normal return."}
                if error.error.get("code") != "STALE_STATE" or error.error.get("message") not in transient:
                    raise
                time.sleep(.25)
        need(save_plan is not None and save_plan.get("prepared") is True and save_plan.get("commitAllowedNow") is True
             and not save_plan.get("commitBlockers") and save_plan.get("preservesQuarantine") is True
             and save_plan.get("preservationGameTick") == c["sourceTick"], "paused_preservation_plan_unproved")
        self.runtime.put("latest-preservation-plan.private.json", save_plan)
        if time.monotonic() >= deadline:
            raise gate.DeadlineExceeded("Original startup window ended before preservation commit.")
        import uuid
        handle = self.commit("latest-preservation", "spherewright_commit_return_to_main_menu", dict(
            self.ctx, planToken=save_plan["planToken"], idempotencyKey=str(uuid.uuid4())))
        saved = self.successful_original(handle)
        self.loaded = False
        def idle_menu():
            session = self.call("spherewright_get_session_state", {})
            process = self.process()
            return session.get("gameLoaded") is False and process is not None and process.get("Id") == self.pid
        from evidence import put
        menu_backup = create_menu_backup(self.runtime, prior, saved, idle_menu,
            self.runtime.output / "menu-pre-recovery-backup", sha, put, need)
        primary = native_file_proof(c["savePaths"]["primary"], identity, include_world_identity=True)
        last_exit = native_file_proof(c["savePaths"]["lastExit"], identity, include_world_identity=True)
        need(primary["gameTick"] == last_exit["gameTick"] == c["sourceTick"]
             and primary["nativeWorldIdentitySha256"] == last_exit["nativeWorldIdentitySha256"],
             "menu_preservation_world_or_progress_changed")
        self.runtime.put("menu-backup-summary.private.json", dict(passed=True, files=len(menu_backup["rows"]),
            savedTick=c["sourceTick"], originalOpenAction=result["actionId"], originalSaveAction=saved["actionId"]))
        menu = self.call("spherewright_get_session_state", {})
        if time.monotonic() >= deadline:
            raise gate.DeadlineExceeded("Original startup window ended before fresh remote admission.")
        token = saved_identity_token(c, menu)
        need(menu.get("gameLoaded") is False and bool(token), "menu_saved_identity_unavailable")
        fresh = dict(c)
        fresh.update(recoveryProfile="ordinary-owned-remote", recoveryMode="authorize_remote_primary_recovery", sourceRole="primary")
        args = ordinary_remote_prepare_arguments(fresh, token, dt.datetime.now(dt.timezone.utc))
        plan = self.call("spherewright_prepare_resume_owned_game", args)
        need(plan.get("prepared") is True and plan.get("userConfirmationRequired") is True
             and plan.get("commitAllowedNow") is False and bool(plan.get("planToken")) and bool(plan.get("confirmationDigest"))
             and [b.get("code") for b in plan.get("commitBlockers", [])] == ["USER_CONFIRMATION_REQUIRED"]
             and resume_admission_echo(fresh, plan)
             and plan.get("candidateGameTick") == plan.get("minimumGameTick") == c["sourceTick"]
             and plan.get("additionalVoyagerGameTicks") == c["additionalVoyagerGameTicks"]
             and plan.get("originalJourneyMaximumGameTicks") == c["originalJourneyMaximumGameTicks"]
             and plan.get("effectiveJourneyMaximumGameTicks") == c["originalJourneyMaximumGameTicks"] + c["additionalVoyagerGameTicks"],
             "fresh_remote_admission_or_reserve_echo_changed")
        self.runtime.put("latest-remote-plan.private.json", plan)
        if time.monotonic() >= deadline:
            raise gate.DeadlineExceeded("Original startup window ended before fresh remote commit.")
        handle = self.commit("latest-remote", "spherewright_commit_resume_owned_game", dict(
            planToken=plan["planToken"], idempotencyKey=str(uuid.uuid4()),
            userConfirmedInConversation=True, confirmationDigest=plan["confirmationDigest"]))
        resumed = self.successful_original(handle)
        session = self.call("spherewright_get_session_state", {})
        need(resumed.get("succeeded") is True and session.get("gameLoaded") is True
             and session.get("ownedBySpherewright") is True and session.get("writesAllowed") is True
             and session.get("localPlanetId") == plan.get("expectedPlanetId") == c["planetId"]
             and session.get("gameTick", -1) >= c["sourceTick"], "fresh_remote_healthy_takeover_unproved")
        self.loaded = True
        self.ctx = dict(sessionId=session["sessionId"], planetId=session["localPlanetId"])
        self.runtime.put("loaded-session.private.json", session)
        return session

    def prepare_first_work(self, loaded, deadline):
        if time.monotonic() >= deadline:
            raise gate.DeadlineExceeded("Original startup window ended before research preparation.")
        progression = self.call("spherewright_get_progression_state", self.ctx)
        need(progression.get("techQueue") == [] and progression.get("currentTechId") == 0,
             "first_research_requires_empty_queue")
        candidate = research_candidate(progression, self.runtime.config["firstOperation"]["maximumPerMatrix"])
        need(candidate is not None, "no_predeclared_eligible_research_first_work")
        tech_id, budgets = candidate
        player = self.player()
        inventory, buffer = player.get("inventory"), player.get("mechaResearchItemBuffer")
        need(isinstance(inventory, list) and isinstance(buffer, list)
             and all(isinstance(row, dict) and type(row.get("itemId")) is int and row["itemId"] > 0
                     and type(row.get("count")) is int and row["count"] > 0 for row in inventory)
             and all(isinstance(row, dict) and type(row.get("pointCount")) is int and row["pointCount"] == 0
                     for row in buffer), "first_research_player_stock_or_buffer_unproved")
        held = [(item, sum(row["count"] for row in inventory if row["itemId"] == item)) for item in sorted(budgets)]
        held = [(item, count) for item, count in held if count > 0]
        if held:
            item, count = held[0]
            need(count <= self.runtime.config["firstOperation"]["maximumTransfer"], "first_matrix_transfer_exceeds_bound")
            cursor, seen = "", set()
            for _ in range(self.runtime.config["firstOperation"]["maximumStoragePages"]):
                need(time.monotonic() < deadline, "first_storage_search_deadline_exhausted")
                page = self.call("spherewright_list_factory_entities", dict(
                    self.ctx, objectKind="entity", componentKind="storage", limit=100, cursor=cursor))
                need(page.get("sessionId") == self.ctx["sessionId"] and page.get("planetId") == self.ctx["planetId"]
                     and isinstance(page.get("entities"), list), "first_storage_page_identity_unproved")
                for row in page["entities"]:
                    need(time.monotonic() < deadline, "first_storage_search_deadline_exhausted")
                    if not isinstance(row, dict) or type(row.get("objectId")) is not int or row["objectId"] <= 0:
                        continue
                    current_player = self.player()
                    fresh = self.entity(row["objectId"])
                    if (current_player.get("sessionId") != self.ctx["sessionId"]
                            or current_player.get("planetId") != self.ctx["planetId"]
                            or not current_player.get("stateHash")
                            or not isolated_research_storage(fresh, current_player, item)):
                        continue
                    current_count = sum(x.get("count", 0) for x in current_player.get("inventory", []) if x.get("itemId") == item)
                    if current_count != count:
                        raise RuntimeError("first_matrix_inventory_changed_before_prepare")
                    try:
                        plan = self.call("spherewright_prepare_transfer", dict(
                            self.ctx, direction="player-to-storage", storageEntityId=row["objectId"], itemId=item, count=count,
                            expectedPlayerStateHash=current_player["stateHash"], expectedStorageStateHash=fresh["stateHash"]))
                    except ToolRefused as error:
                        if error.error.get("code") not in ("STALE_STATE", "TARGET_OUT_OF_RANGE", "INVENTORY_FULL"):
                            raise
                        continue
                    budget = [x for x in plan.get("itemBudget", []) if x.get("direction") == "player-to-storage"]
                    need(plan.get("prepared") is True and plan.get("commitAllowedNow") is True
                         and bool(plan.get("planToken")) and not plan.get("commitBlockers")
                         and plan.get("destinationObjectId") == row["objectId"]
                         and len(budget) == 1 and budget[0].get("itemId") == item and budget[0].get("count") == count,
                         "first_matrix_transfer_native_plan_unproved")
                    self.first_before = dict(player=current_player, storage=fresh)
                    self.first_transfer = dict(itemId=item, count=count, storageEntityId=row["objectId"], targetTechId=tech_id)
                    self.runtime.put("first-matrix-transfer-plan.private.json", dict(selection=self.first_transfer, plan=plan))
                    return dict(action_kind="transfer", tool="spherewright_commit_transfer", prepared=plan, actualCount=count)
                cursor = page.get("nextCursor") or ""
                if not cursor:
                    break
                need(cursor not in seen, "first_storage_cursor_repeated")
                seen.add(cursor)
            raise RuntimeError("no_isolated_research_storage_observed_within_bound")
        self.first_before = progression
        self.first_research_id = tech_id
        plan = self.call("spherewright_prepare_select_research", dict(
            self.ctx, techId=tech_id, expectedSelectionStateHash=progression["selectionStateHash"]))
        reported = {row.get("itemId"): row.get("count") for row in plan.get("itemBudget", [])
                    if row.get("direction") == "research-consumption"}
        need(plan.get("prepared") is True and plan.get("commitAllowedNow") is True
             and not plan.get("commitBlockers") and plan.get("researchQueueReadbackVersion") == 1
             and reported == budgets, "research_budget_or_native_plan_changed")
        self.runtime.put("first-research-budget.private.json", dict(techId=tech_id, nativeRequirements=budgets,
            maximumPerMatrix=self.runtime.config["firstOperation"]["maximumPerMatrix"], sourceTick=progression["capturedAtGameTick"]))
        return dict(action_kind="select-research", tool="spherewright_commit_select_research", prepared=plan)

    def verify_progress(self, work, result):
        if work.get("action_kind") == "transfer":
            transfer = self.first_transfer
            before, after = result.get("beforeTargetAmount"), result.get("afterTargetAmount")
            ok = (result.get("terminal") is True and result.get("succeeded") is True
                  and result.get("actionKind") == "transfer" and type(before) is int and before >= 0
                  and type(after) is int and after - before == transfer["count"]
                  and sum(d.get("delta", 0) for d in result.get("itemDeltas", [])
                          if d.get("itemId") == transfer["itemId"]) == -transfer["count"])
            self.runtime.put("actual-progress.private.json", dict(verified=ok, actionId=result.get("actionId"),
                workKind="isolated-matrix-transfer", transfer=transfer, originalSameTickReceipt=result, noReplay=True))
            return ok
        native = result.get("researchQueueReadback") or {}
        before = self.first_before.get("techQueue") or []
        after = native.get("afterQueue")
        ok = (result.get("terminal") is True and result.get("succeeded") is True
              and result.get("actionKind") == "select-research" and native.get("beforeQueue") == before
              and after == before + [self.first_research_id]
              and native.get("researchProgressPreserved") is True and native.get("inventoryPreserved") is True
              and native.get("capturedAtGameTick") == result.get("completedAtGameTick"))
        self.runtime.put("actual-progress.private.json", dict(verified=ok, actionId=result.get("actionId"),
            workKind="select-research", techId=self.first_research_id, originalSameTickReceipt=result, noReplay=True))
        return ok

    def retain_healthy_world_after_startup_failure(self, report):
        # A known unaccepted first-work refusal is not a reason to reload or
        # silently reset the startup clock. Keep this same writer available
        # for a separately prepared plan only if the current world is healthy.
        if report.unresolved_commit or self.active is not None or not self.loaded or self.c is None:
            return
        session = self.call("spherewright_get_session_state", {})
        if (session.get("gameLoaded") is True and session.get("ownedBySpherewright") is True
                and session.get("writesAllowed") is True and session.get("sessionId") == self.ctx.get("sessionId")
                and session.get("localPlanetId") == self.ctx.get("planetId")):
            self.runtime.put("startup-failure-healthy-hold.private.json", dict(
                retainedOriginalFailure=True, noReload=True, sameWriter=True, session=session))
            self.await_next_plan()
