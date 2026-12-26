"""Check seeded IDs and report recorded scope progress."""
import argparse
import json
import math
import re
from pathlib import Path


PENDING_ITEM_USE_PREFIXES = ("未证", "实际使用未证")
SHA256_PATTERN = re.compile(r"[0-9A-Fa-f]{64}")
SOURCE_SHA_PATTERN = re.compile(r"[0-9a-fA-F]{40}")
STRICT_UPGRADE_USE_CAPTURE_ROLES = {
    "factory_work_samples",
    "paired_factory_sorter_and_production_window",
    "normal_save_terminal",
    "healthy_same_world_save_readback",
}
STRICT_UPGRADE_USE_OPTIONAL_CAPTURE_ROLES = {"post_save_factory_readback"}
STRICT_UPGRADE_USE_SHARED_CAPTURE_ROLE_PAIRS = {
    frozenset(("factory_work_samples", "paired_factory_sorter_and_production_window")),
    frozenset(("normal_save_terminal", "healthy_same_world_save_readback")),
}
STRICT_UPGRADE_USE_CONTRACTS = {
    2305: {"sourceItemId": 2304, "resultItemId": 2305, "recipeId": 36,
           "verifiedConnectionCount": 4, "filterItemId": 0, "outputItemId": 1402},
    2317: {"sourceItemId": 2309, "resultItemId": 2317, "recipeId": 25,
           "verifiedConnectionCount": 3, "filterItemId": 0, "outputItemId": 1117},
}


def _strict_upgrade_capture_roles_valid(supporting):
    roles = [capture["role"] for capture in supporting]
    role_set = set(roles)
    allowed = STRICT_UPGRADE_USE_CAPTURE_ROLES | STRICT_UPGRADE_USE_OPTIONAL_CAPTURE_ROLES
    if (len(roles) != len(role_set)
            or not STRICT_UPGRADE_USE_CAPTURE_ROLES.issubset(role_set)
            or not role_set.issubset(allowed)):
        return False
    role_groups_by_hash = {}
    for capture in supporting:
        role_groups_by_hash.setdefault(capture["sha256"].lower(), set()).add(capture["role"])
    return all(len(group) == 1 or frozenset(group) in STRICT_UPGRADE_USE_SHARED_CAPTURE_ROLE_PAIRS
               for group in role_groups_by_hash.values())


