"""Fail-closed evidence checks for the newer fixed LastExit continuation."""
import math


def isolated_research_storage(entity, player, item_id):
    """An in-range, unconnected single storage with no dispenser or mixed stock."""
    config = entity.get("storageConfiguration") or {}
    stack = entity.get("stack") or {}
    layers = stack.get("layers")
    buffers = entity.get("buffers")
    object_id = entity.get("objectId")
    if (type(object_id) is not int or object_id <= 0 or entity.get("objectKind") != "entity"
            or entity.get("componentKind") != "storage" or not entity.get("stateHash")
            or entity.get("sessionId") != player.get("sessionId") or entity.get("planetId") != player.get("planetId")
            or entity.get("connections") != [] or config.get("mode") != "default"
            or type(config.get("gridCount")) is not int or config["gridCount"] < 1
            or config.get("bannedGridCount") != 0
            or not isinstance(config.get("gridFilterItemIds"), list)
            or len(config["gridFilterItemIds"]) != config["gridCount"]
            or any(value != 0 for value in config["gridFilterItemIds"])
            or stack.get("state") != "observed" or stack.get("complete") is not True
            or stack.get("selectedObjectId") != object_id or stack.get("rootObjectId") != object_id
            or stack.get("topObjectId") != object_id or stack.get("attachments") != []
            or not isinstance(layers, list) or len(layers) != 1 or not isinstance(layers[0], dict)
            or layers[0].get("objectId") != object_id
            or layers[0].get("connections") != [] or not isinstance(buffers, list)
            or any(not isinstance(row, dict) or row.get("role") != "storage" or row.get("itemId") != item_id
                   or type(row.get("count")) is not int or row["count"] <= 0 for row in buffers)):
        return False
    pos, origin, reach = entity.get("position"), player.get("position"), player.get("buildArea")
    if not isinstance(pos, dict) or not isinstance(origin, dict) or type(reach) not in (int, float):
        return False
    coordinates = [point.get(axis) for point in (pos, origin) for axis in ("x", "y", "z")]
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in coordinates):
        return False
    return math.isfinite(reach) and reach > 0.5 and math.dist(coordinates[:3], coordinates[3:]) <= reach - 0.5


def latest_source_matches(primary, last_exit, previous_backup, current_backup, expected_tick):
    previous = previous_backup.get("latest") or {}
    latest = current_backup.get("latest") or {}
    identity = primary.get("nativeWorldIdentitySha256")
    return (previous_backup.get("complete") is True and previous_backup.get("verified") is True
            and current_backup.get("complete") is True and current_backup.get("verified") is True
            and isinstance(identity, str) and len(identity) == 64
            and identity == last_exit.get("nativeWorldIdentitySha256")
            and type(expected_tick) is int and expected_tick > 0
            and type(primary.get("gameTick")) is int and type(last_exit.get("gameTick")) is int
            and primary.get("gameTick") == (previous.get("primary") or {}).get("gameTick")
            and primary.get("sha256") == (previous.get("primary") or {}).get("sha256")
            and primary.get("gameTick") == (latest.get("primary") or {}).get("gameTick")
            and primary.get("sha256") == (latest.get("primary") or {}).get("sha256")
            and last_exit.get("gameTick") == expected_tick > primary.get("gameTick", expected_tick)
            and last_exit.get("gameTick") == (latest.get("lastExit") or {}).get("gameTick")
            and last_exit.get("sha256") == (latest.get("lastExit") or {}).get("sha256"))


def opened_latest(result, session, expected_tick):
    return (result.get("actionKind") == "resume-owned-game" and result.get("terminal") is True
            and result.get("succeeded") is True and result.get("state") == "completed"
            and isinstance(result.get("actionId"), str) and bool(result["actionId"])
            and session.get("gameLoaded") is True and session.get("ownedBySpherewright") is True
            and session.get("writesAllowed") is False and session.get("writeHealth") == "quarantined"
            and session.get("writeQuarantineActionId") == result["actionId"]
            and session.get("peacefulMode") == "confirmed_peaceful"
            and session.get("sandboxMode") == "confirmed_disabled"
            and session.get("gameTick") == expected_tick and type(session.get("localPlanetId")) is int
            and session["localPlanetId"] > 0 and bool(session.get("sessionId")))


def research_candidate(progression, maximum_per_matrix):
    """Choose one of two explicit peaceful goals; unknown data refuses."""
    if type(maximum_per_matrix) is not int or maximum_per_matrix <= 0:
        return None
    technologies = progression.get("technologies")
    queue = progression.get("techQueue")
    if (not isinstance(technologies, list) or not isinstance(queue, list) or not progression.get("selectionStateHash")
            or any(type(i) is not int or i <= 0 for i in queue) or len(set(queue)) != len(queue)
            or type(progression.get("currentTechId")) is not int
            or progression["currentTechId"] not in (0, queue[0] if queue else 0)):
        return None
    by_id = {t.get("techId"): t for t in technologies if isinstance(t, dict)}
    if len(by_id) != len(technologies) or any(type(i) is not int or i <= 0 for i in by_id):
        return None
    choices = ((1523, 1522, {6001, 6002, 6003, 6004, 6005}),
               (1507, 1506, {6001, 6002, 6003, 6004, 6005}))
    for tech_id, required_prerequisite, required_items in choices:
        tech = by_id.get(tech_id)
        if not isinstance(tech, dict) or tech.get("unlocked") is not False or tech.get("isQueued") is not False or tech_id in queue:
            continue
        prerequisites = tech.get("prerequisiteTechIds")
        if not isinstance(prerequisites, list) or required_prerequisite not in prerequisites or not all(
                type(p) is int and p in by_id and by_id[p].get("unlocked") is True for p in prerequisites):
            continue
        requirements = tech.get("itemRequirements")
        if not isinstance(requirements, list) or not requirements:
            continue
        budgets = {}
        for row in requirements:
            if not isinstance(row, dict):
                break
            item, count = row.get("itemId"), row.get("requiredItemCount")
            if (row.get("isMatrix") is not True or type(row.get("pointsPerHash")) is not int or row["pointsPerHash"] <= 0
                    or type(item) is not int or item not in required_items
                    or type(count) is not int or not 0 < count <= maximum_per_matrix or item in budgets):
                break
            budgets[item] = count
        if set(budgets) == required_items and len(budgets) == len(requirements):
            return tech_id, budgets
    return None
