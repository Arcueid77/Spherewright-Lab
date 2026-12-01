"""Verify the published historical per-ID cut; it is not a completion claim."""
import argparse
import hashlib
import json
from pathlib import Path

from verify_catalog_ledgers import rows


FIELDS = ("techId", "name", "unlocked", "currentLevel", "maximumLevel", "hashUploaded",
          "hashRequired", "unlockTick", "isLabTech", "prerequisiteTechIds", "unlockRecipeIds",
          "matrixRequirements", "itemRequirements", "completionItemRewards")


def verify(root, raw_path=None, catalog_raw_path=None):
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
    for entry in entries:
        if (set(entry) != set(FIELDS) or not isinstance(entry["name"], str)
                or type(entry["unlocked"]) is not bool or type(entry["isLabTech"]) is not bool
                or any(type(entry[k]) is not int or entry[k] < 0 for k in
                       ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired", "unlockTick"))
                or any(not isinstance(entry[k], list) for k in
                       ("prerequisiteTechIds", "unlockRecipeIds", "matrixRequirements", "itemRequirements"))):
            raise ValueError("technology_observation_shape_invalid")
        state = (f"{'是' if entry['unlocked'] else '否'}；{entry['currentLevel']} / {entry['maximumLevel']}；"
                 f"{entry['hashUploaded']} / {entry['hashRequired']} hash")
        row = ledger.get(entry["techId"])
        if row is None or len(row) != 6 or row[1] != entry["name"] or row[4] != state:
            raise ValueError("technology_observation_ledger_mismatch")
    scope_path = root / "scope-native-evidence-2026-12-01.json"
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
    return {"passed": True, "technologyIds": len(entries), "capturedAtGameTick": observed["capturedAtGameTick"],
            "rawCaptureRechecked": raw_path is not None, "rawCatalogRechecked": catalog_raw_path is not None,
            "scope": "historical observation, not final acceptance"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="Optional protected raw capture; never committed")
    parser.add_argument("--catalog-raw", type=Path, help="Optional protected raw item/recipe capture; never committed")
    args = parser.parse_args()
    print(json.dumps(verify(Path(__file__).resolve().parent.parent, args.raw, args.catalog_raw), ensure_ascii=False))
