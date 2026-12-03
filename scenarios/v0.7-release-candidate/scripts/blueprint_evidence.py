"""Pure, fail-closed checks for an explicit ordinary blueprint and its durable receipts."""
from __future__ import annotations

from collections import Counter
import hashlib
from pathlib import Path


def explicit_blueprint(source):
    """Read only the supplied code or exact file, never interpret its metadata as instructions."""
    if not isinstance(source, dict):
        raise ValueError('explicit_blueprint_source_required')
    if set(source) == {'code'} and isinstance(source['code'], str):
        code = source['code']
    elif set(source) == {'filePath', 'sha256'} and all(isinstance(source[k], str) and source[k] for k in source):
        path = Path(source['filePath'])
        if not path.is_file() or path.is_symlink() or path.stat().st_size > 256 * 1024:
            raise ValueError('explicit_blueprint_file_invalid')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest().upper() != source['sha256'].upper():
            raise ValueError('explicit_blueprint_file_changed')
        code = raw.decode('utf-8-sig')
    else:
        raise ValueError('explicit_blueprint_source_required')
    # A normal text file may end in a newline; preserve the code's interior.
    code = code.strip()
    if not code.startswith('BLUEPRINT:') or len(code.encode('utf-8')) > 256 * 1024:
        raise ValueError('explicit_native_blueprint_invalid')
    return code


def construction_budget(site_objects, completed, budget, ceilings, used, holds, policy='cumulative_ceiling'):
    if (not isinstance(site_objects, (list, tuple)) or not 1 <= len(site_objects) <= 256
            or any(not isinstance(o, dict) or o.get('index') != i or type(o.get('itemId')) is not int
                   or o['itemId'] <= 0 for i, o in enumerate(site_objects))):
        raise ValueError('blueprint_site_objects_invalid')
    if not isinstance(completed, set) or any(type(i) is not int or not 0 <= i < len(site_objects) for i in completed):
        raise ValueError('blueprint_previous_completion_invalid')
    expected = Counter(o['itemId'] for i, o in enumerate(site_objects) if i not in completed)
    if not isinstance(budget, list) or any(not isinstance(row, dict) or type(row.get('itemId')) is not int
            or type(row.get('count')) is not int or row['count'] <= 0 or row.get('direction') != 'consume' for row in budget):
        raise ValueError('blueprint_material_budget_invalid')
    actual = {row['itemId']: row['count'] for row in budget}
    if len(actual) != len(budget) or actual != dict(expected):
        raise ValueError('blueprint_material_budget_mismatch')
    if policy not in ('cumulative_ceiling', 'native_action_budget'):
        raise ValueError('unknown_material_policy')
    if any(type(used.get(item, 0)) is not int or used.get(item, 0) < 0 for item in actual):
        raise ValueError('blueprint_material_use_invalid')
    if policy == 'native_action_budget':
        if holds:
            raise ValueError('unsettled_material_reservation_blocks_new_action')
        return actual
    for item, amount in actual.items():
        held = sum(h['count'] for h in holds.values() if h.get('itemId') == item)
        limit = ceilings.get(str(item), 0)
        if type(limit) is not int or used.get(item, 0) + held + amount > limit:
            raise ValueError('blueprint_material_ceiling_exceeded')
    return actual


def audit_progress(progress, build_id, blueprint_hash, previous_completed=None, require_settled=True):
    if (not isinstance(progress, dict) or progress.get('buildId') != build_id
            or progress.get('blueprintHash') != blueprint_hash
            or progress.get('persistenceHealthy') is not True or progress.get('freshWorldReconciled') is not True
            or progress.get('doNotReplayWholeBlueprint') is not True or progress.get('blockers') != []):
        raise ValueError('blueprint_durable_progress_unproved')
    objects = progress.get('objects'); site = (progress.get('site') or {}).get('objects')
    if (not isinstance(objects, list) or not isinstance(site, list) or not 1 <= len(objects) <= 256
            or len(objects) != len(site) or any(not isinstance(o, dict) or o.get('index') != i
                for i, o in enumerate(objects)) or any(not isinstance(o, dict) or o.get('index') != i
                or type(o.get('itemId')) is not int or o['itemId'] <= 0 for i, o in enumerate(site))):
        raise ValueError('blueprint_progress_shape_invalid')
    prior = {} if previous_completed is None else previous_completed
    if not isinstance(prior, dict):
        raise ValueError('blueprint_previous_completion_invalid')
    completed = {}; prepaid = Counter(); prebuild_intervals = {}; entity_ids = set(); submitted_count = 0
    identity_fields = ('index', 'prebuildId', 'entityId', 'submittedAtGameTick', 'completedAtGameTick',
                       'inventoryBefore', 'inventoryAfter', 'beforeInventoryHash', 'afterInventoryHash')
    for i, obj in enumerate(objects):
        state = obj.get('state')
        if state in ('not_submitted', 'blocked'):
            if any(obj.get(k) is not None for k in ('prebuildId', 'entityId', 'inventoryBefore', 'inventoryAfter')):
                raise ValueError('blueprint_unsubmitted_object_has_receipt')
            continue
        if state not in ('pending_construction', 'completed') or require_settled and state != 'completed':
            raise ValueError('blueprint_object_not_safely_settled')
        prebuild = obj.get('prebuildId'); before = obj.get('inventoryBefore'); after = obj.get('inventoryAfter')
        if (type(prebuild) is not int or prebuild <= 0
                or type(before) is not int or type(after) is not int or before < 1 or after != before - 1
                or type(obj.get('submittedAtGameTick')) is not int or obj['submittedAtGameTick'] < 0
                or not isinstance(obj.get('beforeInventoryHash'), str) or not obj['beforeInventoryHash']
                or not isinstance(obj.get('afterInventoryHash'), str) or not obj['afterInventoryHash']):
            raise ValueError('blueprint_object_debit_unproved')
        submitted_count += 1
        if state == 'completed':
            entity = obj.get('entityId'); done = obj.get('completedAtGameTick')
            if type(entity) is not int or entity <= 0 or entity in entity_ids or type(done) is not int or done < obj['submittedAtGameTick']:
                raise ValueError('blueprint_object_identity_unproved')
            entity_ids.add(entity); completed[i] = {key: obj.get(key) for key in identity_fields}
        prebuild_intervals.setdefault(prebuild, []).append((obj['submittedAtGameTick'], obj.get('completedAtGameTick')))
        prepaid[site[i]['itemId']] += 1
    # DSP may recycle a prebuild pool ID after an earlier object has completed.
    # Reuse is safe only when the earlier completion is proved before the next
    # submission; entity IDs for completed objects must still be unique.
    for intervals in prebuild_intervals.values():
        ordered = sorted(intervals, key=lambda row: row[0])
        if any(end is None or end > nxt[0] for (_, end), nxt in zip(ordered, ordered[1:])):
            raise ValueError('blueprint_prebuild_reuse_unresolved')
    if any(i not in completed or any(completed[i].get(k) != value.get(k) for k in identity_fields)
           for i, value in prior.items()):
        raise ValueError('blueprint_previous_object_changed')
    if (progress.get('submittedCount') != submitted_count or progress.get('completedCount') != len(completed)
            or progress.get('phase') not in ('running', 'paused', 'cancelled', 'blocked', 'completed',
                                             'interrupted_requires_fresh_prepare')):
        raise ValueError('blueprint_progress_counts_invalid')
    return {'completed': completed, 'paidByItem': dict(prepaid), 'remaining': len(objects) - len(completed)}
