"""Construct an offline candidate mesh around an explicitly supplied triangular Native layer.

New negative IDs are local planning references, not Native object IDs. The
synthetic pages are solely for an offline geometry check: they are never a
Native capture, construction approval, cost quote, or acceptance evidence.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from verify_sphere_geometry import cross, dot, verify


FRAME_CLEARANCE_SQUARED = .0027562499


def unit(p):
    length = math.sqrt(sum(v*v for v in p))
    if not math.isfinite(length) or length <= 0: raise ValueError('invalid_direction')
    return tuple(v / length for v in p)


def chord2(a, b): return sum((x-y)**2 for x, y in zip(a, b))


def point_segment2(p, a, b):
    delta = tuple(y-x for x, y in zip(a, b)); size = sum(v*v for v in delta)
    if size == 0: return chord2(p, a)
    t = max(0, min(1, sum((x-y)*d for x, y, d in zip(p, a, delta)) / size))
    return sum((x-(y+t*d))**2 for x, y, d in zip(p, a, delta))


def point_arc2(point, start, end):
    normal = unit(cross(start, end))
    projection = tuple(p - dot(point, normal)*n for p, n in zip(point, normal))
    if dot(projection, projection) > 1e-18:
        foot = unit(projection)
        if dot(cross(start, foot), normal) >= 0 and dot(cross(foot, end), normal) >= 0:
            return chord2(point, foot)
    return min(chord2(point, start), chord2(point, end))


def build(layer):
    nodes = layer.get('nodes') or []; frames = layer.get('frames') or []; shells = layer.get('shells') or []
    if len(nodes) != 3 or len(frames) != 3 or len(shells) != 1:
        raise ValueError('exact_existing_triangle_required')
    originals = {n.get('nodeId'): n for n in nodes}
    if set(originals) != {1, 2, 3} or set(shells[0].get('nodeIds') or []) != {1, 2, 3}:
        raise ValueError('exact_existing_triangle_required')
    pairs = {tuple(sorted((f.get('nodeAId'), f.get('nodeBId')))): f for f in frames}
    if set(pairs) != {(1, 2), (1, 3), (2, 3)} or any(f.get('euler') is not False for f in frames):
        raise ValueError('exact_geodesic_triangle_required')
    frame_ids = [f.get('frameId') for f in frames]
    if (any(type(i) is not int or i <= 0 for i in frame_ids) or len(set(frame_ids)) != 3
            or set(shells[0].get('frameIds') or []) != set(frame_ids)
            or type(shells[0].get('shellId')) is not int or shells[0]['shellId'] <= 0):
        raise ValueError('exact_triangle_frame_identity_required')
    radius = layer.get('orbitRadius')
    if type(radius) not in (int, float) or not math.isfinite(radius) or radius <= 0:
        raise ValueError('layer_radius_invalid')
    rotation = layer.get('orbitRotation') or {}
    if (any(type(rotation.get(k)) not in (int,float) or not math.isfinite(rotation[k]) for k in 'xyzw')
            or any(abs(rotation[k]) > 1e-6 for k in 'xyz') or abs(abs(rotation['w'])-1) > 1e-6):
        raise ValueError('identity_layer_rotation_required_for_polar_plan')
    xyz = {i: tuple(originals[i]['position'][k] for k in 'xyz') for i in originals}
    if any(abs(math.sqrt(sum(v*v for v in p)) - radius) > max(.01, radius*1e-6) for p in xyz.values()):
        raise ValueError('original_nodes_off_layer')
    directions = {i: unit(p) for i, p in xyz.items()}; origin = math.atan2(directions[1][2], directions[1][0])
    def lat(p): return math.degrees(math.asin(max(-1, min(1, p[1]))))
    def lon(p): return math.degrees((math.atan2(p[2], p[0]) - origin) % (2*math.pi))
    if not (abs(lat(directions[1])) < .05 and abs(lat(directions[2])) < .05
            and 0 < lon(directions[2]) < 30 and 0 < lon(directions[3]) < 30 and 0 < lat(directions[3]) < 30):
        raise ValueError('existing_triangle_outside_supported_grid_cell')

    virtual = -1; ring = {}; new_nodes = []
    for latitude in (-60, -30, 0, 30, 60):
        for longitude in range(12):
            if latitude == 0 and longitude == 0:
                ring[(latitude, longitude)] = 1; continue
            # The north seam next to the preserved triangle needs a small
            # longitude shift to clear original node 3 on the shorter arc.
            longitude_degrees = longitude * 30 - (.495 if (latitude, longitude) == (30, 0) else 0.)
            latr = math.radians(latitude); lonr = origin + math.radians(longitude_degrees)
            vector = (math.cos(latr)*math.cos(lonr), math.sin(latr), math.cos(latr)*math.sin(lonr))
            directions[virtual] = vector; ring[(latitude, longitude)] = virtual
            new_nodes.append(dict(localId=virtual, latitudeDegrees=latitude,
                                  position=dict(zip('xyz', (radius*x for x in vector)))))
            virtual -= 1
    # The original small triangle sits near one corner of a 30-degree cell.
    # Split its two long diagonals, so every added Native frame stays within
    # the real brush's chord-length limit rather than spanning a whole cell.
    upper_mid = virtual; directions[upper_mid] = unit(tuple(a+b for a,b in zip(directions[3],directions[ring[(30,1)]])))
    new_nodes.append(dict(localId=upper_mid, latitudeDegrees=lat(directions[upper_mid]),
                          position=dict(zip('xyz',(radius*x for x in directions[upper_mid]))))); virtual -= 1
    lower_mid = virtual; directions[lower_mid] = unit(tuple(a+b for a,b in zip(directions[2],directions[ring[(-30,1)]])))
    new_nodes.append(dict(localId=lower_mid, latitudeDegrees=lat(directions[lower_mid]),
                          position=dict(zip('xyz',(radius*x for x in directions[lower_mid]))))); virtual -= 1
    lower_left = virtual; directions[lower_left] = unit(tuple(a+b for a,b in zip(directions[2],directions[ring[(-30,0)]])))
    new_nodes.append(dict(localId=lower_left, latitudeDegrees=lat(directions[lower_left]),
                          position=dict(zip('xyz',(radius*x for x in directions[lower_left]))))); virtual -= 1
    south = virtual; directions[south] = (0., -1., 0.); virtual -= 1
    north = virtual; directions[north] = (0., 1., 0.)
    new_nodes += [dict(localId=south, latitudeDegrees=-90, position=dict(x=0., y=-radius, z=0.)),
                  dict(localId=north, latitudeDegrees=90, position=dict(x=0., y=radius, z=0.))]

    faces = []
    for lower, upper in ((-60, -30), (-30, 0), (0, 30), (30, 60)):
        for j in range(12):
            nxt = (j+1) % 12
            a, b, c, d = ring[(lower, j)], ring[(lower, nxt)], ring[(upper, nxt)], ring[(upper, j)]
            if j == 0 and (lower, upper) == (-30, 0):
                faces += [[d, 2, lower_left], [d, lower_left, a], [2, c, lower_mid], [c, b, lower_mid],
                          [2, lower_mid, lower_left], [lower_mid, a, lower_left], [lower_mid, b, a]]
            elif j == 0 and (lower, upper) == (0, 30):
                faces += [[1, 2, 3], [2, b, 3], [b, c, upper_mid], [b, upper_mid, 3],
                          [c, d, upper_mid], [d, 3, upper_mid], [d, 1, 3]]
            else:
                faces.append([a, b, c, d])
    for j in range(12):
        nxt = (j+1) % 12
        faces += [[south, ring[(-60, nxt)], ring[(-60, j)]],
                  [north, ring[(60, j)], ring[(60, nxt)]]]
    edges = {tuple(sorted((face[i], face[(i+1) % len(face)]))) for face in faces for i in range(len(face))}
    if not set(pairs).issubset(edges) or [1, 2, 3] not in faces:
        raise ValueError('original_triangle_not_preserved')
    if len(directions) > 256 or len(edges) > 512 or len(faces) > 128:
        raise ValueError('current_native_observation_capacity_exceeded')
    all_ids = list(directions)
    min_node_chord2 = min(chord2(directions[a], directions[b]) for i,a in enumerate(all_ids) for b in all_ids[i+1:])
    max_edge_chord, max_edge = max((math.sqrt(chord2(directions[a], directions[b])), (a,b)) for a,b in edges)
    max_face_centre_chord2 = max(max(chord2(unit(tuple(sum(directions[i][k] for i in face) for k in range(3))),
                                               directions[i]) for i in face) for face in faces)
    if min_node_chord2 < .0051122503 or max_edge_chord > .518 or max_face_centre_chord2 > .26832402*.6:
        raise ValueError(f'offline_native_geometry_bound_failed:node2={min_node_chord2:.8f},'
                         f'edge={max_edge_chord:.8f}:{max_edge},face2={max_face_centre_chord2:.8f}')
    min_node_arc_clearance2 = min(
        point_arc2(p, directions[a], directions[b])
        for a, b in edges for i, p in directions.items() if i not in (a, b))
    if min_node_arc_clearance2 < FRAME_CLEARANCE_SQUARED:
        raise ValueError('offline_node_frame_clearance_failed')
    ordered_edges = sorted(edges)
    for index, (a,b) in enumerate(ordered_edges):
        for c,d in ordered_edges[index+1:]:
            if (a,b) in pairs and (c,d) in pairs: continue  # preserve already-built original frames
            shared = {a,b} & {c,d}
            if (any(point_segment2(directions[i],directions[c],directions[d]) < .0027562499 for i in (a,b) if i not in shared)
                    or any(point_segment2(directions[i],directions[a],directions[b]) < .0027562499 for i in (c,d) if i not in shared)):
                raise ValueError(f'offline_frame_clearance_failed:{(a,b)}:{(c,d)}')
    return dict(scope='offline geometric candidate only; no Native preview, cost, construction or acceptance',
        preconditions=['Native stress latitude must reach 90 degrees before the polar nodes',
                       'Fresh Native design and per-step previews must validate the exact current layer and costs',
                       'Negative IDs are local references, not Native construction identities'],
        layerId=layer.get('layerId'), orbitRadius=radius, originalNodeIds=[1,2,3],
        originalFrameIds=sorted(f['frameId'] for f in frames), originalShellId=shells[0]['shellId'],
        newNodes=new_nodes, edges=[list(x) for x in sorted(edges)], faces=faces,
        limits=dict(maxEdgeChord=max_edge_chord, maxFaceCentreChordSquared=max_face_centre_chord2,
                    minNodeChordSquared=min_node_chord2,
                    minNodeArcClearanceSquared=min_node_arc_clearance2))


def synthetic_pages(plan):
    radius=plan['orbitRadius']; mapping={i:i for i in (1,2,3)}
    for node in plan['newNodes']: mapping[node['localId']]=1000-node['localId']
    positions={node['localId']:node['position'] for node in plan['newNodes']}
    # Actual original positions are provided separately to avoid inventing them.
    positions.update(plan['_originalPositions'])
    nodes=[dict(nodeId=mapping[i], position=p, structurePoints=0, maximumStructurePoints=1) for i,p in positions.items()]
    pairs={tuple(edge): 2000+j for j,edge in enumerate(plan['edges'])}
    frames=[dict(frameId=pairs[tuple(edge)], nodeAId=mapping[edge[0]], nodeBId=mapping[edge[1]], euler=False,
                 structurePointsA=0, structurePointsB=0, maximumStructurePoints=1) for edge in plan['edges']]
    shells=[]
    for i,face in enumerate(plan['faces']):
        shell_frames=[pairs[tuple(sorted((face[j],face[(j+1)%len(face)])))] for j in range(len(face))]
        shells.append(dict(shellId=3000+i, nodeIds=[mapping[v] for v in face], frameIds=shell_frames,
                           cellPoints=0, maximumCellPoints=1))
    stream=[('nodes',x) for x in nodes]+[('frames',x) for x in frames]+[('shells',x) for x in shells]
    count=math.ceil(len(stream)/100)
    common=dict(snapshotId='SYNTHETIC-NOT-NATIVE',sessionId='synthetic',planetId=1,starId=1,layerId=1,
        capturedAtGameTick=0,orbitRadius=radius,orbitRotation=dict(x=0,y=0,z=0,w=1),
        designStateHash='sha256:'+'0'*64,completeNativeCapture=True,pageCount=count,
        totalNodes=len(nodes),totalFrames=len(frames),totalShells=len(shells))
    pages=[dict(common,pageIndex=i,nodes=[],frames=[],shells=[]) for i in range(count)]
    for i,(kind,value) in enumerate(stream): pages[i//100][kind].append(value)
    return pages


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--capture',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
    snapshot=json.loads(args.capture.read_text(encoding='utf-8-sig'))
    layers=snapshot.get('layers') or []
    if len(layers)!=1: raise ValueError('one_explicit_layer_capture_required')
    layer=layers[0];plan=build(layer);plan['_originalPositions']={n['nodeId']:n['position'] for n in layer['nodes']}
    check=verify(synthetic_pages(plan));plan.pop('_originalPositions')
    plan['offlineSyntheticGeometryCheck']={k:check[k] for k in ('geometryClosed','delivered','northPoleCovered','southPoleCovered','steradians','nodes','frames','shells')}
    if args.output.exists(): raise FileExistsError('candidate_output_already_exists')
    with args.output.open('x',encoding='utf-8',newline='\n') as output:json.dump(plan,output,ensure_ascii=False,indent=2);output.write('\n')
    print(json.dumps({'scope':plan['scope'],**plan['offlineSyntheticGeometryCheck'],'limits':plan['limits']},ensure_ascii=False))


if __name__ == '__main__': main()
