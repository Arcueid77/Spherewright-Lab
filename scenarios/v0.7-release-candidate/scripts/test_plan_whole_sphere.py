import copy
import unittest

from plan_whole_sphere import FRAME_CLEARANCE_SQUARED, build, synthetic_pages
from verify_sphere_geometry import verify


def triangle():
    points = ((8000, 0, 0), (7956.25, 0, 835.5), (7956.125, 725.25, 417.25))
    return dict(layerId=1, orbitRadius=8000, orbitRotation=dict(x=0, y=0, z=0, w=1),
        nodes=[dict(nodeId=i+1, position=dict(zip('xyz', p))) for i,p in enumerate(points)],
        frames=[dict(frameId=i+1, nodeAId=a, nodeBId=b, euler=False)
                for i,(a,b) in enumerate(((1,2),(2,3),(3,1)))],
        shells=[dict(shellId=1, nodeIds=[1,2,3], frameIds=[1,2,3])])


class WholeSpherePlannerTests(unittest.TestCase):
    def test_candidate_keeps_original_triangle_and_closes_both_poles_offline(self):
        layer=triangle(); plan=build(layer)
        self.assertIn([1,2,3], plan['faces']); self.assertEqual([1,2,3], plan['originalFrameIds'])
        self.assertTrue(all(n['localId'] < 0 for n in plan['newNodes']))
        self.assertLessEqual(plan['limits']['maxEdgeChord'], .518)
        self.assertGreater(plan['limits']['minNodeArcClearanceSquared'], FRAME_CLEARANCE_SQUARED)
        self.assertLessEqual(plan['limits']['maxFaceCentreChordSquared'], .26832402*.6)
        plan['_originalPositions']={n['nodeId']:n['position'] for n in layer['nodes']}
        result=verify(synthetic_pages(plan))
        self.assertTrue(result['geometryClosed']); self.assertFalse(result['delivered'])
        self.assertTrue(result['northPoleCovered'] and result['southPoleCovered'])
        self.assertEqual((67,149,84),(result['nodes'],result['frames'],result['shells']))
        self.assertIn('no Native preview',plan['scope'])

    def test_wrong_baseline_or_rotated_layer_is_not_silently_reinterpreted(self):
        for change, reason in (
            (lambda x:x['frames'][0].update(euler=True),'geodesic_triangle'),
            (lambda x:x['shells'][0].update(frameIds=[1,2,9]),'frame_identity'),
            (lambda x:x['nodes'].append(copy.deepcopy(x['nodes'][0])),'existing_triangle'),
            (lambda x:x['orbitRotation'].update(y=.2),'identity_layer_rotation'),
            (lambda x:x['nodes'][2]['position'].update(y=-725.25),'supported_grid_cell'),
        ):
            with self.subTest(reason=reason):
                layer=triangle();change(layer)
                with self.assertRaisesRegex(ValueError,reason):build(layer)


if __name__ == '__main__': unittest.main()
