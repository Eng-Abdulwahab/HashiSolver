from validator import validate_puzzle


class BaseSolver:
    metric_label = ""
    best_penalty = None

    def __init__(self, board):
        self.board = board
        self.events = []
        self.solved = False

    @property
    def search_effort(self):
        raise NotImplementedError

    def _begin(self):
        self.events = []
        self.solved = False

        valid, errors = validate_puzzle(self.board)

        if not valid:
            self.events.append({"type": "INVALID_PUZZLE", "errors": errors})

        return valid

    @staticmethod
    def _bridge_data(bridges):
        return [
            {
                "island1": bridge.island1.id,
                "island2": bridge.island2.id,
                "count": bridge.count
            }
            for bridge in bridges
            if bridge.count > 0
        ]
