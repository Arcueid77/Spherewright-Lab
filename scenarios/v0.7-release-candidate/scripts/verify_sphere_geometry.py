"""Conservatively verify a fully captured, geodesic Dyson layer.

Input is the saved layerPage result of public get_dyson_state calls. This
offline verifier cannot establish provenance: retain the original MCP
receipts separately. Curved Euler frames and non-convex faces are rejected
because this input does not expose their Native rendered boundaries.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict, deque
from pathlib import Path

EPS = 1e-9
AREA_TOLERANCE = 2e-5


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    size = norm(a)
    require(math.isfinite(size) and size > EPS, 'degenerate_direction')
    return tuple(x / size for x in a)


def angle(a, b):
    return math.atan2(norm(cross(a, b)), max(-1.0, min(1.0, dot(a, b))))


def on_arc(point, a, b, tolerance=1e-8):
    return abs(angle(a, point) + angle(point, b) - angle(a, b)) <= tolerance


def arc_intersects(left, right, positions):
    a_id, b_id = left
    c_id, d_id = right
    a, b, c, d = (positions[i] for i in (a_id, b_id, c_id, d_id))
    shared = set(left) & set(right)
    if shared:
        shared_id = next(iter(shared))
        first = b if a_id == shared_id else a
        second = d if c_id == shared_id else c
        origin = positions[shared_id]
        return on_arc(first, origin, second) or on_arc(second, origin, first)
    normal1, normal2 = cross(a, b), cross(c, d)
    intersection = cross(normal1, normal2)
    if norm(intersection) <= EPS:
        return any(on_arc(p, x, y) for p, x, y in ((a, c, d), (b, c, d), (c, a, b), (d, a, b)))
    point = unit(intersection)
    opposite = tuple(-x for x in point)
    return any(on_arc(p, a, b) and on_arc(p, c, d) for p in (point, opposite))


def spherical_triangle_area(a, b, c):
    return 2 * math.atan2(abs(dot(a, cross(b, c))), 1 + dot(a, b) + dot(b, c) + dot(c, a))


def normalize_pages(pages):
    require(isinstance(pages, list) and pages, 'pages_required')
    pages = [p.get('layerPage', p) if isinstance(p, dict) else None for p in pages]
    require(all(isinstance(p, dict) for p in pages), 'invalid_page')
    first = pages[0]
    fields = ('snapshotId', 'sessionId', 'planetId', 'starId', 'layerId', 'capturedAtGameTick',
              'orbitRadius', 'orbitRotation', 'designStateHash', 'pageCount', 'totalNodes', 'totalFrames', 'totalShells')
    require(all(k in first for k in fields), 'page_identity_incomplete')
    require(isinstance(first['snapshotId'], str) and first['snapshotId'] and isinstance(first['sessionId'], str) and first['sessionId'] and
            isinstance(first['designStateHash'], str) and re.fullmatch(r'sha256:[0-9a-fA-F]{64}', first['designStateHash']) and
            all(integer(first[k], 1) for k in ('planetId', 'starId', 'layerId')) and integer(first['capturedAtGameTick']), 'page_identity_invalid')
    rotation = first['orbitRotation']
    require(isinstance(rotation, dict) and all(type(rotation.get(k)) in (float, int) and math.isfinite(rotation[k]) for k in ('x', 'y', 'z', 'w')) and
            abs(sum(rotation[k] ** 2 for k in ('x', 'y', 'z', 'w')) - 1) < 1e-4, 'invalid_layer_rotation')
    require(integer(first['pageCount'], 1) and first['pageCount'] <= 8192 and
            all(integer(first[k]) for k in ('totalNodes', 'totalFrames', 'totalShells')) and
            sum(first[k] for k in ('totalNodes', 'totalFrames', 'totalShells')) <= 8192, 'page_count_invalid')
    require(all(p.get('completeNativeCapture') is True and all(p.get(k) == first[k] for k in fields) for p in pages),
            'mixed_or_incomplete_capture')
    require(all(all(isinstance(p.get(k), list) for k in ('nodes', 'frames', 'shells')) and
                sum(len(p[k]) for k in ('nodes', 'frames', 'shells')) <= 100 for p in pages), 'page_size_invalid')
    indices = [p.get('pageIndex') for p in pages]
    require(all(integer(i) for i in indices) and len(set(indices)) == len(indices) == first['pageCount'] and
            set(indices) == set(range(first['pageCount'])), 'missing_or_duplicate_page')
    result = {}
    for kind, id_key, total in (('nodes', 'nodeId', 'totalNodes'), ('frames', 'frameId', 'totalFrames'),
                                 ('shells', 'shellId', 'totalShells')):
        objects = {}
        for page in pages:
            entries = page.get(kind)
            require(isinstance(entries, list), 'page_objects_missing')
            for entry in entries:
                require(isinstance(entry, dict) and integer(entry.get(id_key), 1), 'invalid_object_identity')
                key = entry[id_key]
                if key in objects:
                    require(objects[key] == entry, 'conflicting_duplicate_object')
                objects[key] = entry
        require(len(objects) == first[total], 'object_count_mismatch')
        result[kind] = objects
    require(sum(len(s.get('nodeIds', [])) for s in result['shells'].values()) <= 32768, 'boundary_limit_exceeded')
    return first, result


def summarize_delivery(nodes, frames, shells):
    structure = dict(delivered=0, required=0, pendingNodeIds=[], pendingFrameIds=[])
    cells = dict(delivered=0, required=0, pendingShellIds=[])
    for node_id, node in sorted(nodes.items()):
        current, maximum = node.get('structurePoints'), node.get('maximumStructurePoints')
        require(integer(current) and integer(maximum, 1) and current <= maximum, 'invalid_node_delivery')
        structure['delivered'] += current
        structure['required'] += maximum
        if current < maximum:
            structure['pendingNodeIds'].append(node_id)
    for frame_id, frame in sorted(frames.items()):
        left, right, maximum = frame.get('structurePointsA'), frame.get('structurePointsB'), frame.get('maximumStructurePoints')
        require(integer(left) and integer(right) and integer(maximum, 1) and left + right <= maximum, 'invalid_frame_delivery')
        structure['delivered'] += left + right
        structure['required'] += maximum
        if left + right < maximum:
            structure['pendingFrameIds'].append(frame_id)
    for shell_id, shell in sorted(shells.items()):
        current, maximum = shell.get('cellPoints'), shell.get('maximumCellPoints')
        require(integer(current) and integer(maximum, 1) and current <= maximum, 'invalid_cell_delivery')
        cells['delivered'] += current
        cells['required'] += maximum
        if current < maximum:
            cells['pendingShellIds'].append(shell_id)
    return {'structurePoints': structure, 'cellPoints': cells,
            'allCapturedObjectsDelivered': any((nodes, frames, shells)) and
            structure['delivered'] == structure['required'] and cells['delivered'] == cells['required']}


def verify(pages, *, report_open_geometry=False):
    first, objects = normalize_pages(pages)
    nodes, frames, shells = (objects[k] for k in ('nodes', 'frames', 'shells'))
    delivery = summarize_delivery(nodes, frames, shells)
    try:
        geometry = verify_geometry(first['orbitRadius'], nodes, frames, shells)
    except ValueError as error:
        if not report_open_geometry:
            raise
        geometry = {'geometryClosed': False, 'reason': str(error)}
    return {**geometry, 'delivered': geometry['geometryClosed'] and delivery['allCapturedObjectsDelivered'],
            'delivery': delivery, 'nodes': len(nodes), 'frames': len(frames), 'shells': len(shells),
            'snapshotId': first['snapshotId'], 'capturedAtGameTick': first['capturedAtGameTick'],
            'designStateHash': first['designStateHash'], 'scope': 'supplied complete same-capture geodesic layer pages'}


def verify_geometry(radius, nodes, frames, shells):
    require(len(nodes) >= 4 and len(frames) >= 6 and len(shells) >= 4, 'insufficient_closed_mesh')
    require(type(radius) in (float, int) and math.isfinite(radius) and radius > 0, 'invalid_radius')
    positions = {}
    for node_id, node in nodes.items():
        p = node.get('position')
        require(isinstance(p, dict) and all(type(p.get(k)) in (int, float) and math.isfinite(p[k]) for k in ('x', 'y', 'z')),
                'invalid_node_position')
        vector = tuple(p[k] for k in ('x', 'y', 'z'))
        require(abs(norm(vector) - radius) <= max(.01, radius * 1e-6), 'node_off_layer')
        positions[node_id] = unit(vector)
    node_ids = list(nodes)
    for index, node_id in enumerate(node_ids):
        for other_id in node_ids[index + 1:]:
            require(norm(tuple(a - b for a, b in zip(positions[node_id], positions[other_id]))) > 1e-8, 'coincident_nodes')

    edges, by_pair = {}, {}
    for frame_id, frame in frames.items():
        a, b = frame.get('nodeAId'), frame.get('nodeBId')
        require(integer(a, 1) and integer(b, 1) and a in nodes and b in nodes and a != b and frame.get('euler') is False, 'unsupported_or_invalid_frame')
        require(EPS < angle(positions[a], positions[b]) < math.pi - EPS, 'invalid_frame_arc')
        key = tuple(sorted((a, b)))
        require(key not in by_pair, 'duplicate_frame_edge')
        by_pair[key] = frame_id
        edges[frame_id] = (a, b)

    incidence, links = defaultdict(list), defaultdict(lambda: defaultdict(set))
    face_normals, total_area = [], 0.0
    for shell in shells.values():
        ids, frame_ids = shell.get('nodeIds'), shell.get('frameIds')
        require(isinstance(ids, list) and isinstance(frame_ids, list) and len(ids) >= 3 and
                len(ids) == len(frame_ids) and len(set(ids)) == len(ids) and len(set(frame_ids)) == len(frame_ids) and
                all(integer(i, 1) and i in nodes for i in ids) and all(integer(i, 1) and i in frames for i in frame_ids), 'invalid_shell_boundary')
        boundary = [tuple(sorted((ids[i], ids[(i + 1) % len(ids)]))) for i in range(len(ids))]
        require(all(key in by_pair for key in boundary) and {by_pair[key] for key in boundary} == set(frame_ids),
                'shell_frame_mismatch')
        centre = unit(tuple(sum(positions[i][k] for i in ids) for k in range(3)))
        require(all(dot(centre, positions[i]) > EPS for i in ids), 'shell_not_within_hemisphere')
        signs = [dot(cross(positions[ids[i]], positions[ids[(i + 1) % len(ids)]]), centre) for i in range(len(ids))]
        require(all(x > EPS for x in signs) or all(x < -EPS for x in signs), 'nonconvex_or_degenerate_shell')
        if signs[0] < 0:
            ids = list(reversed(ids))
        normals = []
        for i, node_id in enumerate(ids):
            nxt, prev = ids[(i + 1) % len(ids)], ids[i - 1]
            normal = unit(cross(positions[node_id], positions[nxt]))
            require(all(dot(normal, positions[other]) > EPS for other in ids if other not in (node_id, nxt)),
                    'nonconvex_or_degenerate_shell')
            normals.append(normal)
            edge = tuple(sorted((node_id, nxt)))
            incidence[edge].append((node_id, nxt))
            links[node_id][prev].add(nxt)
            links[node_id][nxt].add(prev)
        face_normals.append(normals)
        total_area += sum(spherical_triangle_area(positions[ids[0]], positions[ids[i]], positions[ids[i + 1]])
                          for i in range(1, len(ids) - 1))

    require(set(incidence) == set(by_pair) and all(len(v) == 2 and v[0] == tuple(reversed(v[1])) for v in incidence.values()),
            'open_or_inconsistent_edge')
    require(len(nodes) - len(frames) + len(shells) == 2, 'euler_characteristic_not_sphere')
    adjacency = defaultdict(set)
    for a, b in edges.values():
        adjacency[a].add(b)
        adjacency[b].add(a)
    seen, queue = set(), deque([next(iter(nodes))])
    while queue:
        current = queue.popleft()
        if current not in seen:
            seen.add(current)
            queue.extend(adjacency[current] - seen)
    require(len(seen) == len(nodes), 'disconnected_mesh')
    for node_id in nodes:
        graph = links[node_id]
        require(graph and all(len(neighbours) == 2 for neighbours in graph.values()), 'nonmanifold_vertex')
        seen, queue = set(), deque([next(iter(graph))])
        while queue:
            current = queue.popleft()
            if current not in seen:
                seen.add(current)
                queue.extend(graph[current] - seen)
        require(len(seen) == len(graph), 'disconnected_vertex_link')

    # Bounding spheres on the unit sphere cheaply rule out most arc pairs.
    bounded = []
    for edge in edges.values():
        a, b = (positions[i] for i in edge)
        midpoint = unit(tuple(x + y for x, y in zip(a, b)))
        chord = norm(tuple(x - y for x, y in zip(midpoint, a)))
        bounded.append((edge, midpoint, chord))
    for index, (edge, midpoint, chord) in enumerate(bounded):
        for other, centre, other_chord in bounded[index + 1:]:
            if norm(tuple(x - y for x, y in zip(midpoint, centre))) <= chord + other_chord + 1e-8:
                require(not arc_intersects(edge, other, positions), 'crossing_or_overlapping_frames')
    require(abs(total_area - 4 * math.pi) <= AREA_TOLERANCE, 'spherical_area_not_complete')
    poles = ((0.0, 1.0, 0.0), (0.0, -1.0, 0.0))
    pole_covered = [any(all(dot(normal, pole) >= -1e-8 for normal in face) for face in face_normals) for pole in poles]
    require(all(pole_covered), 'polar_coverage_unproved')
    return {'geometryClosed': True, 'northPoleCovered': pole_covered[0], 'southPoleCovered': pole_covered[1],
            'steradians': total_area}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', nargs='+', type=Path)
    args = parser.parse_args()
    try:
        result = verify([json.loads(path.read_text(encoding='utf-8-sig')) for path in args.pages], report_open_geometry=True)
    except (ValueError, TypeError, KeyError, OSError, json.JSONDecodeError) as error:
        print(json.dumps({'geometryClosed': False, 'reason': str(error)}, ensure_ascii=False))
        raise SystemExit(1)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result['geometryClosed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
