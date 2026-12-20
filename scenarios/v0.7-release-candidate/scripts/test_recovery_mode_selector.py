import copy
import unittest

from recovery_mode_selector import (
    DEFAULT_MODE,
    VERIFIED_NEWER_MODE,
    choose_recovery_mode,
)


class RecoveryModeSelectorTests(unittest.TestCase):
    def setUp(self):
        self.facts = {
            "native_status": {
                "fresh": True,
                "game_loaded": False,
                "version": "0.10.35.29659",
                "admission": "trial",
                "descriptor_current": True,
            },
            "known_progress_floor_tick": 143121736,
            "slots": {
                "owned_primary": {
                    "role": "owned_primary",
                    "complete": True,
                    "verified": True,
                    "peaceful": True,
                    "native_version": "0.10.35.29659",
                    "game_tick": 143121736,
                    "sha256": "a" * 64,
                    "world_identity_sha256": "1" * 64,
                },
                "last_exit": {
                    "role": "last_exit",
                    "complete": True,
                    "verified": True,
                    "peaceful": True,
                    "native_version": "0.10.35.29659",
                    "game_tick": 143121736,
                    "sha256": "b" * 64,
                    "world_identity_sha256": "1" * 64,
                },
                "autosave0": {
                    "role": "autosave0",
                    "complete": True,
                    "verified": True,
                    "peaceful": True,
                    "native_version": "0.10.35.29659",
                    "game_tick": 143130000,
                    "sha256": "c" * 64,
                    "world_identity_sha256": "1" * 64,
                },
            },
        }

    def test_same_tick_primary_and_last_exit_select_default_without_boundaries_or_consent(self):
        decision = choose_recovery_mode(self.facts)
        self.assertEqual(DEFAULT_MODE, decision.mode)
        self.assertEqual({"recoveryMode": "default"}, decision.prepare_arguments)
        self.assertNotIn("userConfirmedInConversation", decision.prepare_arguments)
        self.assertNotIn("minimumRecoveryGameTick", decision.prepare_arguments)
        self.assertNotIn("expectedRecoveryGameTick", decision.prepare_arguments)
        # A newer AutoSave0 is not a fallback and does not alter the fixed-slot choice.
        self.assertEqual(143130000, self.facts["slots"]["autosave0"]["game_tick"])

    def test_strictly_newer_last_exit_requires_matching_exact_grant_and_ticks(self):
        facts = copy.deepcopy(self.facts)
        last = facts["slots"]["last_exit"]
        last["game_tick"] = 143121800
        facts["known_progress_floor_tick"] = 143121736
        facts["verified_newer_grant"] = {
            "explicit_confirmation_observed": True,
            "candidate_tick": 143121800,
            "known_progress_floor_tick": 143121736,
            "candidate_sha256": "b" * 64,
        }

        decision = choose_recovery_mode(facts)
        self.assertEqual(VERIFIED_NEWER_MODE, decision.mode)
        self.assertEqual({
            "recoveryMode": "verified_newer_lastexit",
            "minimumRecoveryGameTick": 143121736,
            "expectedRecoveryGameTick": 143121800,
        }, decision.prepare_arguments)
        self.assertTrue(decision.requires_confirmation_attestation)
        self.assertNotIn("userConfirmedInConversation", decision.prepare_arguments)

    def test_newer_candidate_without_exact_matching_authorization_stops(self):
        facts = copy.deepcopy(self.facts)
        facts["slots"]["last_exit"]["game_tick"] = 143121800
        self.assertFalse(choose_recovery_mode(facts).allowed)

        facts["verified_newer_grant"] = {
            "explicit_confirmation_observed": True,
            "candidate_tick": 143121736,  # stale/misbound primary tick
            "known_progress_floor_tick": 143121736,
            "candidate_sha256": "b" * 64,
        }
        self.assertFalse(choose_recovery_mode(facts).allowed)

        facts["verified_newer_grant"]["candidate_tick"] = 143121800
        facts["verified_newer_grant"]["candidate_sha256"] = "d" * 64
        self.assertFalse(choose_recovery_mode(facts).allowed)

        facts["verified_newer_grant"]["candidate_sha256"] = "b" * 64
        facts["verified_newer_grant"]["known_progress_floor_tick"] = 143121735
        self.assertFalse(choose_recovery_mode(facts).allowed)

        facts["verified_newer_grant"]["known_progress_floor_tick"] = 143121736
        facts["verified_newer_grant"]["candidate_tick"] = True
        self.assertFalse(choose_recovery_mode(facts).allowed)

    def test_older_or_unknown_last_exit_stops(self):
        facts = copy.deepcopy(self.facts)
        facts["slots"]["last_exit"]["game_tick"] = 143121700
        self.assertFalse(choose_recovery_mode(facts).allowed)
        facts["slots"]["last_exit"]["game_tick"] = None
        self.assertFalse(choose_recovery_mode(facts).allowed)

    def test_stale_descriptor_and_non_trial_native_status_stop(self):
        for field, value in (("descriptor_current", False), ("fresh", False),
                             ("game_loaded", True), ("version", "unknown"),
                             ("admission", "trialPrompt")):
            facts = copy.deepcopy(self.facts)
            facts["native_status"][field] = value
            self.assertFalse(choose_recovery_mode(facts).allowed, field)

    def test_incomplete_unverified_unpeaceful_or_wrong_version_slot_stops(self):
        for field, value in (("complete", False), ("verified", False),
                             ("peaceful", False), ("native_version", "0.10.35.29151")):
            facts = copy.deepcopy(self.facts)
            facts["slots"]["owned_primary"][field] = value
            self.assertFalse(choose_recovery_mode(facts).allowed, field)

    def test_identity_mismatch_or_unknown_progress_stops(self):
        facts = copy.deepcopy(self.facts)
        facts["slots"]["last_exit"]["world_identity_sha256"] = "2" * 64
        self.assertFalse(choose_recovery_mode(facts).allowed)
        facts = copy.deepcopy(self.facts)
        facts["known_progress_floor_tick"] = None
        self.assertFalse(choose_recovery_mode(facts).allowed)

    def test_role_and_tick_field_misbinding_stops(self):
        facts = copy.deepcopy(self.facts)
        facts["slots"]["last_exit"]["role"] = "owned_primary"
        self.assertFalse(choose_recovery_mode(facts).allowed)
        facts = copy.deepcopy(self.facts)
        facts["slots"]["owned_primary"]["game_tick"] = True
        self.assertFalse(choose_recovery_mode(facts).allowed)
        facts = copy.deepcopy(self.facts)
        facts["known_progress_floor_tick"] = 143121737
        self.assertFalse(choose_recovery_mode(facts).allowed)


if __name__ == "__main__":
    unittest.main()
