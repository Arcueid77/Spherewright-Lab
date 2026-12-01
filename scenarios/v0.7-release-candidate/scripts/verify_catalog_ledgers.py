"""Check seeded ID coverage without access to protected raw captures."""
import json
import re
from pathlib import Path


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
                if scope not in ("待判定", "纳入", "排除") or not evidence:
                    raise ValueError("item_scope_or_evidence_invalid")
                if scope == "排除" and (evidence == "未证" or len(evidence) < 6):
                    raise ValueError("exclusion_reason_missing")
                if scope == "纳入" and evidence != "未证" and not re.search(r"\]\([^)]+\)", evidence):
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


if __name__ == "__main__":
    from verify_technology_observation import verify as verify_technology_observation

    base = Path(__file__).resolve().parent.parent
    coverage = verify(base)
    print(json.dumps({"passed": True, "seededIdCoverage": coverage,
                      "nativeCatalogAttestation": recorded_catalog_attestation(base, coverage),
                      "recordedMatureTechnologyCut": verify_technology_observation(base)["latestObservation"]}, ensure_ascii=False))
