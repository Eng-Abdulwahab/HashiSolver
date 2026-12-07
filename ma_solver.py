from ga_solver import GeneticAlgorithmSolver


class MemeticAlgorithmSolver(GeneticAlgorithmSolver):
    def __init__(
        self,
        board,
        population_size=40,
        generations=80,
        mutation_rate=0.2,
        local_search_attempts=8,
        seed=None,
        crossover_rate=0.8
    ):
        if local_search_attempts < 0:
            raise ValueError("Local search attempts cannot be negative.")

        super().__init__(
            board=board,
            population_size=population_size,
            generations=generations,
            mutation_rate=mutation_rate,
            seed=seed,
            crossover_rate=crossover_rate
        )

        self.local_search_attempts = local_search_attempts

    def _local_search(self, chromosome):
        current = chromosome[:]
        current_fitness = self._calculate_fitness(current)

        for attempt in range(1, self.local_search_attempts + 1):
            candidate = current[:]
            index = self.random.randrange(len(candidate))
            candidate[index] = self._different_gene(candidate[index])

            candidate_fitness = self._calculate_fitness(candidate)

            if candidate_fitness >= current_fitness:
                continue

            current, current_fitness = candidate, candidate_fitness
            previous_best = self.best_penalty

            if self._update_best(current, current_fitness):
                self.events.append({
                    "type": "LOCAL_SEARCH",
                    "generation": self.generation,
                    "attempt": attempt,
                    "previous_fitness": previous_best,
                    "fitness": current_fitness,
                    "bridges": self._bridge_data(self.best_bridges)
                })

        return current, current_fitness

    def _evaluate_population(self, population):
        improved = []
        fitness_values = []

        for chromosome in population:
            chromosome, fitness = self._local_search(chromosome)
            improved.append(chromosome)
            fitness_values.append(fitness)

        return improved, fitness_values
