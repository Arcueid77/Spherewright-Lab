"""Evidence checks for the newly saved 0.7 mature-world boundary."""


def _completed(action, kind):
    return (isinstance(action, dict) and action.get('terminal') is True and action.get('succeeded') is True
            and action.get('state') == 'completed' and action.get('actionKind') == kind
            and isinstance(action.get('actionId'), str) and bool(action['actionId'])
            and type(action.get('completedAtGameTick')) is int)


def _transfer(action, item, old, new, delta):
    return (_completed(action, 'transfer') and action.get('targetObjectId') == 164
            and action.get('targetItemId') == item and action.get('beforeTargetAmount') == old
            and action.get('afterTargetAmount') == new
            and sum(x.get('delta', 0) for x in action.get('itemDeltas', [])
                    if x.get('itemId') == item) == delta
            and all(x.get('itemId') == item or x.get('delta') == 0 for x in action.get('itemDeltas', []))
            and new - old == -delta)


def saved_primary_cut(cut, hydrogen, blue, red, research, saved, menu, close, backup, tick):
    """Require the original successful actions and the exact newer saved cut."""
    if not (_transfer(hydrogen, 1120, 600, 520, 80)
            and _transfer(blue, 6001, 0, 270, -270) and _transfer(red, 6002, 0, 238, -238)
            and _completed(research, 'select-research') and research.get('targetItemId') == 1523
            and _completed(saved, 'save') and _completed(menu, 'return-to-main-menu')):
        return False
    actions = [hydrogen, blue, red, research, saved, menu]
    if (len({x['actionId'] for x in actions}) != len(actions)
            or any(actions[i]['completedAtGameTick'] > actions[i + 1]['completedAtGameTick'] for i in range(len(actions) - 1))
            or saved['completedAtGameTick'] != tick or menu['completedAtGameTick'] != tick):
        return False
    queue = research.get('researchQueueReadback') or {}
    menu_readback = menu.get('mainMenuReturnReadback') or {}
    if not (queue.get('beforeQueue') == [] and queue.get('afterQueue') == [1523]
            and queue.get('currentTechId') == 1523 and queue.get('researchProgressPreserved') is True
            and queue.get('inventoryPreserved') is True
            and queue.get('capturedAtGameTick') == research['completedAtGameTick']
            and menu_readback.get('savedGameTick') == tick
            and all(menu_readback.get(key) is True for key in ('normalSaveConfirmed', 'completeSaveVerified',
                                                                'nativeEndRequested', 'mainMenuVerified'))
            and close.get('passed') is True and close.get('gameStopped') is True):
        return False
    session, player = cut.get('session') or {}, cut.get('player') or {}
    progression, storage = cut.get('progression') or {}, cut.get('storage') or {}
    buffers = storage.get('buffers') or []
    latest = backup.get('latest') or {}
    return (cut.get('noResume') is True and cut.get('noOldLoad') is True
            and session.get('gameLoaded') is True and session.get('ownedBySpherewright') is True
            and session.get('writesAllowed') is False and session.get('writeHealth') == 'quarantined'
            and bool(session.get('writeQuarantineActionId')) and session.get('gameTick') == tick
            and session.get('sessionId') == research.get('sessionId') == player.get('sessionId')
            and all(row.get('sessionId') == session.get('sessionId') for row in actions)
            and session.get('localPlanetId') == player.get('planetId') == storage.get('planetId')
            and 'native_paused_not_execution_ready' in (player.get('nativeLocalControlEnergy') or {}).get('blockers', [])
            and progression.get('techQueue') == [1523] and progression.get('currentTechId') == 1523
            and player.get('mechaResearchItemBuffer') == []
            and not any(x.get('itemId') in (6001, 6002, 6003, 6004, 6005) and x.get('count', 0) > 0
                        for x in player.get('inventory', []))
            and storage.get('objectId') == 164 and storage.get('connections') == []
            and {item: sum(x.get('count', 0) for x in buffers if x.get('itemId') == item)
                 for item in (1120, 6001, 6002)} == {1120: 520, 6001: 270, 6002: 238}
            and backup.get('complete') is True and backup.get('verified') is True
            and (latest.get('primary') or {}).get('gameTick') == tick
            and (latest.get('lastExit') or {}).get('gameTick') == tick)
