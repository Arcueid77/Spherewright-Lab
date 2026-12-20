"""Pure, fail-closed recovery-mode selection from already verified Native facts.

This module performs no file I/O and never calls MCP. The caller must obtain fresh
public status and independently verify the fixed save slots and protected copies.
"""

from dataclasses import dataclass
import re


TRIAL_NATIVE_VERSION = "0.10.35.29659"
DEFAULT_MODE = "default"
VERIFIED_NEWER_MODE = "verified_newer_lastexit"
_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


@dataclass(frozen=True)
class RecoveryDecision:
    mode: str | None
    reason: str
    minimum_game_tick: int | None = None
    expected_game_tick: int | None = None

    @property
    def allowed(self) -> bool:
        return self.mode is not None

    @property
    def requires_confirmation_attestation(self) -> bool:
        """The newer mode still needs the MCP caller's explicit confirmation field."""
        return self.mode == VERIFIED_NEWER_MODE

    @property
    def prepare_arguments(self) -> dict:
        """Return only recovery-mode fields; never invent a resume token or consent."""
        if self.mode is None:
            return {}
        result = {"recoveryMode": self.mode}
        if self.mode == VERIFIED_NEWER_MODE:
            result["minimumRecoveryGameTick"] = self.minimum_game_tick
            result["expectedRecoveryGameTick"] = self.expected_game_tick
        return result


def _stop(reason: str) -> RecoveryDecision:
    return RecoveryDecision(None, reason)


def _valid_tick(value) -> bool:
    return type(value) is int and value > 0


def _valid_digest(value) -> bool:
    return isinstance(value, str) and _SHA256.fullmatch(value) is not None


def _verified_slot(slot, expected_role: str):
    if not isinstance(slot, dict) or slot.get("role") != expected_role:
        return None
    if (slot.get("complete") is not True or slot.get("verified") is not True
            or slot.get("peaceful") is not True
            or slot.get("native_version") != TRIAL_NATIVE_VERSION
            or not _valid_tick(slot.get("game_tick"))
            or not _valid_digest(slot.get("sha256"))
            or not _valid_digest(slot.get("world_identity_sha256"))):
        return None
    return slot


def choose_recovery_mode(facts: dict) -> RecoveryDecision:
    """Select default or the explicitly authorized exact newer LastExit mode.

    ``facts`` must be a sanitized view of fresh public Native status and an
    independent complete-slot verifier. Slots are keyed by their fixed semantic
    roles (``owned_primary`` and ``last_exit``); the embedded role is checked too.
    ``autosave0`` is deliberately ignored and can never become a fallback.

    Required normalized fields are ``native_status.{fresh, game_loaded, version,
    admission, descriptor_current}``, ``known_progress_floor_tick``, and
    ``slots.{owned_primary,last_exit}.{role, complete, verified, peaceful,
    native_version, game_tick, sha256, world_identity_sha256}``. ``verified_newer_grant``
    is required only for a strictly newer LastExit and must contain
    ``{explicit_confirmation_observed, candidate_tick, known_progress_floor_tick,
    candidate_sha256}`` matching that exact verified slot.

    A strict-newer grant is accepted only when its candidate tick, known progress
    floor, and SHA-256 match this exact LastExit and the caller has recorded an
    explicit conversation confirmation for that candidate. This function does
    not put ``userConfirmedInConversation`` into the returned MCP arguments.
    """
    if not isinstance(facts, dict):
        return _stop("facts_missing")

    native = facts.get("native_status")
    if (not isinstance(native, dict) or native.get("fresh") is not True
            or native.get("game_loaded") is not False
            or native.get("version") != TRIAL_NATIVE_VERSION
            or native.get("admission") != "trial"
            or native.get("descriptor_current") is not True):
        return _stop("native_status_or_descriptor_not_current_trial_menu")

    floor = facts.get("known_progress_floor_tick")
    if not _valid_tick(floor):
        return _stop("known_progress_floor_unknown")

    slots = facts.get("slots")
    if not isinstance(slots, dict):
        return _stop("fixed_slots_unknown")
    primary = _verified_slot(slots.get("owned_primary"), "owned_primary")
    last_exit = _verified_slot(slots.get("last_exit"), "last_exit")
    if primary is None or last_exit is None:
        return _stop("primary_or_last_exit_not_complete_and_verified")
    if primary["world_identity_sha256"].lower() != last_exit["world_identity_sha256"].lower():
        return _stop("primary_last_exit_identity_mismatch")
    if primary["game_tick"] < floor or last_exit["game_tick"] < floor:
        return _stop("saved_slots_do_not_cover_known_progress")

    primary_tick = primary["game_tick"]
    last_exit_tick = last_exit["game_tick"]
    if last_exit_tick == primary_tick:
        return RecoveryDecision(DEFAULT_MODE, "complete_primary_and_last_exit_same_tick")
    if last_exit_tick < primary_tick:
        return _stop("last_exit_is_older_than_primary")

    grant = facts.get("verified_newer_grant")
    if not isinstance(grant, dict):
        return _stop("strictly_newer_last_exit_requires_exact_candidate_grant")
    grant_matches = (
        grant.get("explicit_confirmation_observed") is True
        and type(grant.get("candidate_tick")) is int
        and grant.get("candidate_tick") == last_exit_tick
        and type(grant.get("known_progress_floor_tick")) is int
        and grant.get("known_progress_floor_tick") == floor
        and isinstance(grant.get("candidate_sha256"), str)
        and grant["candidate_sha256"].lower() == last_exit["sha256"].lower()
    )
    if not grant_matches:
        return _stop("newer_candidate_grant_does_not_match_exact_last_exit")

    return RecoveryDecision(
        VERIFIED_NEWER_MODE,
        "strictly_newer_complete_last_exit_matches_explicit_candidate_grant",
        minimum_game_tick=floor,
        expected_game_tick=last_exit_tick,
    )
