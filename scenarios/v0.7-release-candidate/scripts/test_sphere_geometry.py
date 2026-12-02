import copy
import math
import unittest

from verify_sphere_geometry import verify


def tetrahedron_pages():
    radius = 8000.0
    scale = radius / math.sqrt(3)
    vectors = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))
    nodes = [{'nodeId': i + 1, 'position': dict(zip(('x', 'y', 'z'), (scale * x for x in vector))),
              'structurePoints': 10, 'maximumStructurePoints': 10} for i, vector in enumerate(vectors)]
    pairs = ((1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4))
    frames = [{'frameId': i + 1, 'nodeAId': a, 'nodeBId': b, 'euler': False,
               'structurePointsA': 4, 'structurePointsB': 6, 'maximumStructurePoints': 10}
              for i, (a, b) in enumerate(pairs)]
    edge_ids = {tuple(sorted(pair)): i + 1 for i, pair in enumerate(pairs)}
    faces = ((1, 2, 3), (1, 4, 2), (1, 3, 4), (2, 4, 3))
    shells = []
    for i, face in enumerate(faces):
        shells.append({'shellId': i + 1, 'nodeIds': list(face),
                       'frameIds': [edge_ids[tuple(sorted((face[j], face[(j + 1) % len(face)])))] for j in range(len(face))],
                       'cellPoints': 20, 'maximumCellPoints': 20})
    common = {'snapshotId': 'synthetic', 'sessionId': 'synthetic', 'planetId': 1, 'starId': 1, 'layerId': 1,
              'capturedAtGameTick': 123, 'orbitRadius': radius, 'orbitRotation': {'x': 0, 'y': 0, 'z': 0, 'w': 1},
              'designStateHash': 'sha256:' + 'a' * 64, 'completeNativeCapture': True, 'pageCount': 3,
              'totalNodes': len(nodes), 'totalFrames': len(frames), 'totalShells': len(shells)}
    return [dict(common, pageIndex=0, nodes=nodes, frames=[], shells=[]),
            dict(common, pageIndex=1, nodes=[], frames=frames, shells=[]),
            dict(common, pageIndex=2, nodes=[], frames=[], shells=shells)]


