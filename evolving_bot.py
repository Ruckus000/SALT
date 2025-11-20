"""
Evolving Bot - A game bot that uses DNA parameters to play

This bot analyzes the game state and makes decisions based on its DNA,
allowing different strategies to evolve over generations.
"""

import numpy as np
import random
from typing import Tuple, Optional, Dict, Any
from bot_dna import BotDNA


class EvolvingBot:
    """
    A bot that plays the Assault game using evolvable DNA parameters.
    """

    def __init__(self, dna: Optional[BotDNA] = None):
        """
        Initialize the bot with DNA.

        Args:
            dna: BotDNA instance. If None, creates default DNA.
        """
        self.dna = dna or BotDNA()
        self.frame_count = 0
        self.total_reward = 0
        self.actions_taken = []
        self.last_action = 0

        # Game state tracking
        self.player_x = 0
        self.screen_width = 160
        self.screen_height = 210
        self.dodge_timer = 0
        self.fire_timer = 0
        self.spray_timer = 0

        # Learning/adaptation
        self.state_history = []
        self.successful_actions = {}

    def reset(self):
        """Reset bot state for a new game."""
        self.frame_count = 0
        self.total_reward = 0
        self.actions_taken = []
        self.dodge_timer = 0
        self.fire_timer = 0
        self.spray_timer = 0
        self.state_history = []

    def analyze_game_state(self, observation: np.ndarray) -> Dict[str, Any]:
        """
        Extract meaningful features from the game observation.

        Args:
            observation: RGB frame from the game (height, width, 3)

        Returns:
            Dictionary with game state features
        """
        # Basic dimensions
        h, w = observation.shape[:2]

        # Find player (usually at bottom, white/bright color)
        bottom_section = observation[int(h * 0.8):, :, :]
        player_positions = np.where(bottom_section[:, :, 0] > 200)

        if len(player_positions[1]) > 0:
            self.player_x = int(np.mean(player_positions[1]))
        else:
            self.player_x = w // 2  # Default to center if not found

        # Find enemies (red objects, usually in upper half)
        enemy_section = observation[:int(h * 0.7), :, :]
        red_channel = enemy_section[:, :, 0]
        green_channel = enemy_section[:, :, 1]

        # Red objects (enemies/projectiles)
        red_objects = (red_channel > 150) & (green_channel < 100)
        enemy_positions = np.where(red_objects)

        # Find projectiles/threats
        threat_positions = []
        if len(enemy_positions[0]) > 0:
            # Cluster nearby red pixels
            for i in range(0, len(enemy_positions[0]), 5):
                if i < len(enemy_positions[0]):
                    threat_positions.append({
                        'y': enemy_positions[0][i],
                        'x': enemy_positions[1][i]
                    })

        # Calculate threat level
        close_threats = sum(1 for t in threat_positions
                          if abs(t['x'] - self.player_x) < self.dna.threat_distance)

        # Find enemy positions for targeting
        enemy_x_positions = []
        if len(enemy_positions[1]) > 0:
            # Group enemies by x position
            unique_x = np.unique(enemy_positions[1])
            for x in unique_x:
                enemy_x_positions.append(int(x))

        return {
            'player_x': self.player_x,
            'screen_width': w,
            'screen_height': h,
            'enemy_positions': enemy_x_positions,
            'threat_count': close_threats,
            'total_enemies': len(enemy_x_positions),
            'at_edge': self.player_x < 20 or self.player_x > w - 20,
        }

    def should_dodge(self, state: Dict[str, Any]) -> bool:
        """Determine if bot should dodge based on DNA and game state."""
        # Timer-based dodging
        if self.dodge_timer > 0:
            self.dodge_timer -= 1
            return True

        # Threat-based dodging
        if state['threat_count'] > 0:
            dodge_probability = self.dna.risk_tolerance
            if random.random() > dodge_probability:
                self.dodge_timer = self.dna.dodge_duration
                return True

        # Periodic dodging based on DNA
        if self.frame_count % self.dna.dodge_frequency < self.dna.dodge_duration:
            dodge_probability = 1.0 - self.dna.movement_aggression
            if random.random() < dodge_probability:
                return True

        return False

    def should_fire(self, state: Dict[str, Any]) -> bool:
        """Determine if bot should fire based on DNA and game state."""
        # Rate limiting
        if self.fire_timer > 0:
            self.fire_timer -= 1
            return False

        # Spray mode
        if self.dna.spray_mode_enabled:
            if self.frame_count % self.dna.spray_frequency < 20:
                self.fire_timer = max(3, self.dna.fire_rate // 2)
                return True

        # Targeted firing - check if aligned with enemy
        if state['enemy_positions']:
            for enemy_x in state['enemy_positions']:
                if abs(enemy_x - self.player_x) < self.dna.accuracy_threshold:
                    self.fire_timer = self.dna.fire_rate
                    return True

        # Opportunistic firing
        if state['total_enemies'] > 3 and random.random() < 0.3:
            self.fire_timer = self.dna.fire_rate
            return True

        return False

    def choose_movement(self, state: Dict[str, Any]) -> int:
        """
        Choose movement direction based on DNA and game state.

        Returns:
            -1 for left, 0 for stay, 1 for right
        """
        # Edge avoidance
        if state['at_edge']:
            if self.player_x < 40:
                return 1 if random.random() < self.dna.edge_avoidance else 0
            elif self.player_x > state['screen_width'] - 40:
                return -1 if random.random() < self.dna.edge_avoidance else 0

        # Dodging mode - random movement
        if self.dodge_timer > 0:
            return random.choice([-1, 1])

        # Aggressive positioning - align with enemies
        if state['enemy_positions'] and random.random() < self.dna.movement_aggression:
            # Find closest enemy
            closest_enemy = min(state['enemy_positions'],
                              key=lambda x: abs(x - self.player_x))

            distance = closest_enemy - self.player_x

            # Move towards enemy if not aligned
            if abs(distance) > self.dna.accuracy_threshold:
                return 1 if distance > 0 else -1

        # Add randomness to avoid predictability
        if random.random() < self.dna.pattern_randomness:
            return random.choice([-1, 0, 1])

        return 0

    def get_action(self, observation: np.ndarray, action_meanings: list) -> int:
        """
        Main decision function - chooses action based on DNA and game state.

        Args:
            observation: Current game frame
            action_meanings: List of action names (e.g., ["NOOP", "FIRE", ...])

        Returns:
            Action index to take
        """
        self.frame_count += 1

        # Create reverse lookup for actions
        action_idx = {name: i for i, name in enumerate(action_meanings)}

        # Analyze current state
        state = self.analyze_game_state(observation)

        # Make decisions
        should_fire = self.should_fire(state)
        should_dodge = self.should_dodge(state)
        movement = self.choose_movement(state)

        # Combine into action
        action = action_idx.get("NOOP", 0)

        # Priority: combine movement + fire if both needed
        if movement == 1 and should_fire:
            action = action_idx.get("RIGHTFIRE", action_idx.get("FIRE", action))
        elif movement == -1 and should_fire:
            action = action_idx.get("LEFTFIRE", action_idx.get("FIRE", action))
        elif should_fire:
            action = action_idx.get("FIRE", action)
        elif movement == 1:
            action = action_idx.get("RIGHT", action)
        elif movement == -1:
            action = action_idx.get("LEFT", action)
        # Special: UP action for "fire up" if available
        elif random.random() < 0.1 and "UP" in action_idx:
            action = action_idx.get("UP", action)

        self.last_action = action
        self.actions_taken.append(action)

        return action

    def update(self, reward: float, terminated: bool, truncated: bool):
        """
        Update bot state after receiving reward.

        Args:
            reward: Reward received for last action
            terminated: Whether episode ended
            truncated: Whether episode was cut short
        """
        self.total_reward += reward

        # Track successful actions for learning
        if reward > 0:
            state_key = f"frame_{self.frame_count % 100}"
            if state_key not in self.successful_actions:
                self.successful_actions[state_key] = []
            self.successful_actions[state_key].append(self.last_action)

    def get_fitness(self) -> float:
        """
        Calculate fitness score for evolution.

        Returns:
            Fitness score (higher is better)
        """
        # Base fitness on total reward
        fitness = self.total_reward

        # Bonus for survival (more frames = longer survival)
        survival_bonus = self.frame_count / 100.0
        fitness += survival_bonus

        # Bonus for action diversity (avoid repetitive behavior)
        if self.actions_taken:
            unique_actions = len(set(self.actions_taken))
            diversity_bonus = unique_actions * 2
            fitness += diversity_bonus

        return max(0, fitness)

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about bot performance."""
        return {
            'total_reward': self.total_reward,
            'frames_survived': self.frame_count,
            'fitness': self.get_fitness(),
            'actions_count': len(self.actions_taken),
            'unique_actions': len(set(self.actions_taken)),
            'dna_description': self.dna.describe()
        }
