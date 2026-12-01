"""Single-caller ordinary blueprint execution with paid-object and stop evidence.

The product's Native prepare/commit paths remain authoritative. This adapter
does not choose hidden files, modify game state directly, or resubmit an
accepted action. Control files request a pause/cancel of the exact active ID.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import math
import time
import uuid

from blueprint_evidence import audit_progress, construction_budget, explicit_blueprint
from driver import NativePreacceptanceRefusal, ToolRefused
from evidence import need, read, read_published, sha


def _exact_progress(factory, build_id):
    value = factory.call('spherewright_get_blueprint_builds', dict(factory.ctx, buildId=build_id))
    builds = value.get('builds') or []
    need(len(builds) == 1 and builds[0].get('buildId') == build_id, 'exact_blueprint_progress_missing')
    return builds[0]


def _control(factory, role, build_id, action_id, seen):
    for index in range(1, 17):
        path = Path(factory.runtime.output) / f'{role}-control-{index:02d}.private.json'
        if index in seen or not path.exists():
            continue
        seen.add(index)
        try:
            request = read_published(path)
            valid = (isinstance(request, dict) and set(request) == {'buildId', 'actionId', 'mode'}
                     and request['buildId'] == build_id and request['actionId'] == action_id
                     and request['mode'] in ('pause', 'cancel'))
        except (OSError, ValueError, TypeError):
            valid = False
        if valid:
            factory.runtime.put(f'{role}-control-{index:02d}-accepted.private.json',
                                dict(buildId=build_id, actionId=action_id, mode=request['mode']))
            return request['mode']
        factory.runtime.put(f'{role}-control-{index:02d}-refused.private.json',
                            dict(reason='exact_active_blueprint_control_required', noGameAction=True))
    return None


def _stop_exact_action(factory, role, build_id, original, pause):
    """Submit one exact pause/cancel; retain both action identities on uncertainty."""
    for attempt in range(16):
        current_action = factory.call('spherewright_get_action_result', dict(actionId=original))
        if current_action.get('terminal') is True:
            factory.runtime.put('terminal-' + original + '.private.json', current_action)
            if current_action.get('state') != 'outcome_unknown': factory.active = None
            return current_action, None
        progress = _exact_progress(factory, build_id)
        args = dict(factory.ctx, buildId=build_id, expectedStateHash=progress['stateHash'], pauseOnly=pause)
        try:
            plan = factory.call('spherewright_prepare_cancel_blueprint', args)
        except ToolRefused as error:
            if error.error.get('code') == 'STALE_STATE' and factory.active == original:
                continue  # authoritative prepare refusal: no stop was accepted
            if error.error.get('code') == 'INVALID_REQUEST' and factory.active == original:
                # The original may have completed between the progress read and
                # stop preparation. Inspect the same action, never recreate it.
                continue
            raise
        need(plan.get('prepared') is True and plan.get('commitAllowedNow') is True
             and not plan.get('commitBlockers') and bool(plan.get('planToken'))
             and (plan.get('plannedBlueprintPause') is True if pause else plan.get('plannedBlueprintPause') is not True),
             'exact_blueprint_stop_echo_missing')
        name = f'{role}-stop-{attempt:02d}'
        factory.runtime.put(name + '-plan.private.json', plan)
        try:
            stop = factory.commit(name, 'spherewright_commit_cancel_blueprint',
                dict(factory.ctx, planToken=plan['planToken'], idempotencyKey=str(uuid.uuid4())))
        except NativePreacceptanceRefusal:
            # The original build remains active; only this stop was refused.
            factory.active = original
            continue
        result = factory.wait_original(stop)
        need(result.get('state') != 'outcome_unknown', 'blueprint_stop_outcome_unknown_no_replay')
        # Even a known failed stop leaves the original construction active.
        factory.active = original
        need(result.get('succeeded') is True, 'blueprint_stop_failed_original_retained')
        return factory.wait_original(original), result
    raise RuntimeError('fresh_blueprint_stop_not_accepted_original_still_active')


def execute(factory, step):
    role = step['role']; mode = step['mode']; expected_count = step['expectedObjectCount']
    prior = {}; previous_ids = set(); player = factory.player()
    if mode == 'new':
        code = explicit_blueprint(step['source'])
        site_request = dict(position=step['site']['position'], quarterTurns=step['site']['quarterTurns'],
                            expectedPlayerStateHash=player['stateHash'], stateHashVersion=1)
        inspection = factory.call('spherewright_inspect_blueprint', dict(factory.ctx, blueprintCode=code, site=site_request))
        site = inspection.get('site') or {}; power = site.get('power') or {}
        need(inspection.get('executable') is False and inspection.get('nativeSignatureVerified') is True
             and len(inspection.get('objects') or []) == expected_count
             and site.get('nativeCheckPerformed') is True and site.get('nativeCheckPassed') is True
             and site.get('inventorySufficient') is True and site.get('technologySatisfied') is True
             and site.get('blockers') == [] and power.get('allPlannedConsumersCovered') is True
             and power.get('fullBaseLoadBudgetSatisfied') is True and power.get('geometryBoundaryUncertain') is False
             and power.get('blockers') == [], 'blueprint_site_or_external_power_unproved_no_commit')
        factory.runtime.put(role + '-inspection.private.json', inspection)
        blueprint_hash = inspection['blueprintHash']
        args = dict(factory.ctx, blueprintCode=code, site=site_request, expectedStateHash=site['assessmentHash'],
                    expectedPlayerStateHash=player['stateHash'])
    else:
        ref = step['previousEvidence']; path = Path(ref['path'])
        need(sha(path) == ref['sha256'].upper(), 'previous_blueprint_evidence_changed')
        old = read(path); old_progress = old['progress']
        blueprint_hash = old_progress['blueprintHash']; build_id = step['buildId']
        previous = audit_progress(old_progress, build_id, blueprint_hash)
        prior = previous['completed']; previous_ids = set(prior)
        current = _exact_progress(factory, build_id)
        actual = audit_progress(current, build_id, blueprint_hash, prior)
        need(set(actual['completed']) == previous_ids and len(current['objects']) == expected_count,
             'cold_blueprint_completion_changed_no_replay')
        factory.runtime.put(role + '-cold-progress.private.json', current)
        args = dict(factory.ctx, resumeBuildId=build_id, expectedStateHash=current['stateHash'],
                    expectedPlayerStateHash=player['stateHash'])
    remaining = expected_count - len(previous_ids)
    limit = step.get('maximumObjectsToSubmit', remaining)
    need(type(limit) is int and 1 <= limit <= remaining, 'blueprint_submission_window_invalid')
    if 'maximumObjectsToSubmit' in step:
        args['maximumObjectsToSubmit'] = limit
    plan = factory.call('spherewright_prepare_blueprint_build', args)
    planned = plan.get('blueprintBuild') or {}; site_objects = (planned.get('site') or {}).get('objects')
    build_id = planned.get('buildId')
    try:
        parsed = uuid.UUID(build_id)
        valid_id = parsed.int != 0
    except (TypeError, ValueError, AttributeError):
        valid_id = False
    need(plan.get('prepared') is True and plan.get('commitAllowedNow') is True and not plan.get('commitBlockers')
         and bool(plan.get('planToken')) and valid_id and planned.get('blueprintHash') == blueprint_hash
         and len(site_objects or []) == expected_count and plan.get('plannedPaidConstructionReadmission') is not True,
         'blueprint_prepare_echo_missing_no_commit')
    if mode == 'resume':
        need(build_id == step['buildId'], 'blueprint_resume_identity_changed_no_commit')
    budget = construction_budget(site_objects, previous_ids, plan.get('itemBudget'),
                                 factory.runtime.config['materialCeilings'], factory.used, factory.material_holds)
    factory.runtime.put(role + '-plan.private.json', plan)
    provisional = 'unresolved-blueprint:' + role
    for item, count in budget.items():
        factory.material_holds[provisional + ':' + str(item)] = dict(itemId=item, count=count)
    factory.runtime.put(role + '-reservation.private.json', dict(buildId=build_id, budget=budget,
        previousCompleted=len(previous_ids), actualConsumptionNotYetProved=True))
    try:
        original = factory.commit(role, 'spherewright_commit_blueprint_build',
            dict(factory.ctx, planToken=plan['planToken'], idempotencyKey=str(uuid.uuid4())))
    except NativePreacceptanceRefusal:
        for item in budget: factory.material_holds.pop(provisional + ':' + str(item))
        factory.runtime.put(role + '-unaccepted-reservation-release.private.json', dict(noActionAccepted=True))
        raise
    for item in budget:
        factory.material_holds[original + ':' + str(item)] = factory.material_holds.pop(provisional + ':' + str(item))
    factory.runtime.put(role + '-accepted-reservation.private.json', dict(actionId=original, buildId=build_id, budget=budget))

    deadline = time.monotonic() + step['maximumSeconds']; seen = set(); stop_result = None
    while True:
        result = factory.call('spherewright_get_action_result', dict(actionId=original))
        if result.get('terminal') is True:
            factory.runtime.put('terminal-' + original + '.private.json', result)
            if result.get('state') == 'outcome_unknown':
                raise RuntimeError('original_blueprint_outcome_unknown_no_replay')
            factory.active = None
            break
        need(result.get('blueprintBuildId') in (None, build_id), 'active_blueprint_identity_changed')
        progress = _exact_progress(factory, build_id)
        observed = audit_progress(progress, build_id, blueprint_hash, prior, require_settled=False)
        request = _control(factory, role, build_id, original, seen)
        threshold = step.get('pauseAfterCompleted')
        if request is None and threshold is not None and len(observed['completed']) >= threshold:
            request = 'pause'
        if request is None and time.monotonic() >= deadline:
            request = 'pause'
        if request is not None:
            result, stop_result = _stop_exact_action(factory, role, build_id, original, request == 'pause')
            break
        time.sleep(step.get('pollSeconds', 2))

    need(result.get('terminal') is True and result.get('state') != 'outcome_unknown',
         'original_blueprint_outcome_unknown_no_replay')

    # Stop can leave an already-paid drone in flight. Do not save, release its
    # material reservation, or assert completion until it physically settles.
    settle_end = time.monotonic() + step.get('settleSeconds', 600)
    while True:
        progress = _exact_progress(factory, build_id)
        observed = audit_progress(progress, build_id, blueprint_hash, prior, require_settled=False)
        pending = any(row.get('state') == 'pending_construction' for row in progress['objects'])
        player = factory.player(); drones = player.get('constructionDrones') or {}
        idle = (drones.get('working') == 0 and drones.get('idle') == drones.get('total')
                and drones.get('pendingBuildTargets') == 0 and drones.get('pendingRepairTargets') == 0)
        if not pending and idle:
            break
        need(time.monotonic() < settle_end, 'blueprint_pending_drone_not_settled_reservation_retained')
        time.sleep(step.get('pollSeconds', 2))
    observed = audit_progress(progress, build_id, blueprint_hash, prior)
    new_ids = set(observed['completed']) - previous_ids
    spent = Counter(site_objects[i]['itemId'] for i in new_ids)
    need(all(item in budget and count <= budget[item] for item, count in spent.items()),
         'blueprint_actual_debit_exceeds_reserved_budget')
    new_used = dict(factory.used)
    for item, count in spent.items(): new_used[item] = new_used.get(item, 0) + count
    factory.runtime.put(role + '-settled-proof.private.json', dict(buildId=build_id, originalActionId=original,
        originalResult=result, stopResult=stop_result, progress=progress, previousCompleted=len(previous_ids),
        newlyCompleted=len(new_ids), actualSpentByItem=dict(spent), materialUsed=new_used,
        requestedMidpointPause=step.get('pauseAfterCompleted'),
        midpointPauseAchieved=(stop_result is not None and progress.get('phase')=='paused' and observed['remaining']>0)
            if step.get('pauseAfterCompleted') is not None else None,
        sameBuildNoReplay=True, externalSupplyAndOutputStillUnproved=True))
    factory.used = new_used
    for item in budget: factory.material_holds.pop(original + ':' + str(item))
    return progress