def subdivided_octahedron_pages():
    vertices = [(1., 0., 0.), (-1., 0., 0.), (0., 1., 0.), (0., -1., 0.), (0., 0., 1.), (0., 0., -1.)]
    faces = [(x, y, z) for x in (0, 1) for y in (2, 3) for z in (4, 5)]
    for _ in range(2):
        midpoints = {}

        def midpoint(a, b):
            key = tuple(sorted((a, b)))
            if key not in midpoints:
                vector = tuple(vertices[a][i] + vertices[b][i] for i in range(3))
                size = math.sqrt(sum(v * v for v in vector))
                midpoints[key] = len(vertices)
                vertices.append(tuple(v / size for v in vector))
            return midpoints[key]

        updated = []
        for a, b, c in faces:
            ab, bc, ca = midpoint(a, b), midpoint(b, c), midpoint(c, a)
            updated.extend(((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)))
        faces = updated
    nodes = [{'nodeId': i + 1, 'position': dict(zip(('x', 'y', 'z'), (8000 * x for x in vector))),
              'structurePoints': 1, 'maximumStructurePoints': 1} for i, vector in enumerate(vertices)]
    pairs = sorted({tuple(sorted((face[i] + 1, face[(i + 1) % 3] + 1))) for face in faces for i in range(3)})
    edge_ids = {pair: i + 1 for i, pair in enumerate(pairs)}
    frames = [{'frameId': i + 1, 'nodeAId': a, 'nodeBId': b, 'euler': False,
               'structurePointsA': 1, 'structurePointsB': 0, 'maximumStructurePoints': 1}
              for i, (a, b) in enumerate(pairs)]
    shells = [{'shellId': i + 1, 'nodeIds': [v + 1 for v in face],
               'frameIds': [edge_ids[tuple(sorted((face[j] + 1, face[(j + 1) % 3] + 1)))] for j in range(3)],
               'cellPoints': 1, 'maximumCellPoints': 1} for i, face in enumerate(faces)]
    common = tetrahedron_pages()[0]
    common = {k: v for k, v in common.items() if k not in ('nodes', 'frames', 'shells', 'pageIndex')}
    common.update(totalNodes=len(nodes), totalFrames=len(frames), totalShells=len(shells))
    stream = [('nodes', x) for x in nodes] + [('frames', x) for x in frames] + [('shells', x) for x in shells]
    common['pageCount'] = math.ceil(len(stream) / 100)
    pages = [dict(common, pageIndex=i, nodes=[], frames=[], shells=[]) for i in range(common['pageCount'])]
    for i, (kind, value) in enumerate(stream):
        pages[i // 100][kind].append(value)
    return pages


class SphereGeometryTests(unittest.TestCase):
    def test_closed_delivered_geodesic_sphere(self):
        result = verify(tetrahedron_pages())
        self.assertTrue(result['geometryClosed'])
        self.assertTrue(result['delivered'])
        self.assertTrue(result['northPoleCovered'] and result['southPoleCovered'])
        self.assertAlmostEqual(result['steradians'], 4 * math.pi)

    def test_subdivided_sphere_across_realistic_page_boundaries(self):
        pages = subdivided_octahedron_pages()
        self.assertGreater(len(pages), 3)
        result = verify(list(reversed(pages)))
        self.assertEqual((result['nodes'], result['frames'], result['shells']), (66, 192, 128))
        self.assertTrue(result['geometryClosed'] and result['delivered'])
        pages[-1]['shells'].pop()
        for page in pages:
            page['totalShells'] -= 1
        with self.assertRaisesRegex(ValueError, 'open_or_inconsistent_edge'):
            verify(pages)

    def test_incomplete_delivery_is_not_geometry_failure(self):
        pages = tetrahedron_pages()
        pages[2]['shells'][0]['cellPoints'] = 19
        result = verify(pages)
        self.assertTrue(result['geometryClosed'])
        self.assertFalse(result['delivered'])

    def test_missing_face_is_not_a_closed_sphere(self):
        pages = tetrahedron_pages()
        pages[2]['shells'].pop()
        for page in pages:
            page['totalShells'] = 3
        with self.assertRaisesRegex(ValueError, 'insufficient_closed_mesh|open_or_inconsistent_edge'):
            verify(pages)

    def test_open_mesh_retains_delivery_of_deduplicated_objects(self):
        pages = tetrahedron_pages()
        pages[2]['shells'].pop()
        for page in pages:
            page['totalShells'] = 3
        pages[0]['nodes'][0]['structurePoints'] = 9
        pages[1]['nodes'].append(copy.deepcopy(pages[0]['nodes'][0]))
        pages[1]['frames'][1]['structurePointsB'] = 4
        pages[2]['shells'][2]['cellPoints'] = 17

        result = verify(pages, report_open_geometry=True)

        self.assertFalse(result['geometryClosed'])
        self.assertFalse(result['delivered'])
        self.assertEqual(result['delivery'], {
            'structurePoints': {'delivered': 97, 'required': 100, 'pendingNodeIds': [1], 'pendingFrameIds': [2]},
            'cellPoints': {'delivered': 57, 'required': 60, 'pendingShellIds': [3]},
            'allCapturedObjectsDelivered': False,
        })

    def test_mixed_ticks_and_missing_pages_fail(self):
        pages = tetrahedron_pages()
        pages[1]['capturedAtGameTick'] += 1
        with self.assertRaisesRegex(ValueError, 'mixed_or_incomplete_capture'):
            verify(pages)
        with self.assertRaisesRegex(ValueError, 'missing_or_duplicate_page'):
            verify(tetrahedron_pages()[:2])

    def test_identical_duplicate_objects_are_deduplicated_but_conflicts_fail(self):
        pages = tetrahedron_pages()
        pages[1]['nodes'].append(copy.deepcopy(pages[0]['nodes'][0]))
        self.assertTrue(verify(pages)['geometryClosed'])
        pages[1]['nodes'][0]['structurePoints'] = 9
        with self.assertRaisesRegex(ValueError, 'conflicting_duplicate_object'):
            verify(pages)

    def test_curved_euler_frame_is_not_assumed_geodesic(self):
        pages = tetrahedron_pages()
        pages[1]['frames'][0]['euler'] = True
        with self.assertRaisesRegex(ValueError, 'unsupported_or_invalid_frame'):
            verify(pages)

    def test_degenerate_face_and_reused_edge_fail(self):
        pages = tetrahedron_pages()
        pages[0]['nodes'][1]['position'] = copy.deepcopy(pages[0]['nodes'][0]['position'])
        with self.assertRaisesRegex(ValueError, 'coincident_nodes'):
            verify(pages)
        pages = tetrahedron_pages()
        pages[2]['shells'][1]['nodeIds'] = copy.deepcopy(pages[2]['shells'][0]['nodeIds'])
        pages[2]['shells'][1]['frameIds'] = copy.deepcopy(pages[2]['shells'][0]['frameIds'])
        with self.assertRaises(ValueError):
            verify(pages)


if __name__ == '__main__':
    unittest.main()
