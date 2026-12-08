from hashi_core import Bridge
from solver_base import BaseSolver
from validator import validate_solution


class BacktrackingSolver(BaseSolver):
    metric_label = "Nodes visited"

    def __init__(self, board):
        super().__init__(board)
        self.nodes_visited = 0
        self.bridges = []
        self.required = {island.id: island.required for island in board.islands}
        self.degrees = {}
        self.remaining = {}

    @property
    def search_effort(self):
        return self.nodes_visited

    def solve(self):
        self.nodes_visited = 0

        if not self._begin():
            return []

        self.bridges = [
            Bridge(template.island1, template.island2)
            for template in self.board.possible_bridges
        ]
        self.degrees = {island.id: 0 for island in self.board.islands}
        self.remaining = {island.id: 0 for island in self.board.islands}

        for bridge in self.bridges:
            self.remaining[bridge.island1.id] += 2
            self.remaining[bridge.island2.id] += 2

        if self._backtrack(0):
            self.solved = True
            solution = self._active_bridges()
            self.events.append({
                "type": "SOLUTION_FOUND",
                "bridges": self._bridge_data(solution)
            })
            return solution

        self.events.append({"type": "NO_SOLUTION"})
        return []

    def _active_bridges(self):
        return [
            Bridge(bridge.island1, bridge.island2, bridge.count)
            for bridge in self.bridges
            if bridge.count > 0
        ]

    def _backtrack(self, index):
        self.nodes_visited += 1

        if index == len(self.bridges):
            valid, _ = validate_solution(self.board, self._active_bridges())
            return valid

        current = self.bridges[index]
        first = current.island1.id
        second = current.island2.id

        self.remaining[first] -= 2
        self.remaining[second] -= 2

        for count in (2, 1, 0):
            current.count = count
            self.degrees[first] += count
            self.degrees[second] += count

            self._log("TRY_BRIDGE", first, second, count)

            if self._is_partial_valid(index) and self._backtrack(index + 1):
                return True

            self.degrees[first] -= count
            self.degrees[second] -= count
            current.count = 0

            self._log("BACKTRACK", first, second, count)

        self.remaining[first] += 2
        self.remaining[second] += 2

        return False

    def _is_partial_valid(self, index):
        current = self.bridges[index]

        for island_id in (current.island1.id, current.island2.id):
            degree = self.degrees[island_id]
            required = self.required[island_id]

            if degree > required or degree + self.remaining[island_id] < required:
                return False

        return not any(
            self.board.check_intersection(current, earlier)
            for earlier in self.bridges[:index]
        )

    def _log(self, event_type, first, second, count):
        self.events.append({
            "type": event_type,
            "island1": first,
            "island2": second,
            "count": count
        })
