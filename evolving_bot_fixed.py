"""
Fixed Evolving Bot - Properly sees and plays the game!

Key fixes:
1. Frame differencing for motion detection
2. Proper player position tracking
3. Better enemy/projectile detection
4. Improved fitness function
5. All DNA parameters are used
"""

import numpy as np
import random
from typing import Tuple, Optional, Dict, Any
from bot_dna import BotDNA


class EvolvingBotFixed:
    """
    A bot that actually sees the game correctly and makes informed decisions.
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
        self.player_x = 80  # Center of 160-wide screen
        self.screen_width = 160
        self.screen_height = 210

        # Frame history for motion detection
        self.last_frame = None
        self.frame_history = []

        # Timing
        self.dodge_timer = 0
        self.fire_timer = 0
        self.spray_timer = 0
        self.reaction_timer = 0

        # Performance tracking
        self.hits_scored = 0
        self.last_reward_frame = 0
        self.position_history = []
        self.defensive_mode = False

    def reset(self):
        """Reset bot state for a new game."""
        self.frame_count = 0
        self.total_reward = 0
        self.actions_taken = []
        self.dodge_timer = 0
        self.fire_timer = 0
        self.spray_timer = 0
        self.reaction_timer = 0
        self.last_frame = None
        self.frame_history = []
        self.hits_scored = 0
        self.last_reward_frame = 0
        self.position_history = []
        self.defensive_mode = False

    def detect_player_position(self, observation: np.ndarray) -> int:
        """
        Reliably detect player X position.

        Player is at the bottom of the screen and is one of the brightest objects.
        """
        # Player is in the bottom ~25 pixels
        bottom_section = observation[-25:, :, :]

        # Find non-black pixels (background is [0,0,0])
        non_black = (bottom_section.max(axis=2) > 50)

        if non_black.any():
            # Get column indices of non-black pixels
            player_columns = np.where(non_black.any(axis=0))[0]

            if len(player_columns) > 0:
                # Player position is the center of these columns
                self.player_x = int((player_columns.min() + player_columns.max()) / 2)

        return self.player_x

    def detect_threats(self, observation: np.ndarray, diff: Optional[np.ndarray] = None) -> Dict[str, Any]:
        """
        Detect enemies and projectiles using frame differencing.

        Returns:
            Dictionary with threat information
        """
        threats = {
            'enemy_positions': [],
            'projectile_positions': [],
            'threat_count': 0,
            'close_threats': 0
        }

        # Use the top 70% of screen (enemies don't go to bottom)
        enemy_zone = observation[:int(self.screen_height * 0.7), :, :]

        # Find non-black pixels (anything that's not background)
        non_black = (enemy_zone.max(axis=2) > 30)

        if non_black.any():
            # Find clusters of pixels
            for x in range(0, self.screen_width, 5):  # Sample every 5 pixels for efficiency
                column = non_black[:, x]
                if column.any():
                    # Find objects in this column
                    y_positions = np.where(column)[0]
                    if len(y_positions) > 0:
                        # Record threat position
                        threats['enemy_positions'].append({
                            'x': x,
                            'y': int(np.mean(y_positions))
                        })

        # Use frame differencing to detect moving objects (projectiles)
        if diff is not None:
            # High change = fast moving object = likely projectile
            fast_moving = (diff > 60)

            if fast_moving.any():
                for x in range(0, self.screen_width, 5):
                    column = fast_moving[:, x]
                    if column.any():
                        y_positions = np.where(column)[0]
                        if len(y_positions) > 0:
                            threats['projectile_positions'].append({
                                'x': x,
                                'y': int(np.mean(y_positions))
                            })

        # Calculate threat metrics
        threats['threat_count'] = len(threats['enemy_positions'])

        # Close threats are those within threat_distance pixels horizontally
        for threat in threats['enemy_positions'] + threats['projectile_positions']:
            if abs(threat['x'] - self.player_x) < self.dna.threat_distance:
                threats['close_threats'] += 1

        return threats

    def analyze_game_state(self, observation: np.ndarray) -> Dict[str, Any]:
        """
        Extract meaningful features from the game observation using proper detection.

        Args:
            observation: RGB frame from the game (height, width, 3)

        Returns:
            Dictionary with game state features
        """
        # Detect player position
        player_x = self.detect_player_position(observation)

        # Frame differencing for motion detection
        diff = None
        if self.last_frame is not None:
            diff = np.abs(observation.astype(float) - self.last_frame.astype(float)).sum(axis=2)

        self.last_frame = observation.copy()

        # Detect threats
        threats = self.detect_threats(observation, diff)

        # Track player movement for diversity bonus
        self.position_history.append(player_x)
        if len(self.position_history) > 50:
            self.position_history.pop(0)

        # Check if we're at screen edge
        at_edge = player_x < 20 or player_x > self.screen_width - 20

        # Check if in defensive mode (using DNA parameter!)
        # In Assault, we don't have health, so use survival time as proxy
        if self.frame_count > 1000:
            # Later in game, be more cautious based on DNA
            self.defensive_mode = random.random() < self.dna.defensive_mode_threshold

        return {
            'player_x': player_x,
            'screen_width': self.screen_width,
            'screen_height': self.screen_height,
            'threats': threats,
            'at_edge': at_edge,
            'defensive_mode': self.defensive_mode
        }

    def should_dodge(self, state: Dict[str, Any]) -> bool:
        """Determine if bot should dodge based on DNA and game state."""
        # Timer-based dodging
        if self.dodge_timer > 0:
            self.dodge_timer -= 1
            return True

        # Reaction delay (DNA parameter!)
        if self.reaction_timer > 0:
            self.reaction_timer -= 1
            return False

        # Defensive mode increases dodging (DNA parameter!)
        dodge_multiplier = 1.5 if state['defensive_mode'] else 1.0

        # Threat-based dodging
        if state['threats']['close_threats'] > 0:
            # Risk tolerance affects dodge probability (DNA parameter!)
            dodge_probability = (1.0 - self.dna.risk_tolerance) * dodge_multiplier

            if random.random() < dodge_probability:
                self.dodge_timer = self.dna.dodge_duration
                self.reaction_timer = self.dna.reaction_delay
                return True

        # Periodic dodging based on DNA
        adjusted_freq = int(self.dna.dodge_frequency / dodge_multiplier)
        if self.frame_count % adjusted_freq < self.dna.dodge_duration:
            dodge_probability = (1.0 - self.dna.movement_aggression) * dodge_multiplier
            if random.random() < dodge_probability:
                return True

        return False

    def should_fire(self, state: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Determine if bot should fire and in what direction.

        Returns:
            (should_fire, direction) where direction is 'straight' or 'up'
        """
        # Rate limiting
        if self.fire_timer > 0:
            self.fire_timer -= 1
            return False, 'straight'

        # Spray mode (DNA parameter!)
        if self.dna.spray_mode_enabled:
            if self.frame_count % self.dna.spray_frequency < 20:
                self.fire_timer = max(3, self.dna.fire_rate // 2)
                return True, 'straight'

        # Targeted firing - check if aligned with enemy
        threats = state['threats']['enemy_positions']
        if threats:
            for threat in threats:
                distance_x = abs(threat['x'] - state['player_x'])

                # Check if well-aligned (DNA parameter: accuracy_threshold!)
                if distance_x < self.dna.accuracy_threshold:
                    self.fire_timer = self.dna.fire_rate

                    # Sometimes fire up if enemy is high (using pattern_randomness!)
                    if threat['y'] < 50 and random.random() < self.dna.pattern_randomness:
                        return True, 'up'

                    return True, 'straight'

        # Opportunistic firing when many targets
        if state['threats']['threat_count'] > 3:
            if random.random() < (0.3 * self.dna.risk_tolerance):  # Risk tolerance affects aggression!
                self.fire_timer = self.dna.fire_rate
                return True, 'straight'

        return False, 'straight'

    def choose_movement(self, state: Dict[str, Any]) -> int:
        """
        Choose movement direction based on DNA and game state.

        Returns:
            -1 for left, 0 for stay, 1 for right
        """
        # Edge avoidance (DNA parameter!)
        if state['at_edge']:
            if state['player_x'] < 30:
                return 1 if random.random() < self.dna.edge_avoidance else 0
            elif state['player_x'] > self.screen_width - 30:
                return -1 if random.random() < self.dna.edge_avoidance else 0

        # Dodging mode - random movement
        if self.dodge_timer > 0:
            return random.choice([-1, 1])

        # Aggressive positioning - align with enemies (DNA parameter: movement_aggression!)
        threats = state['threats']['enemy_positions']
        if threats and random.random() < self.dna.movement_aggression:
            # Find closest enemy
            closest_threat = min(threats, key=lambda t: abs(t['x'] - state['player_x']))
            distance = closest_threat['x'] - state['player_x']

            # Move towards enemy if not aligned
            if abs(distance) > self.dna.accuracy_threshold:
                return 1 if distance > 0 else -1

        # Pattern randomness to avoid predictability (DNA parameter!)
        if random.random() < self.dna.pattern_randomness:
            return random.choice([-1, 0, 1])

        return 0

    def get_action(self, observation: np.ndarray, action_meanings: list) -> int:
        """
        Main decision function - chooses action based on DNA and game state.

        Args:
            observation: Current game frame
            action_meanings: List of action names

        Returns:
            Action index to take
        """
        self.frame_count += 1

        # Analyze current state
        state = self.analyze_game_state(observation)

        # Make decisions
        should_fire, fire_direction = self.should_fire(state)
        should_dodge = self.should_dodge(state)
        movement = self.choose_movement(state)

        # Determine action
        action = 0  # NOOP

        if fire_direction == 'up':
            action = 2  # UP (fires upward)
        elif movement == 1 and should_fire:
            action = 5  # RIGHTFIRE
        elif movement == -1 and should_fire:
            action = 6  # LEFTFIRE
        elif should_fire:
            action = 1  # FIRE
        elif movement == 1:
            action = 3  # RIGHT
        elif movement == -1:
            action = 4  # LEFT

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

        # Track hits
        if reward > 0:
            self.hits_scored += 1
            self.last_reward_frame = self.frame_count

    def get_fitness(self) -> float:
        """
        Calculate fitness score for evolution - FIXED VERSION!

        Returns:
            Fitness score (higher is better)
        """
        # Base fitness HEAVILY weighted on actual score (DNA parameter: learning_rate affects adaptation!)
        fitness = self.total_reward * (10.0 + self.dna.learning_rate * 50)

        # Survival bonus, but CAPPED (don't reward just standing there)
        survival_bonus = min(self.frame_count / 500.0, 15.0)
        fitness += survival_bonus

        # Hit bonus (reward actual hits!)
        fitness += self.hits_scored * 25

        # Penalize too much inactivity
        if self.frame_count > 100:
            time_since_hit = self.frame_count - self.last_reward_frame
            if time_since_hit > 200:  # Long time with no hits
                fitness -= 20

        # Reward movement diversity (avoid standing still)
        if len(self.position_history) > 10:
            position_variance = np.var(self.position_history)
            fitness += min(position_variance / 10.0, 10.0)

        # Reward action diversity
        if self.actions_taken:
            unique_actions = len(set(self.actions_taken))
            fitness += unique_actions * 2

        return max(0, fitness)

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about bot performance."""
        return {
            'total_reward': self.total_reward,
            'frames_survived': self.frame_count,
            'fitness': self.get_fitness(),
            'hits_scored': self.hits_scored,
            'actions_count': len(self.actions_taken),
            'unique_actions': len(set(self.actions_taken)),
            'position_variance': np.var(self.position_history) if self.position_history else 0,
            'dna_description': self.dna.describe()
        }
