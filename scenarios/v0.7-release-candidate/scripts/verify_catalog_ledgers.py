"""Check seeded IDs and report recorded scope progress."""
import argparse
import json
import re
from pathlib import Path


PENDING_ITEM_USE_PREFIXES = ("未证", "实际使用未证")
SHA256_PATTERN = re.compile(r"[0-9A-Fa-f]{64}")
SOURCE_SHA_PATTERN = re.compile(r"[0-9a-fA-F]{40}")
STRICT_ITEM_USE_CAPTURE_ROLES = {
    "factory_work_samples",
    "paired_factory_sorter_and_production_window",
    "normal_save_terminal",
    "healthy_same_world_save_readback",
}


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
        support_hashes = []
        for capture in supporting:
            if (not isinstance(capture, dict)
                    or not isinstance(capture.get("role"), str) or not capture["role"]
                    or not isinstance(capture.get("sha256"), str)
                    or SHA256_PATTERN.fullmatch(capture["sha256"]) is None):
                raise ValueError("item_use_supporting_capture_invalid")
            support_hashes.append(capture["sha256"].lower())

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

            row = ledger[item_id]
            if (row[2] != "纳入" or row[3].startswith(PENDING_ITEM_USE_PREFIXES)
                    or path.name not in links_by_item[item_id]):
                raise ValueError("item_use_evidence_not_linked_to_accepted_row")
            terminal_tick = observation.get("terminalGameTick")
            latest_usage_tick = observation.get("latestUsageGameTick", terminal_tick)
            saved_tick = observation.get("coveredByVerifiedNormalSaveGameTick")
            readback_tick = observation.get("healthySameWorldReadbackGameTick")
            strict_2317 = item_id == 2317
            readback_valid = (readback_tick is None and not strict_2317) or (
                type(saved_tick) is int and type(readback_tick) is int
                and readback_tick >= saved_tick
                and observation.get("readbackLastOwnedSaveGameTick") == saved_tick
                and observation.get("readbackWriteHealth") == "healthy")
            if strict_2317:
                roles = [capture["role"] for capture in supporting]
                work = observation.get("factoryWorkSamples")
                paired = observation.get("pairedProductionSamples")
                production = observation.get("nativePlanetProductionWindow")
                work_valid = (isinstance(work, dict)
                              and type(work.get("sampleCount")) is int and work["sampleCount"] > 0
                              and type(work.get("workingSampleCount")) is int
                              and 0 < work["workingSampleCount"] <= work["sampleCount"]
                              and type(work.get("nonworkingSampleCount")) is int
                              and work["workingSampleCount"] + work["nonworkingSampleCount"] == work["sampleCount"]
                              and type(work.get("observedProgressWraps")) is int
                              and work["observedProgressWraps"] >= 0
                              and type(work.get("lastSampleGameTick")) is int)
                entity_id = observation.get("entityId")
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
                                and type(paired.get("heldOutputCount")) is int
                                and paired["heldOutputCount"] > 0
                                and type(paired.get("heldOutputObservationCount")) is int
                                and paired["heldOutputObservationCount"] > 0
                                and type(paired.get("lastSampleGameTick")) is int
                                and type(latest_usage_tick) is int
                                and paired["lastSampleGameTick"] <= latest_usage_tick)
                production_valid = (isinstance(production, dict)
                                    and type(production.get("itemId")) is int
                                    and production["itemId"] == 1117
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
                if (evidence.get("sourceSha") != "7e6b399f57b04d86df4bbfcc373917b1fea08886"
                        or evidence.get("nativeVersion") != "0.10.35.29659"
                        or evidence.get("qualification") != "isolated trial observation only"
                        or observation.get("actionKind") != "native_upgrade_and_factory_operation"
                        or observation.get("sourceItemId") != 2309
                        or observation.get("resultItemId") != 2317
                        or observation.get("recipeId") != 25
                        or observation.get("verifiedConnectionCount") != 3
                        or observation.get("filterItemId") != 0
                        or observation.get("bufferStatePreserved") is not True
                        or set(roles) != STRICT_ITEM_USE_CAPTURE_ROLES
                        or len(roles) != len(STRICT_ITEM_USE_CAPTURE_ROLES)
                        or len(set(support_hashes)) != len(STRICT_ITEM_USE_CAPTURE_ROLES)
                        or not work_valid or not paired_valid or not production_valid):
                    raise ValueError("item_2317_operation_evidence_incomplete")
            if (observation.get("terminalState") != "completed"
                    or observation.get("succeeded") is not True
                    or observation.get("originalTaskBound") is not True
                    or type(terminal_tick) is not int or terminal_tick <= 0
                    or type(latest_usage_tick) is not int or latest_usage_tick < terminal_tick
                    or type(saved_tick) is not int or saved_tick < latest_usage_tick
                    or not readback_valid):
                raise ValueError("item_use_save_coverage_invalid")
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
