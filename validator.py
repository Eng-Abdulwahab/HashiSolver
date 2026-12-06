def validate_puzzle(board):
    if not board.islands:
        return False, ["The board has no islands."]

    errors = []

    if sum(island.required for island in board.islands) % 2 != 0:
        errors.append("The sum of island requirements must be even.")

    capacity = {island.id: 0 for island in board.islands}

    for bridge in board.possible_bridges:
        capacity[bridge.island1.id] += 2
        capacity[bridge.island2.id] += 2

    for island in board.islands:
        if island.required > capacity[island.id]:
            errors.append(
                f"Island {island.id} needs {island.required}, "
                f"but can have at most {capacity[island.id]}."
            )

    return not errors, errors


def validate_solution(board, bridges):
    errors = []
    possible = {bridge.key() for bridge in board.possible_bridges}
    seen = set()
    active = []

    for bridge in bridges:
        key = bridge.key()

        if bridge.count not in (1, 2):
            errors.append("Bridge count must be 1 or 2.")
        elif key in seen:
            errors.append("Duplicate bridge.")
        elif key not in possible:
            errors.append("Illegal bridge connection.")
        else:
            seen.add(key)
            active.append(bridge)

    degrees = board.degrees(active)

    for island in board.islands:
        if degrees[island.id] != island.required:
            errors.append(
                f"Island {island.id}: expected {island.required}, "
                f"got {degrees[island.id]}."
            )

    if board.count_crossings(active) > 0:
        errors.append("Two or more bridges intersect.")

    if not board.is_fully_connected(active):
        errors.append("The network is disconnected.")

    return not errors, errors
