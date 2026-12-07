import random

from hashi_core import Island

DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))
MAX_SPACING = 3
MAX_ATTEMPTS = 500
EXTRA_BRIDGE_CHANCE = 0.4


def generate_puzzle(grid_size, island_count, rng=None):
    rng = rng or random.Random()

    for _ in range(MAX_ATTEMPTS):
        layout = _try_layout(grid_size, island_count, rng)

        if layout is not None:
            positions, links = layout
            requirements = [0] * len(positions)

            for (first, second), count in links.items():
                requirements[first] += count
                requirements[second] += count

            return [
                Island(index + 1, row, col, requirements[index])
                for index, (row, col) in enumerate(positions)
            ]

    raise ValueError("Could not generate a puzzle for this grid size.")


def _try_layout(grid_size, island_count, rng):
    def inside(cell):
        return 0 <= cell[0] < grid_size and 0 <= cell[1] < grid_size

    start = (rng.randrange(grid_size), rng.randrange(grid_size))
    positions = [start]
    index_of = {start: 0}
    occupied = {start}
    links = {}

    for _ in range(island_count * 40):
        if len(positions) == island_count:
            break

        origin = rng.choice(positions)
        dr, dc = rng.choice(DIRECTIONS)
        spacing = rng.randint(1, MAX_SPACING)
        path = [
            (origin[0] + dr * step, origin[1] + dc * step)
            for step in range(1, spacing + 1)
        ]

        if not all(inside(cell) and cell not in occupied for cell in path):
            continue

        index_of[path[-1]] = len(positions)
        positions.append(path[-1])
        occupied.update(path)
        links[(index_of[origin], index_of[path[-1]])] = rng.randint(1, 2)

    if len(positions) < island_count:
        return None

    for origin in list(positions):
        for dr, dc in DIRECTIONS[:2]:
            cell = (origin[0] + dr, origin[1] + dc)
            between = []

            while inside(cell) and cell not in occupied:
                between.append(cell)
                cell = (cell[0] + dr, cell[1] + dc)

            if cell not in index_of:
                continue

            link = tuple(sorted((index_of[origin], index_of[cell])))

            if link not in links and rng.random() < EXTRA_BRIDGE_CHANCE:
                links[link] = rng.randint(1, 2)
                occupied.update(between)

    return positions, links
