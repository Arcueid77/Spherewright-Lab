import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest

root = Path(__file__).resolve().parents[2] / 'v0.5-voyager' / 'scripts'
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / 'live'))
from blueprint_executor import execute, operating_power_budget
from contracts import validate_steps

BUILD = '11111111-1111-4111-8111-111111111111'
ACTION = '22222222-2222-4222-8222-222222222222'
STOP = '33333333-3333-4333-8333-333333333333'


def completed(index, item_id):
    return dict(index=index, state='completed', prebuildId=1, entityId=10 + index,
        submittedAtGameTick=100 + 20 * index, completedAtGameTick=110 + 20 * index,
        inventoryBefore=10 - index, inventoryAfter=9 - index,
        beforeInventoryHash='before-' + str(index), afterInventoryHash='after-' + str(index))


def unsent(index):
    return dict(index=index, state='not_submitted', prebuildId=None, entityId=None,
                inventoryBefore=None, inventoryAfter=None)


def progress(count, phase='paused'):
    objects = [completed(i, 2001 if i < 2 else 2011) if i < count else unsent(i) for i in range(3)]
    return dict(buildId=BUILD, blueprintHash='code-hash', stateHash='progress-hash', persistenceHealthy=True,
        freshWorldReconciled=True, doNotReplayWholeBlueprint=True, blockers=[], phase=phase,
        submittedCount=count, completedCount=count, objects=objects,
        site=dict(objects=[dict(index=0, itemId=2001), dict(index=1, itemId=2001), dict(index=2, itemId=2011)]))


class FakeFactory:
    def __init__(self, folder):
        self.ctx = dict(sessionId='owned', planetId=104); self.active = None; self.used = {}; self.material_holds = {}
        self.records = {}; self.events = []; self.result_state = 'completed'; self.current = progress(3, 'completed')
        self.resume = False; self.midpoint = False; self.stop_requested = False
        self.runtime = SimpleNamespace(output=folder, config={'materialCeilings': {'2001': 10, '2011': 10}},
            put=lambda name, value: self.records.update({name: copy.deepcopy(value)}))

    def player(self):
        return dict(stateHash='player', constructionDrones=dict(working=0, idle=2, total=2,
            pendingBuildTargets=0, pendingRepairTargets=0))

    def call(self, tool, args):
        self.events.append((tool, args))
        site = dict(assessmentHash='site-hash', objects=progress(0)['site']['objects'],
            nativeCheckPerformed=True, nativeCheckPassed=True, inventorySufficient=True, technologySatisfied=True,
            blockers=[], power=dict(allPlannedConsumersCovered=True, fullBaseLoadBudgetSatisfied=True,
                geometryBoundaryUncertain=False, blockers=[]))
        if tool == 'spherewright_inspect_blueprint':
            return dict(executable=False, nativeSignatureVerified=True, blueprintHash='code-hash', objects=[1, 2, 3], site=site)
        if tool == 'spherewright_prepare_blueprint_build':
            amount = 1 if self.resume else 2
            return dict(prepared=True, commitAllowedNow=True, commitBlockers=[], planToken='plan',
                blueprintBuild=dict(buildId=BUILD, blueprintHash='code-hash', site=site),
                itemBudget=[dict(itemId=2001, count=amount, direction='consume'), dict(itemId=2011, count=1, direction='consume')])
        if tool == 'spherewright_get_blueprint_builds': return dict(builds=[copy.deepcopy(self.current)])
        if tool == 'spherewright_prepare_cancel_blueprint':
            return dict(prepared=True, commitAllowedNow=True, commitBlockers=[], planToken='stop', plannedBlueprintPause=True)
        if tool == 'spherewright_get_action_result':
            if self.result_state == 'outcome_unknown': return dict(terminal=True, state='outcome_unknown')
            if self.midpoint and not self.stop_requested: return dict(terminal=False, blueprintBuildId=BUILD)
            return dict(terminal=True, state='completed', succeeded=True, blueprintBuildId=BUILD)
        raise AssertionError(tool)

    def commit(self, role, tool, args):
        self.events.append((tool, args))
        if tool == 'spherewright_commit_cancel_blueprint':
            self.stop_requested = True; self.active = STOP; return STOP
        self.active = ACTION; return ACTION

    def wait_original(self, action):
        self.active = None
        return dict(terminal=True, state='completed', succeeded=True, actionId=action)


