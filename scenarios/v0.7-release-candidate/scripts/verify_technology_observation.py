"""Verify the preserved Native technology cuts and the ledger’s current source."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from verify_catalog_ledgers import rows


FIELDS = ("techId", "name", "unlocked", "currentLevel", "maximumLevel", "hashUploaded",
          "hashRequired", "unlockTick", "isLabTech", "prerequisiteTechIds", "unlockRecipeIds",
          "matrixRequirements", "itemRequirements", "completionItemRewards")


REPEATING_NATIVE_MAXIMUM = 10000
SUPPORTED_TRIAL_VERSION_PAIRS = frozenset({
    ("0.10.35.29151", "0.10.35.29659", "960c69fb3795722a74a426a354d5d28165db78a4"),
    ("0.10.35.29151", "0.10.35.29659", "7e6b399f57b04d86df4bbfcc373917b1fea08886"),
    ("0.10.35.29151", "0.10.35.29659", "a03179584de47fae92b5a75e04bc20bf60319485"),
    ("0.10.35.29151", "0.10.35.29659", "10e688f1612abd6e914ec2ee5dc8b0973aedd5c4"),
})


def latest_observation_name(root):
    """Select the highest-tick full Native cut without per-cut code edits."""
    candidates = []
    for path in Path(root).glob("technology-native-observation-*.json"):
        try:
            observation = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("technology_observation_file_invalid") from exc
        tick = observation.get("capturedAtGameTick") if isinstance(observation, dict) else None
        if type(tick) is not int or tick <= 0:
            raise ValueError("technology_observation_tick_invalid")
        candidates.append((tick, path.name))
    if not candidates:
        raise ValueError("technology_observation_missing")
    latest_tick = max(tick for tick, _ in candidates)
    latest_names = [name for tick, name in candidates if tick == latest_tick]
    if len(latest_names) != 1:
        raise ValueError("technology_observation_latest_ambiguous")
    return latest_names[0]


LATEST_OBSERVATION = latest_observation_name(Path(__file__).resolve().parent.parent)


def is_supported_trial_version_pair(observed_native_version, latest_native_version, source_sha):
    """Allow only the two explicitly observed product sources for this native pair."""
    return (observed_native_version, latest_native_version, source_sha) in SUPPORTED_TRIAL_VERSION_PAIRS


def load_latest_capture(raw, expected_tick=None):
    """Read the exact captured tick from normalized evidence or public MCP JSONL."""
    try:
        value = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        value = None
    if isinstance(value, dict) and "technologies" in value:
        if expected_tick is not None and value.get("capturedAtGameTick") != expected_tick:
            raise ValueError("latest_technology_original_capture_invalid")
        return value

    records = []
    for line in raw.decode("utf-8-sig").splitlines():
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError("latest_technology_original_capture_invalid") from exc
    matching = []
    for record in records:
        if (record.get("request", {}).get("method") != "tools/call"
                or record.get("request", {}).get("params", {}).get("name") != "spherewright_get_progression_state"):
            continue
        structured = record.get("response", {}).get("result", {}).get("structuredContent", {})
        capture = structured.get("result")
        if (structured.get("success") is True and isinstance(capture, dict)
                and type(capture.get("capturedAtGameTick")) is int):
            matching.append(capture)
    if expected_tick is None:
        if not matching:
            raise ValueError("latest_technology_original_capture_invalid")
        latest_tick = max(capture["capturedAtGameTick"] for capture in matching)
        matching = [capture for capture in matching if capture["capturedAtGameTick"] == latest_tick]
    else:
        matching = [capture for capture in matching if capture["capturedAtGameTick"] == expected_tick]
    if len(matching) != 1:
        raise ValueError("latest_technology_original_capture_invalid")
    return matching[0]


def summarize_level_progress(first_cut, current_cut, excluded_scope):
    """Interpret the supported Native save's current-level and completed flags."""
    start = {row["techId"]: row for row in first_cut}
    bounded = [row for row in current_cut if row["maximumLevel"] != REPEATING_NATIVE_MAXIMUM]
    completed = [row["techId"] for row in bounded
                 if row["unlocked"] and row["currentLevel"] == row["maximumLevel"]
                 and row["hashUploaded"] >= row["hashRequired"]]
    repeating = []
    for row in current_cut:
        if row["maximumLevel"] != REPEATING_NATIVE_MAXIMUM:
            continue
        baseline = start[row["techId"]]
        if (baseline["maximumLevel"] != REPEATING_NATIVE_MAXIMUM or baseline["unlocked"]
                or baseline["hashUploaded"] != 0 or row["currentLevel"] < baseline["currentLevel"]):
            raise ValueError("native_repeat_stage_baseline_invalid")
        repeating.append({
            "techId": row["techId"], "firstRecordedRepeatLevel": baseline["currentLevel"],
            "currentNativeLevel": row["currentLevel"],
            "oneRepeatCompleted": row["currentLevel"] > baseline["currentLevel"],
        })
    excluded = set(excluded_scope)
    if not excluded <= set(start) or len(excluded) != len(excluded_scope):
        raise ValueError("excluded_technology_scope_ids_invalid")
    bounded_in_scope = [row for row in bounded if row["techId"] not in excluded]
    repeating_in_scope = [row for row in repeating if row["techId"] not in excluded]
    return {"finiteAndOneShotNativeStates": len(bounded), "finiteAndOneShotCompleted": len(completed),
            "finiteAndOneShotInScope": len(bounded_in_scope),
            "finiteAndOneShotInScopeCompleted": len(set(completed) - excluded),
            "repeatingNativeStates": len(repeating),
            "repeatStatesWithOneLevelCompleted": sum(row["oneRepeatCompleted"] for row in repeating),
            "repeatingInScopeStates": len(repeating_in_scope),
            "repeatStatesInScopeWithOneLevelCompleted": sum(row["oneRepeatCompleted"] for row in repeating_in_scope),
            "repeatLevels": repeating, "excludedFogTechIds": sorted(excluded)}


