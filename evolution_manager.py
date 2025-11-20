"""
Evolution Manager - Orchestrates the evolution of bot populations

Handles population management, selection, breeding, and tracking of progress
across generations.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Tuple
import random
from bot_dna import BotDNA, create_random_dna


class EvolutionManager:
    """
    Manages the evolution process for bot populations.
    """

    def __init__(self,
                 population_size: int = 10,
                 elite_count: int = 2,
                 mutation_rate: float = 0.15,
                 save_dir: str = "evolution_data"):
        """
        Initialize the evolution manager.

        Args:
            population_size: Number of bots in each generation
            elite_count: Number of top performers to keep unchanged
            mutation_rate: Probability of mutation for each gene
            save_dir: Directory to save evolution data
        """
        self.population_size = population_size
        self.elite_count = elite_count
        self.mutation_rate = mutation_rate
        self.save_dir = save_dir

        # Create save directory
        os.makedirs(save_dir, exist_ok=True)

        # Evolution state
        self.current_generation = 0
        self.population: List[BotDNA] = []
        self.fitness_scores: List[float] = []
        self.history: List[Dict[str, Any]] = []

        # Best performers
        self.best_dna: BotDNA = None
        self.best_fitness: float = 0.0
        self.best_generation: int = 0

        # Load previous state if exists
        self.load_state()

    def initialize_population(self):
        """Create initial random population."""
        print(f"🧬 Initializing population of {self.population_size} bots...")

        if self.best_dna is not None:
            # Seed with best DNA if we have one
            self.population = [self.best_dna]
            # Create variations of the best
            for i in range(self.population_size - 1):
                mutated = self.best_dna.mutate(
                    mutation_rate=0.3,  # Higher for diversity
                    mutation_strength=0.3
                )
                self.population.append(mutated)
        else:
            # Pure random start
            self.population = [create_random_dna() for _ in range(self.population_size)]

        self.fitness_scores = [0.0] * self.population_size
        print(f"✓ Population initialized")

    def record_fitness(self, bot_index: int, fitness: float):
        """
        Record fitness score for a bot.

        Args:
            bot_index: Index of bot in current population
            fitness: Fitness score achieved
        """
        if 0 <= bot_index < len(self.fitness_scores):
            self.fitness_scores[bot_index] = fitness

            # Update best if necessary
            if fitness > self.best_fitness:
                self.best_fitness = fitness
                self.best_dna = self.population[bot_index]
                self.best_generation = self.current_generation
                print(f"🏆 New best fitness: {fitness:.1f} (Gen {self.current_generation})")
                self.save_best()

    def evolve_population(self) -> List[BotDNA]:
        """
        Create next generation through selection and breeding.

        Returns:
            New population for next generation
        """
        print(f"\n🧬 Evolving generation {self.current_generation} → {self.current_generation + 1}")

        # Record generation stats
        self.record_generation_stats()

        # Sort population by fitness
        sorted_indices = sorted(range(len(self.fitness_scores)),
                              key=lambda i: self.fitness_scores[i],
                              reverse=True)

        print(f"   Top fitness: {self.fitness_scores[sorted_indices[0]]:.1f}")
        print(f"   Avg fitness: {sum(self.fitness_scores) / len(self.fitness_scores):.1f}")

        new_population = []

        # Elitism - keep top performers unchanged
        for i in range(self.elite_count):
            if i < len(sorted_indices):
                elite_dna = self.population[sorted_indices[i]]
                new_population.append(elite_dna)
                print(f"   Elite {i+1}: {elite_dna.describe()} (fitness: {self.fitness_scores[sorted_indices[i]]:.1f})")

        # Breed the rest
        while len(new_population) < self.population_size:
            # Tournament selection
            parent1 = self.tournament_select()
            parent2 = self.tournament_select()

            # Crossover or mutation
            if random.random() < 0.7:  # 70% crossover
                child = parent1.crossover(parent2)
            else:  # 30% pure mutation
                child = parent1.mutate(self.mutation_rate)

            # Always mutate a bit
            if random.random() < 0.5:
                child = child.mutate(self.mutation_rate * 0.5, mutation_strength=0.1)

            new_population.append(child)

        self.population = new_population
        self.fitness_scores = [0.0] * self.population_size
        self.current_generation += 1

        self.save_state()

        return self.population

    def tournament_select(self, tournament_size: int = 3) -> BotDNA:
        """
        Select a bot using tournament selection.

        Args:
            tournament_size: Number of bots to compete

        Returns:
            Selected BotDNA
        """
        # Randomly pick tournament_size bots
        tournament_indices = random.sample(range(len(self.population)),
                                         min(tournament_size, len(self.population)))

        # Return the best one
        best_idx = max(tournament_indices, key=lambda i: self.fitness_scores[i])
        return self.population[best_idx]

    def record_generation_stats(self):
        """Record statistics for the current generation."""
        if not self.fitness_scores:
            return

        stats = {
            'generation': self.current_generation,
            'timestamp': datetime.now().isoformat(),
            'best_fitness': max(self.fitness_scores),
            'avg_fitness': sum(self.fitness_scores) / len(self.fitness_scores),
            'worst_fitness': min(self.fitness_scores),
            'population_size': len(self.population),
            'best_dna': self.population[self.fitness_scores.index(max(self.fitness_scores))].to_dict()
        }

        self.history.append(stats)

        # Save history periodically
        if self.current_generation % 5 == 0:
            self.save_history()

    def save_best(self):
        """Save the best DNA found so far."""
        if self.best_dna is None:
            return

        filepath = os.path.join(self.save_dir, "best_dna.json")
        data = {
            'fitness': self.best_fitness,
            'generation': self.best_generation,
            'timestamp': datetime.now().isoformat(),
            'dna': self.best_dna.to_dict()
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"💾 Saved best DNA (fitness: {self.best_fitness:.1f})")

    def load_best(self) -> bool:
        """
        Load the best DNA if it exists.

        Returns:
            True if loaded successfully
        """
        filepath = os.path.join(self.save_dir, "best_dna.json")

        if not os.path.exists(filepath):
            return False

        try:
            with open(filepath, 'r') as f:
                data = json.load(f)

            self.best_dna = BotDNA.from_dict(data['dna'])
            self.best_fitness = data['fitness']
            self.best_generation = data.get('generation', 0)

            print(f"📂 Loaded best DNA (fitness: {self.best_fitness:.1f}, gen: {self.best_generation})")
            return True
        except Exception as e:
            print(f"⚠️  Failed to load best DNA: {e}")
            return False

    def save_state(self):
        """Save current evolution state."""
        filepath = os.path.join(self.save_dir, "evolution_state.json")

        data = {
            'current_generation': self.current_generation,
            'population': [dna.to_dict() for dna in self.population],
            'fitness_scores': self.fitness_scores,
            'timestamp': datetime.now().isoformat()
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def load_state(self) -> bool:
        """
        Load previous evolution state.

        Returns:
            True if loaded successfully
        """
        # First try to load best DNA
        self.load_best()

        filepath = os.path.join(self.save_dir, "evolution_state.json")

        if not os.path.exists(filepath):
            return False

        try:
            with open(filepath, 'r') as f:
                data = json.load(f)

            self.current_generation = data['current_generation']
            self.population = [BotDNA.from_dict(dna) for dna in data['population']]
            self.fitness_scores = data['fitness_scores']

            print(f"📂 Loaded evolution state (generation {self.current_generation})")
            return True
        except Exception as e:
            print(f"⚠️  Failed to load evolution state: {e}")
            return False

    def save_history(self):
        """Save evolution history."""
        filepath = os.path.join(self.save_dir, "evolution_history.json")

        with open(filepath, 'w') as f:
            json.dump(self.history, f, indent=2)

    def get_statistics(self) -> Dict[str, Any]:
        """Get current evolution statistics."""
        if not self.fitness_scores:
            return {}

        return {
            'generation': self.current_generation,
            'population_size': len(self.population),
            'best_current_fitness': max(self.fitness_scores) if self.fitness_scores else 0,
            'avg_current_fitness': sum(self.fitness_scores) / len(self.fitness_scores) if self.fitness_scores else 0,
            'all_time_best_fitness': self.best_fitness,
            'best_generation': self.best_generation,
            'total_evaluations': self.current_generation * self.population_size,
        }

    def print_summary(self):
        """Print a nice summary of evolution progress."""
        stats = self.get_statistics()

        print("\n" + "="*60)
        print("EVOLUTION SUMMARY")
        print("="*60)
        print(f"Generation: {stats.get('generation', 'N/A')}")
        print(f"Best fitness ever: {stats.get('all_time_best_fitness', 0):.1f} (Gen {stats.get('best_generation', 'N/A')})")
        print(f"Current gen best: {stats.get('best_current_fitness', 0):.1f}")
        print(f"Current gen avg:  {stats.get('avg_current_fitness', 0):.1f}")
        print(f"Total evaluations: {stats.get('total_evaluations', 0)}")

        if self.best_dna:
            print(f"\nBest bot style: {self.best_dna.describe()}")

        print("="*60 + "\n")