def _strict_upgrade_use_valid(evidence, observation, supporting, latest_usage_tick, saved_tick):
    item_id = observation.get("itemId")
    contract = STRICT_UPGRADE_USE_CONTRACTS.get(item_id)
    if contract is None or observation.get("actionKind") != "native_upgrade_and_factory_operation":
        return False
    if (type(observation.get("terminalGameTick")) is not int
            or type(latest_usage_tick) is not int or type(saved_tick) is not int):
        return False

    work = observation.get("factoryWorkSamples")
    paired = observation.get("pairedProductionSamples")
    production = observation.get("nativePlanetProductionWindow")
    entity_id = observation.get("entityId")
    terminal_tick = observation.get("terminalGameTick")
    work_valid = (isinstance(work, dict)
                  and type(work.get("sampleCount")) is int and work["sampleCount"] > 0
                  and type(work.get("workingSampleCount")) is int
                  and 0 < work["workingSampleCount"] <= work["sampleCount"]
                  and type(work.get("nonworkingSampleCount")) is int
                  and work["workingSampleCount"] + work["nonworkingSampleCount"] == work["sampleCount"]
                  and type(work.get("observedProgressWraps")) is int
                  and work["observedProgressWraps"] >= 0
                  and type(work.get("lastSampleGameTick")) is int
                  and type(terminal_tick) is int
                  and terminal_tick <= work["lastSampleGameTick"] <= latest_usage_tick)
    held_observation_ticks = paired.get("heldOutputObservationGameTicks") if isinstance(paired, dict) else None
    held_observation_ticks_valid = (held_observation_ticks is None or (
        isinstance(held_observation_ticks, list)
        and len(held_observation_ticks) > 0
        and type(paired.get("heldOutputObservationCount")) is int
        and len(held_observation_ticks) == paired["heldOutputObservationCount"]
        and all(type(tick) is int and tick > 0 for tick in held_observation_ticks)
        and held_observation_ticks == sorted(held_observation_ticks)
        and type(paired.get("lastSampleGameTick")) is int
        and held_observation_ticks[-1] <= paired["lastSampleGameTick"]))
    paired_valid = (isinstance(paired, dict)
                    and type(entity_id) is int and entity_id > 0
                    and paired.get("producerEntityId") == entity_id
                    and paired.get("pickTargetObjectId") == entity_id
                    and type(paired.get("downstreamSorterEntityId")) is int
                    and paired["downstreamSorterEntityId"] > 0
                    and type(paired.get("insertTargetObjectId")) is int
                    and paired["insertTargetObjectId"] > 0
                    and type(paired.get("pairedSampleCount")) is int
                    and paired["pairedSampleCount"] > 0
                    and type(paired.get("producerWorkingSampleCount")) is int
                    and 0 < paired["producerWorkingSampleCount"] <= paired["pairedSampleCount"]
                    and type(paired.get("heldOutputItemId")) is int
                    and paired["heldOutputItemId"] == contract["outputItemId"]
                    and type(paired.get("heldOutputCount")) is int
                    and paired["heldOutputCount"] > 0
                    and type(paired.get("heldOutputObservationCount")) is int
                    and paired["heldOutputObservationCount"] > 0
                    and type(paired.get("lastSampleGameTick")) is int
                    and type(terminal_tick) is int
                    and terminal_tick <= paired["lastSampleGameTick"] <= latest_usage_tick
                    and held_observation_ticks_valid)
    production_valid = (isinstance(production, dict)
                        and type(production.get("itemId")) is int
                        and production["itemId"] == contract["outputItemId"]
                        and type(production.get("windowMinutes")) is int
                        and production["windowMinutes"] == 1
                        and type(production.get("producedCount")) is int
                        and production["producedCount"] > 0
                        and type(production.get("consumedCount")) is int
                        and production["consumedCount"] >= 0
                        and type(production.get("capturedAtGameTick")) is int
                        and production["capturedAtGameTick"] == latest_usage_tick
                        and production.get("entityAttribution") ==
                        "planet_level_window_correlated_with_paired_entity_reads")
    window_end_tick = production.get("windowEndGameTick") if isinstance(production, dict) else None
    window_end_valid = (window_end_tick is None or (
        type(window_end_tick) is int and type(latest_usage_tick) is int
        and 0 < window_end_tick <= latest_usage_tick))
    post_save = observation.get("postSaveFactoryReadback")
    has_post_save_role = "post_save_factory_readback" in {capture["role"] for capture in supporting}
    post_save_valid = ((post_save is None and not has_post_save_role)
                       or (isinstance(post_save, dict) and has_post_save_role
                           and post_save.get("entityId") == entity_id
                           and post_save.get("itemId") == contract["resultItemId"]
                           and post_save.get("recipeId") == contract["recipeId"]
                           and post_save.get("isWorking") is True
                           and type(post_save.get("progress")) is int
                           and post_save["progress"] >= 0
                           and type(post_save.get("progressRequired")) is int
                           and post_save["progressRequired"] > post_save["progress"]
                           and type(post_save.get("capturedAtGameTick")) is int
                           and type(saved_tick) is int
                           and post_save["capturedAtGameTick"] >= saved_tick
                           and post_save.get("readbackLastOwnedSaveGameTick") == saved_tick
                           and post_save.get("readbackWriteHealth") == "healthy"))
    upgrade_readback = observation.get("upgradeReadback")
    upgrade_readback_valid = (upgrade_readback is None or (
        isinstance(upgrade_readback, dict)
        and upgrade_readback.get("sourceEntityId") == entity_id
        and upgrade_readback.get("resultEntityId") == entity_id
        and upgrade_readback.get("sourceItemId") == contract["sourceItemId"]
        and upgrade_readback.get("targetItemId") == contract["resultItemId"]
        and upgrade_readback.get("recipeId") == contract["recipeId"]
        and upgrade_readback.get("filterItemId") == contract["filterItemId"]
        and upgrade_readback.get("verifiedConnectionCount") == contract["verifiedConnectionCount"]
        and type(upgrade_readback.get("progressBefore")) is int
        and upgrade_readback["progressBefore"] > 0
        and type(upgrade_readback.get("progressAfter")) is int
        and upgrade_readback["progressAfter"] == 0
        and type(upgrade_readback.get("progressRequiredBefore")) is int
        and upgrade_readback["progressRequiredBefore"] > upgrade_readback["progressBefore"]
        and upgrade_readback.get("progressRequiredAfter") == upgrade_readback["progressRequiredBefore"]
        and isinstance(upgrade_readback.get("buffersBefore"), list)
        and all(isinstance(buffer, dict)
                and type(buffer.get("itemId")) is int
                and type(buffer.get("count")) is int and buffer["count"] >= 0
                for buffer in upgrade_readback["buffersBefore"])
        and upgrade_readback.get("buffersAfter") == upgrade_readback.get("buffersBefore")))
    return (evidence.get("sourceSha") == "7e6b399f57b04d86df4bbfcc373917b1fea08886"
            and evidence.get("nativeVersion") == "0.10.35.29659"
            and evidence.get("qualification") == "isolated trial observation only"
            and all(type(observation.get(key)) is int and observation.get(key) == value
                    for key, value in contract.items() if key != "outputItemId")
            and observation.get("bufferStatePreserved") is True
            and _strict_upgrade_capture_roles_valid(supporting)
            and work_valid and paired_valid and production_valid and window_end_valid and post_save_valid
            and upgrade_readback_valid)