def ids_with_recorded_reasons(groups):
    ids = set()
    for group in groups:
        members, reason = group.get("ids"), group.get("reason")
        if (not isinstance(members, list) or not members or any(type(i) is not int or i <= 0 for i in members)
                or len(set(members)) != len(members) or ids.intersection(members)
                or not isinstance(reason, str) or not reason.strip()):
            raise ValueError("scope_combat_reason_invalid")
        ids.update(members)
    return ids


def verify_fog_scope(root, proof, items, recipes, technologies, technology_ledger):
    materials = proof.get("metadataExchangeItemIds")
    if (materials != list(range(5201, 5207))
            or not re.fullmatch(r"[0-9A-F]{64}", proof.get("nativeAssemblySha256", ""))):
        raise ValueError("scope_fog_provenance_invalid")
    material_ids = set(materials)
    native_items = {row["itemId"]: row for row in items}
    if any(item_id not in native_items or native_items[item_id]["nativeRecipeIdsProducingItem"]
           for item_id in material_ids):
        raise ValueError("scope_fog_material_recipe_mismatch")

    fog_recipes = {recipe["recipeId"] for recipe in recipes
                   if any(row["itemId"] in material_ids for row in recipe["inputs"])}
    excluded_items = sorted(material_ids | {row["itemId"] for row in items
                           if row["nativeRecipeIdsProducingItem"]
                           and set(row["nativeRecipeIdsProducingItem"]) <= fog_recipes})
    excluded_technologies = sorted(row["techId"] for row in technologies
                                   if any(item["itemId"] in material_ids
                                          for item in row["itemRequirements"] + row["matrixRequirements"]))
    if proof.get("excludedItemIds") != excluded_items or proof.get("excludedTechIds") != excluded_technologies:
        raise ValueError("scope_fog_dependencies_mismatch")

    combat = proof["combatExclusive"]
    combat_item_ids = ids_with_recorded_reasons(combat["itemUseGroups"])
    combat_tech_ids = ids_with_recorded_reasons(combat["technologyEffectGroups"])
    all_excluded_items = set(excluded_items) | combat_item_ids
    all_excluded_technologies = set(excluded_technologies) | combat_tech_ids
    if (all_excluded_items.intersection(combat["retainedSharedItems"])
            or all_excluded_technologies.intersection(combat["retainedSharedTechIds"])
            or any(set(tech["prerequisiteTechIds"]).intersection(all_excluded_technologies)
                   for tech in technologies if tech["techId"] not in all_excluded_technologies)):
        raise ValueError("scope_combat_exclusion_breaks_ordinary_dependencies")
    item_ledger = rows(root / "item-ledger.md")
    if ({item_id for item_id, row in item_ledger.items() if row[2] == "排除"} != all_excluded_items
            or {tech_id for tech_id, row in technology_ledger.items()
                if row[5].startswith("排除")} != all_excluded_technologies):
        raise ValueError("scope_fog_ledger_mismatch")
    return sorted(all_excluded_technologies), combat_item_ids


