"""
Bot DNA - Evolvable parameters that control bot behavior

This module defines the genetic structure of the bot, allowing parameters
to evolve across generations through mutation and selection.
"""

import json
import random
from dataclasses import dataclass, asdict, field
from typing import Dict, Any
import copy


@dataclass
class BotDNA:
    """
    The bot's 'genes' that control its behavior.

    These parameters are evolved over generations to find optimal strategies.
    """

    # Movement parameters
    dodge_frequency: int = 30        # Frames between dodge attempts (lower = more dodging)
    dodge_duration: int = 15         # How many frames to dodge for
    movement_aggression: float = 0.6 # 0=always dodge, 1=always chase/align
    edge_avoidance: float = 0.7      # How much to avoid screen edges (0-1)

    # Shooting parameters
    fire_rate: int = 8               # Frames between shots (lower = more shooting)
    accuracy_threshold: int = 25     # Pixel tolerance for "aligned" with enemy
    spray_mode_enabled: bool = True  # Whether to sometimes just spam fire
    spray_frequency: int = 100       # Frames between spray bursts

    # Reaction parameters
    reaction_delay: int = 3          # Frames before reacting to threats
    threat_distance: int = 50        # How close before something is "threatening"
    defensive_mode_threshold: float = 0.5  # Health % to switch to defensive play

    # Advanced tactics
    pattern_randomness: float = 0.15  # Add randomness to avoid predictability (0-1)
    risk_tolerance: float = 0.5       # How risky plays should be (0=safe, 1=aggressive)
    learning_rate: float = 0.1        # How much to adjust based on results

    # Metadata (not evolved)
    generation: int = 0
    parent_score: float = 0.0
    mutations_count: int = 0

    def mutate(self, mutation_rate: float = 0.15, mutation_strength: float = 0.2) -> 'BotDNA':
        """
        Create a mutated version of this DNA.

        Args:
            mutation_rate: Probability of each gene mutating (0-1)
            mutation_strength: How much genes can change (0-1)

        Returns:
            A new BotDNA instance with mutated parameters
        """
        new_dna = copy.deepcopy(self)
        new_dna.generation = self.generation + 1
        new_dna.mutations_count = 0

        # Integer parameters - adjust by ±strength%
        int_params = ['dodge_frequency', 'dodge_duration', 'fire_rate',
                      'accuracy_threshold', 'reaction_delay', 'threat_distance',
                      'spray_frequency']

        for param in int_params:
            if random.random() < mutation_rate:
                current = getattr(self, param)
                change_factor = random.uniform(1.0 - mutation_strength, 1.0 + mutation_strength)
                new_value = int(current * change_factor)
                new_value = max(1, min(200, new_value))  # Clamp to reasonable range
                setattr(new_dna, param, new_value)
                new_dna.mutations_count += 1

        # Float parameters - adjust by ±strength
        float_params = ['movement_aggression', 'edge_avoidance', 'defensive_mode_threshold',
                       'pattern_randomness', 'risk_tolerance', 'learning_rate']

        for param in float_params:
            if random.random() < mutation_rate:
                current = getattr(self, param)
                change = random.uniform(-mutation_strength, mutation_strength)
                new_value = current + change
                new_value = max(0.0, min(1.0, new_value))  # Clamp to 0-1
                setattr(new_dna, param, new_value)
                new_dna.mutations_count += 1

        # Boolean parameters - flip with lower probability
        if random.random() < mutation_rate * 0.5:
            new_dna.spray_mode_enabled = not self.spray_mode_enabled
            new_dna.mutations_count += 1

        return new_dna

    def crossover(self, other: 'BotDNA') -> 'BotDNA':
        """
        Create offspring by combining genes from two parents.

        Args:
            other: Another BotDNA to breed with

        Returns:
            A new BotDNA with mixed genes from both parents
        """
        child = BotDNA()
        child.generation = max(self.generation, other.generation) + 1

        # Randomly pick each parameter from one parent or the other
        all_params = ['dodge_frequency', 'dodge_duration', 'movement_aggression',
                     'edge_avoidance', 'fire_rate', 'accuracy_threshold',
                     'spray_mode_enabled', 'spray_frequency', 'reaction_delay',
                     'threat_distance', 'defensive_mode_threshold', 'pattern_randomness',
                     'risk_tolerance', 'learning_rate']

        for param in all_params:
            parent = random.choice([self, other])
            setattr(child, param, getattr(parent, param))

        return child

    def to_dict(self) -> Dict[str, Any]:
        """Convert DNA to dictionary for saving."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BotDNA':
        """Load DNA from dictionary."""
        return cls(**data)

    def save(self, filename: str):
        """Save DNA to JSON file."""
        with open(filename, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, filename: str) -> 'BotDNA':
        """Load DNA from JSON file."""
        with open(filename, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)

    def describe(self) -> str:
        """Get a human-readable description of this DNA."""
        style = []

        if self.movement_aggression > 0.7:
            style.append("aggressive")
        elif self.movement_aggression < 0.3:
            style.append("defensive")
        else:
            style.append("balanced")

        if self.fire_rate < 10:
            style.append("trigger-happy")
        elif self.fire_rate > 20:
            style.append("sniper")

        if self.risk_tolerance > 0.7:
            style.append("reckless")
        elif self.risk_tolerance < 0.3:
            style.append("cautious")

        if self.dodge_frequency < 20:
            style.append("dodgy")

        return f"Gen {self.generation}: {', '.join(style)}"


def create_random_dna() -> BotDNA:
    """Create a random DNA for initial population."""
    return BotDNA(
        dodge_frequency=random.randint(15, 50),
        dodge_duration=random.randint(10, 30),
        movement_aggression=random.uniform(0.3, 0.8),
        edge_avoidance=random.uniform(0.5, 0.9),
        fire_rate=random.randint(5, 20),
        accuracy_threshold=random.randint(15, 40),
        spray_mode_enabled=random.choice([True, False]),
        spray_frequency=random.randint(60, 150),
        reaction_delay=random.randint(1, 8),
        threat_distance=random.randint(30, 80),
        defensive_mode_threshold=random.uniform(0.3, 0.7),
        pattern_randomness=random.uniform(0.05, 0.3),
        risk_tolerance=random.uniform(0.3, 0.8),
        learning_rate=random.uniform(0.05, 0.2)
    )
