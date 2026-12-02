from collections import deque
from dataclasses import dataclass
from itertools import combinations


@dataclass
class Island:
    id: int
    row: int
    col: int
    required: int


@dataclass
class Bridge:
    island1: Island
    island2: Island
    count: int = 0

    def is_horizontal(self):
        return self.island1.row == self.island2.row

    def is_vertical(self):
        return self.island1.col == self.island2.col

    def key(self):
        return frozenset((self.island1.id, self.island2.id))


class HashiBoard:
    def __init__(self, grid_size, islands):
        if isinstance(grid_size, int):
            grid_size = (grid_size, grid_size)

        self.rows, self.cols = grid_size
        self.islands = list(islands)

        self._validate_islands()
        self.possible_bridges = self._find_possible_bridges()

    def _validate_islands(self):
        if self.rows <= 0 or self.cols <= 0:
            raise ValueError("Grid dimensions must be positive.")

        ids = [island.id for island in self.islands]
        if len(ids) != len(set(ids)):
            raise ValueError("Island IDs must be unique.")

        positions = [(island.row, island.col) for island in self.islands]
        if len(positions) != len(set(positions)):
            raise ValueError("Two islands cannot occupy the same position.")

        for island in self.islands:
            if not (0 <= island.row < self.rows and 0 <= island.col < self.cols):
                raise ValueError(f"Island {island.id} is outside the grid.")

            if not isinstance(island.required, int) or not 1 <= island.required <= 8:
                raise ValueError(
                    "Island requirements must be integers between 1 and 8."
                )

    def _find_possible_bridges(self):
        bridges = []

        for island in self.islands:
            to_the_right = [
                other for other in self.islands
                if other.row == island.row and other.col > island.col
            ]
            below = [
                other for other in self.islands
                if other.col == island.col and other.row > island.row
            ]

            if to_the_right:
                nearest = min(to_the_right, key=lambda other: other.col)
                bridges.append(Bridge(island, nearest))

            if below:
                nearest = min(below, key=lambda other: other.row)
                bridges.append(Bridge(island, nearest))

        return bridges

    def bridges_from_chromosome(self, chromosome):
        if len(chromosome) != len(self.possible_bridges):
            raise ValueError("Invalid chromosome length.")

        bridges = []

        for template, count in zip(self.possible_bridges, chromosome):
            if count not in (0, 1, 2):
                raise ValueError("Genes must be 0, 1, or 2.")

            if count > 0:
                bridges.append(Bridge(template.island1, template.island2, count))

        return bridges

    def degrees(self, bridges):
        result = {island.id: 0 for island in self.islands}

        for bridge in bridges:
            result[bridge.island1.id] += bridge.count
            result[bridge.island2.id] += bridge.count

        return result

    @staticmethod
    def check_intersection(first, second):
        if first.count <= 0 or second.count <= 0:
            return False

        if first.is_horizontal() and second.is_vertical():
            horizontal, vertical = first, second
        elif first.is_vertical() and second.is_horizontal():
            horizontal, vertical = second, first
        else:
            return False

        row = horizontal.island1.row
        left = min(horizontal.island1.col, horizontal.island2.col)
        right = max(horizontal.island1.col, horizontal.island2.col)

        col = vertical.island1.col
        top = min(vertical.island1.row, vertical.island2.row)
        bottom = max(vertical.island1.row, vertical.island2.row)

        return left < col < right and top < row < bottom

    def count_crossings(self, bridges):
        return sum(
            1 for first, second in combinations(bridges, 2)
            if self.check_intersection(first, second)
        )

    def count_components(self, bridges):
        adjacency = {island.id: [] for island in self.islands}

        for bridge in bridges:
            if bridge.count > 0:
                adjacency[bridge.island1.id].append(bridge.island2.id)
                adjacency[bridge.island2.id].append(bridge.island1.id)

        visited = set()
        components = 0

        for island in self.islands:
            if island.id in visited:
                continue

            components += 1
            visited.add(island.id)
            queue = deque([island.id])

            while queue:
                for neighbor in adjacency[queue.popleft()]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)

        return components

    def is_fully_connected(self, bridges):
        return self.count_components(bridges) == 1