def validate_entries(entries, identities, current=False):
    fields = set(FIELDS) | ({"isQueued"} if current else set())
    if not isinstance(entries, list) or [row.get("techId") for row in entries] != identities:
        raise ValueError("technology_observation_identity_invalid")
    for entry in entries:
        if (set(entry) != fields or not isinstance(entry["name"], str)
                or type(entry["unlocked"]) is not bool or type(entry["isLabTech"]) is not bool
                or current and type(entry["isQueued"]) is not bool
                or any(type(entry[k]) is not int or entry[k] < 0 for k in
                       ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired", "unlockTick"))
                or any(not isinstance(entry[k], list) for k in
                       ("prerequisiteTechIds", "unlockRecipeIds", "matrixRequirements", "itemRequirements",
                        "completionItemRewards"))):
            raise ValueError("technology_observation_shape_invalid")


def verify(root, raw_path=None, catalog_raw_path=None, latest_raw_path=None):
    root = Path(root)
    observed = json.loads((root / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))
    attestation = json.loads((root / "catalog-coverage-2026-12-01.json").read_text(encoding="utf-8"))
    identities = json.loads((root / "catalog-identities.json").read_text(encoding="utf-8"))
    ledger = rows(root / "technology-ledger.md")
    entries = observed.get("technologies")
    if (observed.get("sourceSha") != attestation.get("sourceSha")
            or observed.get("nativeVersion") != attestation.get("nativeVersion")
            or observed.get("capturedAtGameTick") != attestation.get("technologyTick")
            or observed.get("originalCaptureSha256") != attestation.get("technologyCaptureSha256")
            or not isinstance(entries, list) or len(entries) != attestation.get("technologies")
            or [r.get("techId") for r in entries] != identities["technologies"]["ids"]):
        raise ValueError("technology_observation_identity_invalid")
    tech_ids = identities["technologies"]["ids"]
    validate_entries(entries, tech_ids)
    latest_path = root / latest_observation_name(root)
    latest = None
    ledger_entries = entries
    if latest_path.exists():
        latest = json.loads(latest_path.read_text(encoding="utf-8"))
        same_version = latest.get("nativeVersion") == observed["nativeVersion"]
        exact_trial_pair = is_supported_trial_version_pair(
            observed["nativeVersion"], latest.get("nativeVersion"), latest.get("sourceSha"))
        if (not (same_version or exact_trial_pair)
                or latest.get("completeNativeTechnologyCount") != len(tech_ids)
                or not re.fullmatch(r"[0-9a-f]{40}", latest.get("sourceSha", ""))
                or not re.fullmatch(r"[0-9A-F]{64}", latest.get("originalCaptureSha256", ""))
                or type(latest.get("capturedAtGameTick")) is not int
                or latest["capturedAtGameTick"] <= observed["capturedAtGameTick"]):
            raise ValueError("technology_observation_identity_invalid")
        save_coverage = latest.get("normalSaveCoverage")
        requires_explicit_save_coverage = (latest.get("sourceSha") in {
                                               "7e6b399f57b04d86df4bbfcc373917b1fea08886",
                                               "a03179584de47fae92b5a75e04bc20bf60319485",
                                               "10e688f1612abd6e914ec2ee5dc8b0973aedd5c4",
                                           }
                                           and latest.get("nativeVersion") == "0.10.35.29659"
                                           and latest.get("capturedAtGameTick", 0) >= 150221506)
        if not isinstance(save_coverage, dict):
            if requires_explicit_save_coverage:
                raise ValueError("technology_observation_save_coverage_missing")
        else:
            last_normal_save_tick = save_coverage.get("lastConfirmedNormalSaveGameTick")
            covered_tick = save_coverage.get("coveredByNormalSaveThroughGameTick")
            if (type(last_normal_save_tick) is not int or last_normal_save_tick <= 0
                    or not isinstance(save_coverage.get("note"), str) or not save_coverage["note"]):
                raise ValueError("technology_observation_save_coverage_invalid")
            if save_coverage.get("status") == "pending":
                later_autosave_tick = save_coverage.get("laterAutoSave0GameTick")
                if (covered_tick is not None or last_normal_save_tick >= latest["capturedAtGameTick"]
                        or (later_autosave_tick is not None
                            and (type(later_autosave_tick) is not int
                                 or later_autosave_tick < latest["capturedAtGameTick"]))):
                    raise ValueError("technology_observation_pending_save_coverage_invalid")
            elif save_coverage.get("status") == "verified":
                readback_tick = save_coverage.get("healthySameWorldReadbackGameTick")
                if (type(covered_tick) is not int or covered_tick != last_normal_save_tick
                        or covered_tick < latest["capturedAtGameTick"]
                        or type(readback_tick) is not int or readback_tick < covered_tick
                        or save_coverage.get("readbackWriteHealth") != "healthy"
                        or not re.fullmatch(r"[0-9A-F]{64}", save_coverage.get("normalSaveTerminalCaptureSha256", ""))
                        or not re.fullmatch(r"[0-9A-F]{64}", save_coverage.get("healthyReadbackCaptureSha256", ""))):
                    raise ValueError("technology_observation_verified_save_coverage_invalid")
            else:
                raise ValueError("technology_observation_save_coverage_status_invalid")
        ledger_entries = latest.get("technologies")
        validate_entries(ledger_entries, tech_ids, current=True)
    for entry in ledger_entries:
        state = (f"{'是' if entry['unlocked'] else '否'}；{entry['currentLevel']} / {entry['maximumLevel']}；"
                 f"{entry['hashUploaded']} / {entry['hashRequired']} hash")
        row = ledger.get(entry["techId"])
        if row is None or len(row) != 6 or row[1] != entry["name"] or row[4] != state:
            raise ValueError("technology_observation_ledger_mismatch")
    scope_path = root / "scope-native-evidence-2026-12-01.json"
    excluded_scope = []
    if scope_path.exists():
        scope = json.loads(scope_path.read_text(encoding="utf-8"))
        if (scope.get("sourceSha") != observed["sourceSha"] or scope.get("nativeVersion") != observed["nativeVersion"]
                or scope.get("technologyTick") != observed["capturedAtGameTick"]
                or scope.get("technologyCaptureSha256") != observed["originalCaptureSha256"]
                or scope.get("itemCatalogCaptureSha256") != attestation.get("itemCaptureSha256")
                or scope.get("itemCatalogTick") != attestation.get("itemTick")):
            raise ValueError("scope_native_identity_invalid")
        by_id = {e["techId"]: e for e in entries}
        scope_tech = scope.get("technologies")
        recipes = scope.get("recipes")
        items = scope.get("items")
        if (not isinstance(scope_tech, list) or not isinstance(recipes, list) or not isinstance(items, list)
                or len({t["techId"] for t in scope_tech}) != len(scope_tech)
                or len({r["recipeId"] for r in recipes}) != len(recipes)
                or len({i["itemId"] for i in items}) != len(items)):
            raise ValueError("scope_native_shape_invalid")
        for t in scope_tech:
            full = by_id.get(t["techId"])
            if (full is None or t["name"] != full["name"] or t["unlockRecipeIds"] != full["unlockRecipeIds"]
                    or t["itemRequirements"] != [{"itemId": x["itemId"], "requiredItemCount": x["requiredItemCount"]}
                                                 for x in full["itemRequirements"]]):
                raise ValueError("scope_native_technology_mismatch")
        excluded_scope, combat_item_ids = verify_fog_scope(root, scope.get("fogProvenance20261202", {}), items, recipes, entries, ledger)
        if catalog_raw_path is not None:
            raw = Path(catalog_raw_path).read_bytes()
            if hashlib.sha256(raw).hexdigest().upper() != scope["itemCatalogCaptureSha256"]:
                raise ValueError("scope_original_catalog_changed")
            original = json.loads(raw.decode("utf-8-sig"))
            originals = {r["recipeId"]: r for r in original["recipes"]}
            for recipe in recipes:
                full = originals[recipe["recipeId"]]
                expected = {k: full[k] for k in ("recipeId", "name", "prerequisiteTechId")}
                for key in ("inputs", "outputs"):
                    expected[key] = [{"itemId": x["itemId"], "count": x["count"]} for x in full[key]]
                if recipe != expected:
                    raise ValueError("scope_original_recipe_mismatch")
            originals = {i["itemId"]: i for i in original["items"]}
            if (any(originals[item_id]["acceptedAsMechaFuel"] for item_id in combat_item_ids)
                    or any(any(slot["itemId"] in combat_item_ids for slot in recipe["inputs"])
                           and any(slot["itemId"] not in combat_item_ids for slot in recipe["outputs"])
                           for recipe in original["recipes"])):
                raise ValueError("combat_item_has_ordinary_use_in_original_catalog")
            for item in items:
                expected = {"itemId": item["itemId"], "name": originals[item["itemId"]]["name"],
                            "nativeRecipeIdsProducingItem": [r["recipeId"] for r in original["recipes"]
                                if any(x["itemId"] == item["itemId"] for x in r["outputs"])]}
                if item != expected:
                    raise ValueError("scope_original_item_mismatch")
    elif catalog_raw_path is not None:
        raise ValueError("scope_native_evidence_missing")
    if raw_path is not None:
        raw = Path(raw_path).read_bytes()
        if hashlib.sha256(raw).hexdigest().upper() != observed["originalCaptureSha256"]:
            raise ValueError("technology_original_capture_changed")
        original = json.loads(raw.decode("utf-8-sig"))
        by_id = {row["techId"]: row for row in original["technologies"]}
        if any({k: by_id[e["techId"]][k] for k in FIELDS} != e for e in entries):
            raise ValueError("technology_original_fields_changed")
    if latest_raw_path is not None:
        raw = Path(latest_raw_path).read_bytes()
        if latest is None or hashlib.sha256(raw).hexdigest().upper() != latest["originalCaptureSha256"]:
            raise ValueError("latest_technology_original_capture_changed")
        original = load_latest_capture(raw, latest["capturedAtGameTick"])
        catalog = original["nativeTechnologyCatalog"]
        if (not catalog["coverageComplete"] or catalog["coverageIssues"]
                or catalog["declaredPrototypeCount"] != len(tech_ids)
                or [row["techId"] for row in catalog["entries"]] != tech_ids
                or not all(row["hasSaveState"] for row in catalog["entries"])
                or original["capturedAtGameTick"] != latest["capturedAtGameTick"]
                or sorted(original["technologies"], key=lambda row: row["techId"]) != ledger_entries):
            raise ValueError("latest_technology_original_fields_changed")
    latest_observation = None if latest is None else {
        "sourceSha": latest["sourceSha"], "capturedAtGameTick": latest["capturedAtGameTick"],
        "nativeVersion": latest["nativeVersion"],
        "unlockedStates": sum(row["unlocked"] for row in ledger_entries),
        "technologies": len(ledger_entries), "rawCaptureRechecked": latest_raw_path is not None,
        "normalSaveCoverageStatus": (latest.get("normalSaveCoverage", {}).get("status")
                                     if isinstance(latest.get("normalSaveCoverage"), dict)
                                     else "legacy_unspecified"),
        "lastConfirmedNormalSaveGameTick": (latest["normalSaveCoverage"].get("lastConfirmedNormalSaveGameTick")
                                             if isinstance(latest.get("normalSaveCoverage"), dict) else None),
    }
    return {"passed": True, "technologyIds": len(entries), "capturedAtGameTick": observed["capturedAtGameTick"],
            "rawCaptureRechecked": raw_path is not None, "rawCatalogRechecked": catalog_raw_path is not None,
            "latestObservation": latest_observation, "scope": "recorded technology observations",
            "nativeLevelProgress": summarize_level_progress(entries, ledger_entries, excluded_scope)}



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="Optional protected raw capture; never committed")
    parser.add_argument("--catalog-raw", type=Path, help="Optional protected raw item/recipe capture; never committed")
    parser.add_argument("--latest-raw", type=Path, help="Optional protected current capture")
    args = parser.parse_args()
    print(json.dumps(verify(Path(__file__).resolve().parent.parent, args.raw, args.catalog_raw, args.latest_raw), ensure_ascii=False))