class BlueprintExecutorTests(unittest.TestCase):
    def step(self):
        return dict(kind='blueprint-work', role='bp', mode='new', expectedObjectCount=3, maximumSeconds=30,
            source={'code': 'BLUEPRINT:literal'}, site={'position': {'x': 1, 'y': 2, 'z': 3}, 'quarterTurns': 0})

    def test_whole_blueprint_accounts_only_proven_distinct_completed_entities(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); step = self.step(); validate_steps([step]); result = execute(f, step)
            self.assertEqual('completed', result['phase']); self.assertEqual({2001: 2, 2011: 1}, f.used)
            self.assertEqual({}, f.material_holds)
            self.assertEqual(3, f.records['bp-settled-proof.private.json']['newlyCompleted'])
            commits = [e for e in f.events if e[0] == 'spherewright_commit_blueprint_build']
            self.assertEqual(1, len(commits))
            prepare = next(e[1] for e in f.events if e[0] == 'spherewright_prepare_blueprint_build')
            self.assertNotIn('maximumObjectsToSubmit', prepare)

    def test_unknown_original_keeps_its_full_reservation_and_is_never_replayed(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); f.result_state = 'outcome_unknown'
            with self.assertRaisesRegex(RuntimeError, 'outcome_unknown_no_replay'): execute(f, self.step())
            self.assertEqual(ACTION, f.active); self.assertEqual({}, f.used)
            self.assertEqual({2001: 2, 2011: 1}, {v['itemId']: v['count'] for v in f.material_holds.values()})
            self.assertEqual(1, sum(e[0] == 'spherewright_commit_blueprint_build' for e in f.events))

    def test_uncovered_power_prevents_any_blueprint_commit(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); original_call = f.call
            def call(tool, args):
                result = original_call(tool, args)
                if tool == 'spherewright_inspect_blueprint': result['site']['power']['allPlannedConsumersCovered'] = False
                return result
            f.call = call
            with self.assertRaisesRegex(RuntimeError, 'external_power_unproved_no_commit'): execute(f, self.step())
            self.assertEqual({}, f.material_holds)
            self.assertFalse(any(e[0] == 'spherewright_commit_blueprint_build' for e in f.events))

    def test_ranked_site_plan_skips_blocked_candidate_and_binds_only_the_admitted_site(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); original_call = f.call

            def call(tool, args):
                result = original_call(tool, args)
                if tool == 'spherewright_inspect_blueprint':
                    if args['site']['quarterTurns'] == 0:
                        result['site']['nativeCheckPassed'] = False
                        result['site']['blockers'] = ['occupied']
                    else:
                        result['site']['assessmentHash'] = 'second-site-hash'
                return result

            f.call = call
            step = self.step(); first = step.pop('site'); second = dict(first, quarterTurns=1)
            step['candidateSites'] = [first, second]
            validate_steps([step]); execute(f, step)
            self.assertIn('bp-candidate-000.private.json', f.records)
            self.assertIn('bp-candidate-001.private.json', f.records)
            prepare = [args for tool, args in f.events if tool == 'spherewright_prepare_blueprint_build']
            self.assertEqual(1, len(prepare))
            self.assertEqual((1, 'second-site-hash'), (prepare[0]['site']['quarterTurns'], prepare[0]['expectedStateHash']))
            with self.assertRaisesRegex(ValueError, 'duplicate_blueprint_site_candidate'):
                validate_steps([dict(step, candidateSites=[first, first])])

    def test_observed_operating_budget_is_explicit_and_does_not_claim_full_load(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); original_call = f.call
            def call(tool, args):
                if tool == 'spherewright_get_power_summary':
                    f.events.append((tool, args))
                    return dict(sessionId='owned', planetId=104, capturedAtGameTick=101,
                        networks=[dict(networkId=5, energyCapacity=1000, energyRequired=500,
                                       energyServed=500, energyExported=0, consumerRatio=1)])
                result = original_call(tool, args)
                if tool == 'spherewright_inspect_blueprint':
                    result['site']['power'].update(fullBaseLoadBudgetSatisfied=False,
                        blockers=['full_base_load_generation_deficit'], capturedAtGameTick=100,
                        components=[dict(existingNetworkIds=[5], plannedNodeIndices=[],
                            newlyCoveredExistingConsumerIds=[], addedWindGenerationPerTick=0,
                            newlyCoveredExistingDemandPerTick=0, existingGenerationCapacityPerTick=900,
                            addedBaseDemandPerTick=100)])
                return result
            f.call = call
            with self.assertRaisesRegex(RuntimeError, 'external_power_unproved_no_commit'):
                execute(f, self.step())
            step = self.step(); step['powerPolicy'] = 'observed_operating_headroom'
            validate_steps([step]); execute(f, step)
            proof = f.records['bp-operating-power-proof.private.json']['proof']
            self.assertFalse(proof['fullBaseLoadBudgetSatisfied'])
            self.assertTrue(proof['futureLoadNotGuaranteed'])
            self.assertEqual(300, proof['networks'][0]['remainingPerTick'])
            self.assertEqual(1, sum(e[0] == 'spherewright_commit_blueprint_build' for e in f.events))

    def test_operating_budget_rejects_stale_brownout_oversubscription_and_network_joins(self):
        component = dict(existingNetworkIds=[5], plannedNodeIndices=[], newlyCoveredExistingConsumerIds=[],
            addedWindGenerationPerTick=0, newlyCoveredExistingDemandPerTick=0,
            existingGenerationCapacityPerTick=900, addedBaseDemandPerTick=100)
        inspection = dict(site=dict(power=dict(allPlannedConsumersCovered=True, geometryBoundaryUncertain=False,
            blockers=['full_base_load_generation_deficit'], capturedAtGameTick=100, components=[component])))
        network = dict(networkId=5, energyCapacity=1000, energyRequired=500, energyServed=500,
                       energyExported=0, consumerRatio=1)
        summary = dict(sessionId='owned', planetId=104, capturedAtGameTick=101, networks=[network])
        context = dict(sessionId='owned', planetId=104)
        self.assertIsNotNone(operating_power_budget(inspection, summary, context))
        for edit in ('stale', 'brownout', 'oversubscribed', 'join', 'wrong_session'):
            candidate = copy.deepcopy(inspection); sample = copy.deepcopy(summary)
            if edit == 'stale': sample['capturedAtGameTick'] = 701
            if edit == 'brownout': sample['networks'][0]['consumerRatio'] = 0.9
            if edit == 'oversubscribed': sample['networks'][0]['energyRequired'] = 850
            if edit == 'join': candidate['site']['power']['components'][0]['existingNetworkIds'] = [5, 6]
            if edit == 'wrong_session': sample['sessionId'] = 'different'
            with self.subTest(edit=edit): self.assertIsNone(operating_power_budget(candidate, sample, context))

    def test_power_policy_requires_a_known_explicit_value(self):
        step = self.step(); step['powerPolicy'] = 'ignore_power'
        with self.assertRaisesRegex(ValueError, 'invalid_blueprint_power_policy'): validate_steps([step])

    def test_failed_pause_keeps_original_action_and_material_reservation(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); f.midpoint = True; f.current = progress(1, 'running')
            f.wait_original = lambda action: dict(terminal=True, state='action_failed', succeeded=False, actionId=action)
            step = self.step(); step['pauseAfterCompleted'] = 1
            with self.assertRaisesRegex(RuntimeError, 'stop_failed_original_retained'): execute(f, step)
            self.assertEqual(ACTION, f.active); self.assertTrue(f.material_holds)

    def test_midpoint_pause_stops_exact_action_and_accounts_only_completed_objects(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); f.midpoint = True; f.current = progress(1, 'running')
            original_call = f.call
            def call(tool, args):
                if tool == 'spherewright_get_blueprint_builds' and f.stop_requested:
                    f.current = progress(1, 'paused')
                return original_call(tool, args)
            f.call = call; step = self.step(); step['pauseAfterCompleted'] = 1
            result = execute(f, step)
            self.assertEqual('paused', result['phase']); self.assertEqual({2001: 1}, f.used)
            self.assertEqual({}, f.material_holds)
            self.assertEqual(1, sum(e[0] == 'spherewright_commit_cancel_blueprint' for e in f.events))
            self.assertEqual(ACTION, f.records['bp-settled-proof.private.json']['originalActionId'])
            self.assertTrue(f.records['bp-settled-proof.private.json']['midpointPauseAchieved'])

    def test_explicit_smaller_batch_stops_without_claiming_whole_completion(self):
        with tempfile.TemporaryDirectory() as folder:
            f = FakeFactory(folder); f.current = progress(2, 'paused')
            step = self.step(); step['maximumObjectsToSubmit'] = 2
            result = execute(f, step)
            self.assertEqual('paused', result['phase']); self.assertEqual({2001: 2}, f.used)
            self.assertEqual(1, f.records['bp-settled-proof.private.json']['progress']['objects'].count(unsent(2)))
            prepare = next(e[1] for e in f.events if e[0] == 'spherewright_prepare_blueprint_build')
            self.assertEqual(2, prepare['maximumObjectsToSubmit'])

    def test_resume_reconciles_previous_receipt_without_recharging_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'previous.json'; path.write_text(json.dumps({'progress': progress(1)}), encoding='utf-8')
            f = FakeFactory(folder); f.resume = True; f.used = {2001: 1}; f.current = progress(1)
            original_call = f.call
            def call(tool, args):
                if tool == 'spherewright_get_action_result': f.current = progress(3, 'completed')
                return original_call(tool, args)
            f.call = call
            step = dict(kind='blueprint-work', role='resume', mode='resume', expectedObjectCount=3, maximumSeconds=30,
                buildId=BUILD, previousEvidence={'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
            validate_steps([step]); execute(f, step)
            self.assertEqual({2001: 2, 2011: 1}, f.used)
            self.assertEqual(2, f.records['resume-settled-proof.private.json']['newlyCompleted'])


if __name__ == '__main__': unittest.main()
