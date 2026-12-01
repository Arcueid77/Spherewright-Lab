"""A failed gas arrival can retain only its exact live player and receipt."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "live"))
from contracts import known_failed_gas_arrival


class KnownGasAttachmentTests(unittest.TestCase):
    def setUp(self):
        self.loaded = dict(localPlanetId=104, sessionId="owned", gameTick=100,
            gameLoaded=True, ownedBySpherewright=True, writesAllowed=True)
        self.request = dict(tool="spherewright_prepare_interplanetary_flight",
            arguments=dict(planetId=104, destinationPlanetId=103, sessionId="owned", useGasAtmosphere=True))
        self.plan = dict(prepared=True, commitAllowedNow=True, actionKind="interplanetary-flight",
            plannedGasAtmosphereFlight="arrival", planToken="plan-token")
        self.response = dict(toolError=False, response=dict(success=True, result=copy.deepcopy(self.plan)))
        self.commit = dict(tool="spherewright_commit_interplanetary_flight",
            arguments=dict(planetId=104, sessionId="owned", planToken="plan-token", idempotencyKey="unique"))
        self.accepted = dict(actionId="original-flight", actionKind="interplanetary-flight",
            idempotencyKey="unique", accepted=True, idempotentReplay=False)
        self.receipt = dict(actionId="original-flight", actionKind="interplanetary-flight", planetId=104,
            sessionId="owned", idempotencyKey="unique", terminal=True, succeeded=False,
            state="recovery_required", recoveryRequired=True, startedAtGameTick=200, completedAtGameTick=5100,
            message="Native flight on gas planet 103 did not reach stable atmospheric Fly state within the bounded settling window.")
        self.current = dict(gameLoaded=True, ownedBySpherewright=True, writesAllowed=True,
            sessionId="owned", localPlanetId=103, gameTick=5110)
        self.player = dict(sessionId="owned", planetId=103, movementState="Fly", isAlive=True,
            isOnPlanet=True, isFlying=True, isSailing=False, capturedAtGameTick=5111,
            speed=0.1, coreEnergy=899_000_000,
            nativePhysics=dict(currentOrderPresent=False, queuedOrderCount=0))

    def prove(self):
        return known_failed_gas_arrival(self.loaded, self.request, self.response, self.plan,
            self.commit, self.accepted, self.receipt, self.current, self.player)

    def test_attaches_to_the_known_failed_arrival_and_preserves_its_terminal_state(self):
        self.assertTrue(self.prove())
        self.assertEqual("recovery_required", self.receipt["state"])
        self.assertFalse(self.receipt["succeeded"])

    def test_rejects_other_actions_contexts_or_active_orders(self):
        for row, key, wrong in (
            (self.request["arguments"], "destinationPlanetId", 105),
            (self.request["arguments"], "useGasAtmosphere", False),
            (self.accepted, "idempotentReplay", True),
            (self.commit["arguments"], "planToken", "different-plan"),
            (self.receipt, "state", "outcome_unknown"),
            (self.receipt, "completedAtGameTick", 5112),
            (self.receipt, "message", "Other flight failure"),
            (self.current, "writesAllowed", False),
            (self.player, "movementState", "Sail"),
            (self.player, "coreEnergy", 119_999_999),
            (self.player, "speed", 0.3),
            (self.player["nativePhysics"], "currentOrderPresent", True),
        ):
            with self.subTest(field=key, value=wrong):
                original = row[key]
                row[key] = wrong
                self.assertFalse(self.prove())
                row[key] = original


if __name__ == "__main__":
    unittest.main()
