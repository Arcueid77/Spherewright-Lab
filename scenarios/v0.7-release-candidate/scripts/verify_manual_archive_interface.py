"""Verify the 0.7-to-1.0 public MCP and Contracts surface from two exact archives."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


LAB = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(LAB / "scenarios/v0.5-voyager/scripts/live"))
from evidence import need, put, read, sha
from mcp_client import Client


def extract_manifest_mcp(archive, expected_hash, directory):
    need(re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash) and sha(archive) == expected_hash.upper(),
         "manual archive SHA-256 differs from the declared artifact")
    directory.mkdir()
    with ZipFile(archive) as package:
        files = [entry.filename for entry in package.infolist() if not entry.is_dir()]
        need(len(files) == len(set(files)), "manual archive contains repeated file names")
        manifests = [name for name in files if re.fullmatch(r"Spherewright-[^/]+/manifest.json", name)]
        need(len(manifests) == 1, "exactly one manual package manifest is required")
        manifest_name = manifests[0]
        base = manifest_name.removesuffix("manifest.json")
        manifest = json.loads(package.read(manifest_name).decode("utf-8-sig"))
        version = manifest["productVersion"]
        need(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version)
             and base == f"Spherewright-{version}/"
             and re.fullmatch(r"[0-9a-f]{40}", manifest["sourceCommit"])
             and type(manifest["sourceDirty"]) is bool,
             "manual archive does not bind its source and exact product version")
        rows = [row for row in manifest["files"] if row["path"].startswith("mcp/")]
        names = [row["path"] for row in rows]
        need(len(names) == len(set(names)) and {"mcp/Spherewright.Mcp.exe", "mcp/Spherewright.Contracts.dll"} <= set(names),
             "manual manifest lacks the distinct MCP and Contracts payload")
        actual = {name.removeprefix(base) for name in files if name.startswith(base + "mcp/")}
        need(set(names) == actual, "MCP archive and manifest file sets differ")
        for row in rows:
            name = row["path"]
            relative = PurePosixPath(name)
            need(not relative.is_absolute() and relative.as_posix() == name and "\\" not in name and ":" not in name
                 and all(part != ".." and not part.endswith((".", " ")) for part in relative.parts),
                 "MCP manifest contains an unsafe file name")
            content = package.read(base + name)
            need(len(content) == row["size"] and hashlib.sha256(content).hexdigest() == row["sha256"].lower(),
                 "MCP archive file differs from its manifest")
            target = directory.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(content)
    return manifest


def capture_metadata(directory, expected_version):
    client = Client(directory / "mcp/Spherewright.Mcp.exe", directory / "wire", maximum=19, seconds=60,
                    descriptor_path=directory / "unavailable-bridge-descriptor.json")
    try:
        initialization = client.request("initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "Spherewright.Lab.PublicInterfaceCheck", "version": "1.0.0"},
        })
        need(initialization["serverInfo"]["version"] == expected_version,
             "observed MCP server version differs from the archive manifest")
        client.process.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
        client.process.stdin.flush()
        tools = client.request("tools/list", {})
        resources = client.request("resources/list", {})
        need(not tools.get("nextCursor") and not resources.get("nextCursor")
             and 1 <= len(resources["resources"]) <= 16, "complete bounded MCP catalogs are required")
        uris = [row["uri"] for row in resources["resources"]]
        resource_reads = [client.request("resources/read", {"uri": uri}) for uri in uris]
        if len(resource_reads) == 1:
            contents = resource_reads[0]
        else:
            contents = {"contents": [entry for result in resource_reads for entry in result["contents"]],
                        "resourceReadEnvelopes": [{"uri": uri, "fields": {k: v for k, v in result.items() if k != "contents"}}
                                                  for uri, result in zip(uris, resource_reads)]}
        capture = {"initialize": initialization, "tools/list": tools, "resources/list": resources,
                   "resources/read": contents}
    finally:
        closed = client.close()
    need(closed["normalEof"] and client.process.returncode == 0, "isolated archive MCP shutdown was not clean")
    output = directory / "metadata.json"
    put(output, capture)
    return output


def validate_clean_promotion(provenance):
    baseline = provenance["baseline"]
    candidate = provenance["candidate"]
    need(not baseline["sourceDirty"] and not candidate["sourceDirty"],
         "promotion requires two clean source cohorts")
    before, after = baseline["sourceSha"], candidate["sourceSha"]
    if before == after:
        return "same-source"

    product = LAB / "deps/Spherewright"

    def git(*arguments):
        try:
            return subprocess.check_output(["git", "-C", str(product), *arguments],
                                           stderr=subprocess.PIPE, timeout=30)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as error:
            raise RuntimeError("promotion requires the exact baseline and descendant candidate commits locally") from error

    git("merge-base", "--is-ancestor", before, after)
    version_path = "src/Spherewright.Contracts/Versioning/SpherewrightProduct.cs"
    build_props_path = "Directory.Build.props"
    changelog_path = f'packaging/thunderstore/changelog/{candidate["productVersion"]}.md'
    changes = {tuple(line.split("\t")) for line in
               git("diff", "--name-status", "--no-renames", before, after).decode("utf-8").splitlines()}
    required_change = ("M", version_path)
    allowed_changes = {required_change, ("M", build_props_path), ("A", changelog_path)}
    need(required_change in changes and changes <= allowed_changes,
         "promotion source differs beyond the product version file and its allowed packaging metadata")
    original = git("show", f"{before}:{version_path}")
    promoted = git("show", f"{after}:{version_path}")
    old_line = f'public const string CurrentVersion = "{baseline["productVersion"]}";'.encode()
    new_line = f'public const string CurrentVersion = "{candidate["productVersion"]}";'.encode()
    need(original.count(old_line) == 1 and original.replace(old_line, new_line, 1) == promoted,
         "promotion changes more than the exact product version constant")
    if ("M", build_props_path) in changes:
        original_props = git("show", f"{before}:{build_props_path}")
        promoted_props = git("show", f"{after}:{build_props_path}")
        old_prefix = f'<VersionPrefix>{baseline["productVersion"]}</VersionPrefix>'.encode()
        new_prefix = f'<VersionPrefix>{candidate["productVersion"]}</VersionPrefix>'.encode()
        need(original_props.count(old_prefix) == 1 and original_props.replace(old_prefix, new_prefix, 1) == promoted_props,
             "promotion changes more than the exact build version prefix")
    return "version-constant-only" if changes == {required_change} else "version-and-packaging-metadata-only"


def verify(args):
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    require_clean_promotion = getattr(args, "require_clean_promotion", False)
    archives = [
        ("Baseline", args.baseline_archive, args.baseline_sha256),
        ("Candidate", args.candidate_archive, args.candidate_sha256),
    ]
    comparator = LAB / "deps/Spherewright/scripts/compare-public-interface.ps1"
    command = ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(comparator)]
    provenance = {}
    for label, archive, hash_value in archives:
        directory = output / label.lower()
        manifest = extract_manifest_mcp(archive, hash_value, directory)
        version = manifest["productVersion"]
        need(re.fullmatch(r"0\.7\.[0-9]+", version) if label == "Baseline" else version == "1.0.0",
             f"incorrect {label.lower()} version for a 0.7-to-1.0 review")
        if label == "Baseline":
            need(not manifest["sourceDirty"], "the qualified 0.7 baseline requires clean source")
        provenance[label.lower()] = {"archiveSha256": hash_value.upper(), "sourceSha": manifest["sourceCommit"],
                                     "sourceDirty": manifest["sourceDirty"], "productVersion": version}
    same_clean_source = (not any(archive["sourceDirty"] for archive in provenance.values())
                         and provenance["baseline"]["sourceSha"] == provenance["candidate"]["sourceSha"])
    source_change = validate_clean_promotion(provenance) if require_clean_promotion else None
    for label, _, _ in archives:
        directory = output / label.lower()
        identity = provenance[label.lower()]
        version = identity["productVersion"]
        capture = capture_metadata(directory, version + ".0")
        contracts = directory / "mcp/Spherewright.Contracts.dll"
        command.extend([
            "-" + label + "MetadataPath", str(capture), "-" + label + "MetadataSha256", sha(capture),
            "-" + label + "ContractsPath", str(contracts), "-" + label + "ContractsSha256", sha(contracts),
            "-Expected" + label + "ServerVersion", version + ".0",
            "-Expected" + label + "SourceSha", identity["sourceSha"],
        ])
    report = output / "interface-comparison.json"
    result = subprocess.run([*command, "-OutputPath", str(report)], capture_output=True, timeout=120, check=False)
    (output / "compare-stdout.txt").write_bytes(result.stdout)
    (output / "compare-stderr.txt").write_bytes(result.stderr)
    need(result.returncode == 0 and report.is_file() and read(report)["passed"],
         f"archive interface comparison failed; review evidence in {output}")
    evidence = {"comparison": read(report), "archives": provenance,
                "requireCleanPromotion": require_clean_promotion, "sameCleanSource": same_clean_source,
                "promotionSourceChange": source_change,
                "scope": "Actual archived MCP and Contracts interface. A dirty candidate is a local trial."}
    put(output / "archive-interface-evidence.json", evidence)
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("baseline-archive", "candidate-archive", "output"):
        parser.add_argument("--" + flag, type=Path, required=True)
    for flag in ("baseline-sha256", "candidate-sha256"):
        parser.add_argument("--" + flag, required=True)
    parser.add_argument("--require-clean-promotion", action="store_true",
                        help="Require clean exact commits with the product version and its allowed packaging metadata.")
    verify(parser.parse_args())