def rows(path):
    found = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\| [0-9]+ \|", line):
            continue
        parts = [p.strip() for p in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(parts) not in (4, 5, 6):
            raise ValueError("ledger_row_shape_invalid")
        item_id = int(parts[0])
        if item_id in found:
            raise ValueError("ledger_duplicate_id")
        found[item_id] = parts
    return found


def verify(root):
    manifest = json.loads((root / "catalog-identities.json").read_text(encoding="utf-8"))
    results = {}
    for key, filename in (("items", "item-ledger.md"), ("technologies", "technology-ledger.md")):
        ids = manifest[key]["ids"]
        if not isinstance(ids, list) or any(type(i) is not int or i <= 0 for i in ids) or ids != sorted(set(ids)):
            raise ValueError("manifest_ids_invalid")
        actual = rows(root / filename)
        if set(actual) != set(ids):
            raise ValueError("ledger_id_coverage_changed")
        if key == "items":
            for row in actual.values():
                scope, evidence = row[2], row[3]
                pending = evidence.startswith(PENDING_ITEM_USE_PREFIXES)
                if scope not in ("待判定", "纳入", "排除") or not evidence:
                    raise ValueError("item_scope_or_evidence_invalid")
                if scope == "排除" and (pending or len(evidence) < 6):
                    raise ValueError("exclusion_reason_missing")
                if scope == "纳入" and not pending and not re.search(r"\]\([^)]+\)", evidence):
                    raise ValueError("item_use_evidence_link_missing")
        results[key] = len(actual)
    return results


def recorded_catalog_attestation(root, coverage):
    """Validate a committed summary, without pretending to re-read private Native captures."""
    path = root / "catalog-coverage-2026-12-01.json"
    if not path.exists():
        return {"status": "not_yet_recorded"}
    proof = json.loads(path.read_text(encoding="utf-8"))
    manifest = json.loads((root / "catalog-identities.json").read_text(encoding="utf-8"))
    if (proof.get("items") != coverage["items"] or proof.get("technologies") != coverage["technologies"]
            or type(proof.get("recipes")) is not int or proof["recipes"] <= 0
            or proof.get("nativeVersion") != manifest.get("nativeVersion")
            or proof.get("matchesSeededIds") is not True or proof.get("allTechnologySaveStatesPresent") is not True
            or not re.fullmatch(r"[0-9a-f]{40}", proof.get("sourceSha", ""))
            or any(not re.fullmatch(r"[0-9A-F]{64}", proof.get(k, ""))
                   for k in ("itemCaptureSha256", "technologyCaptureSha256"))
            or any(type(proof.get(k)) is not int or proof[k] < 0 for k in ("itemTick", "technologyTick"))):
        raise ValueError("recorded_catalog_attestation_invalid")
    return {"status": "recorded_snapshot_not_live_rechecked", "sourceSha": proof["sourceSha"],
            "items": proof["items"], "recipes": proof["recipes"], "technologies": proof["technologies"]}


def recorded_item_use(root):
    ledger = rows(root / "item-ledger.md")
    included = [row for row in ledger.values() if row[2] == "纳入"]
    pending = sorted(int(row[0]) for row in included if row[3].startswith(PENDING_ITEM_USE_PREFIXES))
    unclassified = sorted(item_id for item_id, row in ledger.items() if row[2] == "待判定")
    return {"inScope": len(included), "withRecordedUse": len(included) - len(pending),
            "pendingItemIds": pending, "unclassifiedItemIds": unclassified}


def _native_passive_observation_valid(evidence, observation, item_id):
    """Validate a passive Native readback without action-terminal fields."""
    if (item_id != 1143
            or evidence.get("evidenceType") != "native_passive_observation"
            or evidence.get("sameOwnedSessionVerified") is not True
            or evidence.get("sourceSha") != "7e6b399f57b04d86df4bbfcc373917b1fea08886"
            or evidence.get("nativeVersion") != "0.10.35.29659"
            or observation.get("observationType") != "native_mecha_reactor_fuel_passive"
            or observation.get("sameOwnedSessionVerified") is not True):
        return False
    action_only_fields = {"terminalState", "succeeded", "originalTaskBound", "actionId",
                          "planToken", "idempotencyKey", "actionKind"}
    if action_only_fields.intersection(evidence) or action_only_fields.intersection(observation):
        return False
    reads = observation.get("nativeReadbacks")
    if not isinstance(reads, list) or len(reads) not in (2, 4):
        return False
    ticks = []
    energies = []
    for read in reads:
        if not isinstance(read, dict):
            return False
        if action_only_fields.intersection(read):
            return False
        tick = read.get("capturedAtGameTick")
        fuel_id = read.get("activeReactorFuelItemId")
        energy = read.get("reactorEnergyJoules")
        capture_hash = read.get("captureSha256")
        if (type(tick) is not int or tick <= 0 or fuel_id not in (item_id, 1802)
                or not isinstance(energy, (int, float)) or not math.isfinite(float(energy)) or energy < 0
                or not isinstance(capture_hash, str) or SHA256_PATTERN.fullmatch(capture_hash) is None):
            return False
        ticks.append(tick)
        energies.append(float(energy))
    if ticks != sorted(set(ticks)):
        return False
    source_digests = {evidence.get("nativeRpcCaptureSha256")}
    supporting = evidence.get("supportingNativeRpcCaptures")
    if not isinstance(supporting, list):
        return False
    source_digests.update(capture.get("sha256") for capture in supporting if isinstance(capture, dict))
    if any(read.get("captureSha256") not in source_digests for read in reads):
        return False
    active_runs = []
    current_run = []
    for tick, energy, read in zip(ticks, energies, reads):
        if read.get("activeReactorFuelItemId") == item_id:
            current_run.append((tick, energy))
        elif current_run:
            active_runs.append(current_run)
            current_run = []
    if current_run:
        active_runs.append(current_run)
    valid_runs = [run for run in active_runs if len(run) >= 2]
    if not valid_runs:
        return False
    observed_drawdown = max((run[i][1] - run[j][1] for run in valid_runs
                             for i in range(len(run)) for j in range(i + 1, len(run))), default=0.0)
    if observed_drawdown <= 0:
        return False

    latest_usage_tick = observation.get("latestUsageGameTick")
    save = evidence.get("saveCoverage")
    if not isinstance(save, dict):
        return False
    saved_tick = save.get("completedAtGameTick")
    readback_tick = save.get("readbackGameTick")
    positive_consumption = observation.get("positiveEnergyConsumptionJoules")
    if (not isinstance(positive_consumption, (int, float))
            or not math.isfinite(float(positive_consumption)) or positive_consumption <= 0
            or not math.isclose(float(positive_consumption), observed_drawdown,
                                rel_tol=1e-9, abs_tol=1e-6)
            or type(latest_usage_tick) is not int or latest_usage_tick != active_runs[-1][-1][0]
            or save.get("actionKind") != "save" or save.get("completed") is not True
            or save.get("idempotentReplay") is not False
            or save.get("sameOwnedSessionVerified") is not True
            or any(key in save for key in action_only_fields if key != "actionKind")
            or type(saved_tick) is not int or saved_tick < ticks[-1]
            or type(readback_tick) is not int or readback_tick < saved_tick
            or save.get("readbackLastOwnedSaveGameTick") != saved_tick
            or save.get("readbackOwnedSaveState") != "saved"
            or save.get("readbackWriteHealth") != "healthy"
            or not isinstance(save.get("captureSha256"), str)
            or SHA256_PATTERN.fullmatch(save["captureSha256"]) is None
            or save.get("captureSha256") not in source_digests
            or observation.get("normalSaveCompletedAtGameTick") != saved_tick
            or observation.get("normalSaveHealthyReadbackGameTick") != readback_tick):
        return False
    return True


def verify_item_use_observations(root):
    """Check linked, saved item-use evidence without reading protected RPC captures."""
    root = Path(root)
    ledger = rows(root / "item-ledger.md")
    links_by_item = {}
    for item_id, row in ledger.items():
        links_by_item[item_id] = {
            Path(target).name for target in re.findall(r"\]\(([^)]+)\)", row[3])
            if Path(target).name.startswith("item-use-observation-")
            and Path(target).name.endswith(".json")
        }

    proven_item_ids = set()
    checked_files = 0
    for path in sorted(root.glob("item-use-observation-*.json")):
        try:
            evidence = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("item_use_observation_json_invalid") from exc
        if (not isinstance(evidence, dict)
                or not isinstance(evidence.get("sourceSha"), str)
                or SOURCE_SHA_PATTERN.fullmatch(evidence["sourceSha"]) is None
                or not isinstance(evidence.get("nativeVersion"), str)
                or not evidence["nativeVersion"]
                or not isinstance(evidence.get("qualification"), str)
                or not isinstance(evidence.get("nativeRpcCaptureSha256"), str)
                or SHA256_PATTERN.fullmatch(evidence["nativeRpcCaptureSha256"]) is None):
            raise ValueError("item_use_observation_header_invalid")

        supporting = evidence.get("supportingNativeRpcCaptures", [])
        if not isinstance(supporting, list):
            raise ValueError("item_use_supporting_capture_list_invalid")
        for capture in supporting:
            if (not isinstance(capture, dict)
                    or not isinstance(capture.get("role"), str) or not capture["role"]
                    or not isinstance(capture.get("sha256"), str)
                    or SHA256_PATTERN.fullmatch(capture["sha256"]) is None):
                raise ValueError("item_use_supporting_capture_invalid")

        observations = evidence.get("observations")
        if not isinstance(observations, list) or not observations:
            raise ValueError("item_use_observations_missing")
        checked_files += 1
        for observation in observations:
            if not isinstance(observation, dict):
                raise ValueError("item_use_observation_invalid")
            item_id = observation.get("itemId")
            if type(item_id) is not int or item_id <= 0 or item_id not in ledger:
                raise ValueError("item_use_observation_item_untracked")
            classification = observation.get("usageClassification")
            if not isinstance(classification, str):
                raise ValueError("item_use_classification_missing")
            if re.search(rf"(?<![A-Za-z0-9_])item_{item_id}_use_proven(?![A-Za-z0-9_])", classification) is None:
                continue

            if evidence.get("evidenceType") == "native_passive_observation":
                row = ledger[item_id]
                if (row[2] != "纳入" or row[3].startswith(PENDING_ITEM_USE_PREFIXES)
                        or path.name not in links_by_item[item_id]):
                    raise ValueError("item_use_evidence_not_linked_to_accepted_row")
                if not _native_passive_observation_valid(evidence, observation, item_id):
                    raise ValueError("native_passive_observation_invalid")
                proven_item_ids.add(item_id)
                continue

            row = ledger[item_id]
            if (row[2] != "纳入" or row[3].startswith(PENDING_ITEM_USE_PREFIXES)
                    or path.name not in links_by_item[item_id]):
                raise ValueError("item_use_evidence_not_linked_to_accepted_row")
            terminal_tick = observation.get("terminalGameTick")
            latest_usage_tick = observation.get("latestUsageGameTick", terminal_tick)
            saved_tick = observation.get("coveredByVerifiedNormalSaveGameTick")
            readback_tick = observation.get("healthySameWorldReadbackGameTick")
            strict_upgrade_use = (item_id in STRICT_UPGRADE_USE_CONTRACTS
                                  or observation.get("actionKind") == "native_upgrade_and_factory_operation")
            readback_valid = (readback_tick is None and not strict_upgrade_use) or (
                type(saved_tick) is int and type(readback_tick) is int
                and readback_tick >= saved_tick
                and observation.get("readbackLastOwnedSaveGameTick") == saved_tick
                and observation.get("readbackWriteHealth") == "healthy")
            if (observation.get("terminalState") != "completed"
                    or observation.get("succeeded") is not True
                    or observation.get("originalTaskBound") is not True
                    or type(terminal_tick) is not int or terminal_tick <= 0
                    or type(latest_usage_tick) is not int or latest_usage_tick < terminal_tick
                    or type(saved_tick) is not int or saved_tick < latest_usage_tick
                    or not readback_valid):
                raise ValueError("item_use_save_coverage_invalid")
            if strict_upgrade_use and not _strict_upgrade_use_valid(
                    evidence, observation, supporting, latest_usage_tick, saved_tick):
                raise ValueError("item_upgrade_operation_evidence_incomplete")
            proven_item_ids.add(item_id)

    for item_id, row in ledger.items():
        if row[2] == "纳入" and not row[3].startswith(PENDING_ITEM_USE_PREFIXES):
            item_use_links = links_by_item[item_id]
            if item_use_links and item_id not in proven_item_ids:
                raise ValueError("item_use_json_proof_missing")

    return {"checkedFiles": checked_files, "provenItemIds": sorted(proven_item_ids)}


if __name__ == "__main__":
    from verify_technology_observation import verify as verify_technology_observation

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true",
                        help="Require recorded use for all in-scope items and completed in-scope technology levels.")
    args = parser.parse_args()
    base = Path(__file__).resolve().parent.parent
    coverage = verify(base)
    item_use = recorded_item_use(base)
    item_use_evidence = verify_item_use_observations(base)
    technology = verify_technology_observation(base)
    level_keys = ("finiteAndOneShotInScope", "finiteAndOneShotInScopeCompleted",
                  "repeatingInScopeStates", "repeatStatesInScopeWithOneLevelCompleted")
    levels = {key: technology["nativeLevelProgress"][key] for key in level_keys}
    complete = (not item_use["pendingItemIds"] and not item_use["unclassifiedItemIds"]
                and levels["finiteAndOneShotInScopeCompleted"] == levels["finiteAndOneShotInScope"]
                and levels["repeatStatesInScopeWithOneLevelCompleted"] == levels["repeatingInScopeStates"])
    passed = complete or not args.require_complete
    print(json.dumps({"passed": passed, "recordedScopeComplete": complete, "seededIdCoverage": coverage,
                      "nativeCatalogAttestation": recorded_catalog_attestation(base, coverage),
                      "recordedItemUse": item_use,
                      "itemUseEvidence": item_use_evidence,
                      "recordedMatureTechnologyCut": technology["latestObservation"],
                      "nativeLevelProgress": levels}, ensure_ascii=False))
    if not passed:
        raise SystemExit(1)
