"""Protect a current save at a verified idle menu without closing the original process."""
from pathlib import Path
import datetime as dt
import shutil


def create_menu_backup(runtime, prior, saved_action, observe_menu, output, sha, put, need):
    """All callers must supply the original terminal save/menu receipt and live menu observer."""
    tick = runtime.config["sourceTick"]
    readback = saved_action.get("mainMenuReturnReadback") or {}
    need(saved_action.get("actionKind") == "return-to-main-menu"
         and saved_action.get("terminal") is True and saved_action.get("succeeded") is True
         and saved_action.get("state") == "completed" and saved_action.get("completedAtGameTick") == tick
         and readback.get("savedGameTick") == tick
         and all(readback.get(k) is True for k in
                 ("normalSaveConfirmed", "completeSaveVerified", "nativeEndRequested", "mainMenuVerified")),
         "original_menu_save_receipt_unproved")
    need(prior.get("complete") is True and prior.get("verified") is True, "prior_complete_backup_missing")
    need(observe_menu(), "original_idle_menu_unproved")
    paths = runtime.protected_paths()
    proofs = runtime.native_proofs()
    need(proofs["primary"]["gameTick"] == proofs["lastExit"]["gameTick"] == tick,
         "menu_save_not_latest_exact_boundary")
    cache = {Path(r["originalPath"]).resolve(): r for r in prior["rows"]}
    dest = Path(output).resolve()
    dest.mkdir(parents=False, exist_ok=False)
    rows = []
    for index, path in enumerate(sorted(paths, key=lambda p: str(p).casefold())):
        digest = sha(path)
        size = path.stat().st_size
        old = cache.get(path.resolve())
        if old and old["bytes"] == size and old["sha256"] == digest and sha(old["backupPath"]) == digest:
            row = dict(old)
        else:
            target = dest / f"{index:05d}.protected"
            shutil.copyfile(path, target)
            need(target.stat().st_size == size and sha(target) == digest, "menu_backup_copy_failed")
            row = dict(originalPath=str(path), backupPath=str(target), bytes=size, sha256=digest)
        need(sha(path) == digest, "menu_backup_source_changed")
        rows.append(row)
    need(paths == runtime.protected_paths() and proofs == runtime.native_proofs(), "menu_backup_cut_changed")
    need(observe_menu(), "original_idle_menu_changed_during_backup")
    need(paths == runtime.protected_paths() and proofs == runtime.native_proofs()
         and all(sha(r["originalPath"]) == r["sha256"] and sha(r["backupPath"]) == r["sha256"] for r in rows),
         "menu_backup_final_verification_failed")
    manifest = dict(complete=True, verified=True, sourceSha=runtime.config["sourceSha"],
                    nativeSaveRoles=list(runtime.config["savePaths"]),
                    createdAtUtc=dt.datetime.now(dt.timezone.utc).isoformat(), latest=proofs, rows=rows)
    put(dest / "manifest.private.json", manifest)
    return manifest
