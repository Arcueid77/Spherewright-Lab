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
        if len(parts) != 4 and len(parts) != 5:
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


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    print(json.dumps({"passed": True, "seededIdCoverage": verify(base),
                      "nativeCatalogCompleteness": "not_yet_verified"}, ensure_ascii=False))
