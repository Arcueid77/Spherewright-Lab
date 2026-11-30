"""Seed review ledgers from explicitly selected, protected public-MCP captures.

This never discovers files or marks catalog membership as completed evidence.
Existing ledgers are not overwritten; later reviews edit their own entries.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


def capture(path: Path, collection: str, id_field: str) -> tuple[dict, list[dict], str]:
    raw = path.read_bytes()
    envelope = json.loads(raw.decode("utf-8-sig"))
    response = envelope.get("response") or {}
    result = response.get("result") or {}
    entries = result.get(collection)
    if envelope.get("toolError") is not False or response.get("success") is not True:
        raise ValueError("capture_not_successful")
    if type(result.get("capturedAtGameTick")) is not int or result["capturedAtGameTick"] < 0:
        raise ValueError("capture_tick_missing")
    if not isinstance(entries, list) or not entries:
        raise ValueError("capture_entries_missing")
    if any(not isinstance(e, dict) or type(e.get(id_field)) is not int or e[id_field] <= 0
           or not isinstance(e.get("name"), str) or not e["name"].strip() for e in entries):
        raise ValueError("capture_entry_invalid")
    if len({e[id_field] for e in entries}) != len(entries):
        raise ValueError("capture_duplicate_id")
    return result, sorted(entries, key=lambda e: e[id_field]), hashlib.sha256(raw).hexdigest()


def cell(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def build(item_path: Path, tech_path: Path, item_source: str, tech_source: str,
          native_version: str) -> tuple[str, str]:
    if not all(re.fullmatch(r"[0-9a-f]{40}", s) for s in (item_source, tech_source)):
        raise ValueError("exact_source_sha_required")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", native_version):
        raise ValueError("native_version_invalid")
    items, item_rows, item_hash = capture(item_path, "items", "itemId")
    techs, tech_rows, tech_hash = capture(tech_path, "technologies", "techId")
    for row in tech_rows:
        if (type(row.get("unlocked")) is not bool or type(row.get("currentLevel")) is not int
                or type(row.get("maximumLevel")) is not int):
            raise ValueError("technology_level_unavailable")

    item_lines = [
        "# 0.7 物品使用台账 / Item-use ledger", "",
        f"历史原生物品读取：DSP `{native_version}`，产品 `{item_source}`，tick **{items['capturedAtGameTick']}**，"
        f"共 **{len(item_rows)}** 个 ID；受保护原始回执 SHA-256 `{item_hash}`。",
        "同一受管存档身份已在受保护输入中核对；这是历史目录，不是最新存档状态或完整验收。"
        "候选版本须重新核对原生目录覆盖。", "",
        "默认均待判断范围与实际用途；只有写明同档证据的项目才可计入。黑雾排除项必须逐项写理由；"
        "有普通来源和和平用途的通用物品保留。", "",
        "| 物品 ID | 原生名称 | 范围 | 实际用途及证据 |", "| ---: | --- | --- | --- |",
    ]
    for row in item_rows:
        item_lines.append(f"| {row['itemId']} | {cell(row['name'])} | 待判定 | 未证 |")
    item_lines.append("")

    tech_lines = [
        "# 0.7 科技与升级台账 / Technology and upgrade ledger", "",
        f"历史科技状态读取：DSP `{native_version}`，产品 `{tech_source}`，tick **{techs['capturedAtGameTick']}**，"
        f"共 **{len(tech_rows)}** 个状态 ID；受保护原始回执 SHA-256 `{tech_hash}`。",
        "同一受管存档身份已在受保护输入中核对。该读取只包含当时原生状态表中可见的条目；"
        "它不是完整原生科技目录或当前保存后等级的证明。候选版本须核对遗漏、有限满级和无限档实际完成级数。", "",
        "每条先保留历史读取值，范围、最终等级及证据均待复核；黑雾排除项必须逐项说明理由。", "",
        "| 科技 ID | 原生名称 | 历史已解锁 | 历史当前／最大级 | 范围及最终证据 |",
        "| ---: | --- | --- | --- | --- |",
    ]
    for row in tech_rows:
        unlocked = "是" if row["unlocked"] else "否"
        tech_lines.append(f"| {row['techId']} | {cell(row['name'])} | {unlocked} | "
                          f"{row['currentLevel']} / {row['maximumLevel']} | 待核实 |")
    tech_lines.append("")
    return "\n".join(item_lines), "\n".join(tech_lines)


def identities(item_path: Path, tech_path: Path, item_source: str, tech_source: str,
               native_version: str) -> dict:
    items, item_rows, item_hash = capture(item_path, "items", "itemId")
    techs, tech_rows, tech_hash = capture(tech_path, "technologies", "techId")
    return {"nativeVersion": native_version,
            "items": {"sourceSha": item_source, "captureSha256": item_hash,
                      "capturedAtGameTick": items["capturedAtGameTick"], "ids": [e["itemId"] for e in item_rows]},
            "technologies": {"sourceSha": tech_source, "captureSha256": tech_hash,
                             "capturedAtGameTick": techs["capturedAtGameTick"], "ids": [e["techId"] for e in tech_rows]}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--items", required=True, type=Path)
    parser.add_argument("--technologies", required=True, type=Path)
    parser.add_argument("--item-source", required=True)
    parser.add_argument("--tech-source", required=True)
    parser.add_argument("--native-version", required=True)
    parser.add_argument("--output-directory", required=True, type=Path)
    args = parser.parse_args()
    item_text, tech_text = build(args.items, args.technologies, args.item_source, args.tech_source, args.native_version)
    manifest = identities(args.items, args.technologies, args.item_source, args.tech_source, args.native_version)
    args.output_directory.mkdir(parents=True, exist_ok=True)
    item_file = args.output_directory / "item-ledger.md"
    tech_file = args.output_directory / "technology-ledger.md"
    manifest_file = args.output_directory / "catalog-identities.json"
    if item_file.exists() or tech_file.exists() or manifest_file.exists():
        raise FileExistsError("ledger_already_exists")
    with item_file.open("x", encoding="utf-8", newline="\n") as output:
        output.write(item_text)
    with tech_file.open("x", encoding="utf-8", newline="\n") as output:
        output.write(tech_text)
    with manifest_file.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(manifest, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print("Seeded both ledgers; scope and acceptance remain open.")


if __name__ == "__main__":
    main()
