import copy
import unittest

from primary_save_policy import saved_primary_cut


def action(name, kind, tick, **extra):
    return dict(actionId=name, actionKind=kind, terminal=True, succeeded=True, state='completed',
                completedAtGameTick=tick, sessionId='owned', **extra)


def fixture():
    def transfer(name, item, before, after, delta, tick):
        return action(name, 'transfer', tick, targetObjectId=164, targetItemId=item,
                      beforeTargetAmount=before, afterTargetAmount=after, itemDeltas=[dict(itemId=item, delta=delta)])
    cut = dict(noResume=True, noOldLoad=True, session=dict(gameLoaded=True, ownedBySpherewright=True,
        writesAllowed=False, writeHealth='quarantined', writeQuarantineActionId='guard', gameTick=105,
        sessionId='owned', localPlanetId=402), player=dict(sessionId='owned', planetId=402,
        inventory=[dict(itemId=1120, count=84)], mechaResearchItemBuffer=[],
        nativeLocalControlEnergy=dict(blockers=['native_paused_not_execution_ready'])),
        progression=dict(techQueue=[1523], currentTechId=1523), storage=dict(objectId=164, planetId=402,
        connections=[], buffers=[dict(itemId=1120, count=520), dict(itemId=6001, count=270), dict(itemId=6002, count=238)]))
    hydrogen = transfer('hydrogen', 1120, 600, 520, 80, 100)
    blue = transfer('blue', 6001, 0, 270, -270, 101)
    red = transfer('red', 6002, 0, 238, -238, 102)
    research = action('research', 'select-research', 104, targetItemId=1523, researchQueueReadback=dict(
        beforeQueue=[], afterQueue=[1523], currentTechId=1523, researchProgressPreserved=True,
        inventoryPreserved=True, capturedAtGameTick=104))
    save = action('save', 'save', 105)
    menu = action('menu', 'return-to-main-menu', 105, mainMenuReturnReadback=dict(savedGameTick=105,
        normalSaveConfirmed=True, completeSaveVerified=True, nativeEndRequested=True, mainMenuVerified=True))
    close = dict(passed=True, gameStopped=True)
    backup = dict(complete=True, verified=True, latest=dict(primary=dict(gameTick=105), lastExit=dict(gameTick=105)))
    return [cut, hydrogen, blue, red, research, save, menu, close, backup, 105]


class PrimarySavePolicyTests(unittest.TestCase):
    def test_exact_original_receipts_and_complete_new_primary_are_required(self):
        values = fixture()
        self.assertTrue(saved_primary_cut(*values))
        mutations = [
            lambda x: x[1].update(afterTargetAmount=521),
            lambda x: x[2]['itemDeltas'][0].update(delta=-269),
            lambda x: x[3].update(actionId=x[2]['actionId']),
            lambda x: x[4]['researchQueueReadback'].update(inventoryPreserved=False),
            lambda x: x[0]['progression'].update(techQueue=[]),
            lambda x: x[0]['storage']['buffers'][1].update(count=269),
            lambda x: x[0]['session'].update(writesAllowed=True),
            lambda x: x[6]['mainMenuReturnReadback'].update(completeSaveVerified=False),
            lambda x: x[7].update(gameStopped=False),
            lambda x: x[8]['latest']['primary'].update(gameTick=104),
            lambda x: x[8]['latest']['lastExit'].update(gameTick=104),
        ]
        for mutate in mutations:
            changed = copy.deepcopy(values)
            mutate(changed)
            self.assertFalse(saved_primary_cut(*changed))


if __name__ == '__main__':
    unittest.main()
