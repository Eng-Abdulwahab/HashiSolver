import random

from solver_base import BaseSolver
from validator import validate_solution

GENES = (0, 1, 2)


class GeneticAlgorithmSolver(BaseSolver):
    metric_label = "Fitness evaluations"

    DEGREE_PENALTY = 10
    CROSSING_PENALTY = 25
    DISCONNECTED_PENALTY = 50
    TOURNAMENT_SIZE = 3

    def __init__(
        self,
        board,
        population_size=40,
        generations=80,
        mutation_rate=0.2,
        seed=None,
        crossover_rate=0.8
    ):
        if population_size < 2:
            raise ValueError("Population size must be at least 2.")
        if generations < 1:
            raise ValueError("Generations must be at least 1.")
        if not 0 <= mutation_rate <= 1:
            raise ValueError("Mutation rate must be between 0 and 1.")
        if not 0 <= crossover_rate <= 1:
            raise ValueError("Crossover rate must be between 0 and 1.")

        super().__init__(board)

        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.random = random.Random(seed)

        self.generation = 0
        self._reset_search()

    @property
    def search_effort(self):
        return self.fitness_evaluations

    def _reset_search(self):
        self.fitness_evaluations = 0
        self.best_penalty = float("inf")
        self.best_chromosome = None
        self.best_bridges = []

    def _calculate_fitness(self, chromosome):
        self.fitness_evaluations += 1

        bridges = self.board.bridges_from_chromosome(chromosome)
        degrees = self.board.degrees(bridges)

        penalty = self.DEGREE_PENALTY * sum(
            abs(degrees[island.id] - island.required)
            for island in self.board.islands
        )
        penalty += self.CROSSING_PENALTY * self.board.count_crossings(bridges)

        penalty += self.DISCONNECTED_PENALTY * (
            self.board.count_components(bridges) - 1
        )

        return penalty

    def _different_gene(self, gene):
        return self.random.choice([value for value in GENES if value != gene])

    def _create_population(self):
        return [
            [self.random.choice(GENES) for _ in self.board.possible_bridges]
            for _ in range(self.population_size)
        ]

    def _select_parent(self, population, fitness_values):
        contenders = self.random.sample(
            range(len(population)),
            min(self.TOURNAMENT_SIZE, len(population))
        )
        winner = min(contenders, key=fitness_values.__getitem__)

        return population[winner][:]

    def _crossover(self, first, second):
        if len(first) < 2 or self.random.random() >= self.crossover_rate:
            return first[:], second[:]

        point = self.random.randint(1, len(first) - 1)

        return first[:point] + second[point:], second[:point] + first[point:]

    def _mutate(self, chromosome):
        for index, gene in enumerate(chromosome):
            if self.random.random() < self.mutation_rate:
                chromosome[index] = self._different_gene(gene)

        return chromosome

    def _evaluate_population(self, population):
        return population, [
            self._calculate_fitness(chromosome) for chromosome in population
        ]

    def _update_best(self, chromosome, fitness):
        if fitness >= self.best_penalty:
            return False

        self.best_penalty = fitness
        self.best_chromosome = chromosome[:]
        self.best_bridges = self.board.bridges_from_chromosome(chromosome)

        return True

    def _record_generation(self, population, fitness_values):
        best_index = min(
            range(len(fitness_values)),
            key=fitness_values.__getitem__
        )
        self._update_best(population[best_index], fitness_values[best_index])

        self.events.append({
            "type": "GENERATION",
            "generation": self.generation,
            "best_fitness": self.best_penalty,
            "average_fitness": sum(fitness_values) / len(fitness_values),
            "bridges": self._bridge_data(self.best_bridges)
        })

    def _breed(self, population, fitness_values):
        offspring = []

        while len(offspring) < self.population_size:
            first, second = self._crossover(
                self._select_parent(population, fitness_values),
                self._select_parent(population, fitness_values)
            )
            offspring.append(self._mutate(first))
            offspring.append(self._mutate(second))

        offspring = offspring[:self.population_size]
        offspring[0] = self.best_chromosome[:]

        return offspring

    def _finalize(self):
        if self.best_penalty != 0:
            return None

        candidate = self.board.bridges_from_chromosome(self.best_chromosome)
        valid, _ = validate_solution(self.board, candidate)

        if not valid:
            return None

        self.solved = True
        self.best_bridges = candidate
        self.events.append({
            "type": "SOLUTION_FOUND",
            "bridges": self._bridge_data(candidate)
        })

        return candidate

    def solve(self):
        self._reset_search()

        if not self._begin():
            return []

        population = self._create_population()

        for generation in range(1, self.generations + 1):
            self.generation = generation

            population, fitness_values = self._evaluate_population(population)
            self._record_generation(population, fitness_values)

            solution = self._finalize()
            if solution is not None:
                return solution

            population = self._breed(population, fitness_values)

        self.events.append({
            "type": "NO_VALID_SOLUTION",
            "best_fitness": self.best_penalty
        })

        return []
