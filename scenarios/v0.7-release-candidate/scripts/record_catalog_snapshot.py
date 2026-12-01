"""Bind an explicit live Native catalog cut to its loaded source and retain raw levels.

Inputs are explicit protected captures. This records catalogue coverage and
observed values only; neither an unlock nor a catalogue entry proves use or
release acceptance. Existing ledgers and proofs are never overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


def identities(entries, key):
    if not isinstance(entries, list) or not entries:
        raise ValueError("native_entries_missing")
    ids = [entry.get(key) for entry in entries if isinstance(entry, dict)]
    if (len(ids) != len(entries) or any(type(i) is not int or i <= 0 for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("native_entry_id_invalid")
    return sorted(ids)


def snapshot(item_capture, progression, loaded, modules, process, manifest, source_sha):
    if (not re.fullmatch(r"[0-9a-f]{40}", source_sha or "")
            or modules.get("passed") is not True or modules.get("sourceSha") != source_sha
            or type(modules.get("processId")) is not int or modules["processId"] <= 0
            or modules["processId"] != process.get("Id")):
        raise ValueError("loaded_source_unproved")
    if loaded.get("gameVersion") != manifest.get("nativeVersion"):
        raise ValueError("native_version_mismatch")
    session = loaded.get("sessionId")
    if (not isinstance(session, str) or not session or loaded.get("gameLoaded") is not True
            or loaded.get("ownedBySpherewright") is not True
            or any(value.get("sessionId") != session for value in (item_capture, progression))):
        raise ValueError("owned_capture_session_mismatch")
    for value in (item_capture, progression):
        if type(value.get("capturedAtGameTick")) is not int or value["capturedAtGameTick"] < loaded.get("gameTick", 0):
            raise ValueError("capture_tick_invalid")
    items = identities(item_capture.get("items"), "itemId")
    recipes = identities(item_capture.get("recipes"), "recipeId")
    catalog = progression.get("nativeTechnologyCatalog") or {}
    prototypes = identities(catalog.get("entries"), "techId")
    states = progression.get("technologies")
    state_ids = identities(states, "techId")
    for key, actual in (("nativeItemCoverage", items), ("nativeRecipeCoverage", recipes)):
        coverage = item_capture.get(key) or {}
        if (coverage.get("coverageComplete") is not True or coverage.get("coverageIssues") != []
                or coverage.get("declaredPrototypeCount") != len(actual)
                or coverage.get("capturedEntryCount") != len(actual)):
            raise ValueError("native_item_or_recipe_coverage_unproved")
    if (catalog.get("coverageComplete") is not True or catalog.get("coverageIssues") != []
            or catalog.get("declaredPrototypeCount") != len(prototypes)
            or any(entry.get("hasSaveState") is not True for entry in catalog["entries"])
            or prototypes != state_ids):
        raise ValueError("native_technology_coverage_unproved")
    if items != manifest["items"]["ids"] or prototypes != manifest["technologies"]["ids"]:
        raise ValueError("native_identities_differ_from_ledger")
    for row in states:
        if (not isinstance(row.get("name"), str) or type(row.get("unlocked")) is not bool
                or any(type(row.get(k)) is not int or row[k] < 0 for k in
                       ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired"))):
            raise ValueError("native_technology_state_incomplete")
    return {row["techId"]: row for row in states}, {
        "sourceSha": source_sha, "nativeVersion": manifest["nativeVersion"],
        "itemTick": item_capture["capturedAtGameTick"], "technologyTick": progression["capturedAtGameTick"],
        "items": len(items), "recipes": len(recipes), "technologies": len(prototypes),
        "allTechnologySaveStatesPresent": True, "matchesSeededIds": True,
        "scope": "Native catalogue coverage and captured raw state only; not item use, completion or release acceptance",
    }


def add_current_column(text, states, tick):
    old = "| 科技 ID | 原生名称 | 历史已解锁 | 历史当前／最大级 | 范围及最终证据 |"
    new = "| 科技 ID | 原生名称 | 历史已解锁 | 历史当前／最大级 | 冷读原生状态 | 范围及最终证据 |"
    if text.count(old) != 1:
        raise ValueError("historical_ledger_header_changed")
    lines = text.replace(old, new).replace("| ---: | --- | --- | --- | --- |",
        "| ---: | --- | --- | --- | --- | --- |", 1).splitlines()
    seen = set()
    for i, line in enumerate(lines):
        if not re.match(r"^\| [0-9]+ \|", line):
            continue
        fields = [p.strip() for p in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(fields) != 5:
            raise ValueError("historical_ledger_row_invalid")
        item_id = int(fields[0])
        if item_id in seen or item_id not in states or fields[1] != states[item_id]["name"]:
            raise ValueError("historical_ledger_identity_changed")
        seen.add(item_id)
        row = states[item_id]
        raw = (f"{'是' if row['unlocked'] else '否'}；{row['currentLevel']} / {row['maximumLevel']}；"
               f"{row['hashUploaded']} / {row['hashRequired']} hash")
        lines[i] = "| " + " | ".join(fields[:4] + [raw, fields[4]]) + " |"
    if seen != set(states):
        raise ValueError("historical_ledger_coverage_changed")
    note = (f"\n冷启动后的 Native 全原型与存档状态读取：tick **{tick}**；"
            "本列为当时原始解锁、等级和 hash 数值，最终范围、有限满级和无限档完成仍待逐项核实。\n")
    lines.insert(2, note.strip("\n"))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("items", "progression", "loaded", "modules", "process", "manifest", "ledger", "output-ledger", "output-proof"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--source-sha", required=True)
    args = parser.parse_args()
    def read(path): return json.loads(path.read_text(encoding="utf-8-sig"))
    states, proof = snapshot(read(args.items), read(args.progression), read(args.loaded), read(args.modules), read(args.process),
                             read(args.manifest), args.source_sha)
    updated = add_current_column(args.ledger.read_text(encoding="utf-8-sig"), states, proof["technologyTick"])
    proof["itemCaptureSha256"] = hashlib.sha256(args.items.read_bytes()).hexdigest().upper()
    proof["technologyCaptureSha256"] = hashlib.sha256(args.progression.read_bytes()).hexdigest().upper()
    if args.output_ledger.exists() or args.output_proof.exists():
        raise FileExistsError("snapshot_output_already_exists")
    with args.output_ledger.open("x", encoding="utf-8", newline="\n") as output: output.write(updated)
    with args.output_proof.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(proof, output, ensure_ascii=False, indent=2); output.write("\n")
    print(json.dumps(proof, ensure_ascii=False))


if __name__ == "__main__":
    main()
