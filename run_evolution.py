"""
Evolution Runner - Watch bots evolve in real-time!

This script runs the evolution process, allowing bots to play the game,
learn from their performance, and evolve over generations.
"""

import gymnasium as gym
import ale_py
import pygame
import numpy as np
import argparse
import time
from typing import Optional

from bot_dna import BotDNA
from evolving_bot_fixed import EvolvingBotFixed as EvolvingBot
from evolution_manager import EvolutionManager


class EvolutionRunner:
    """
    Orchestrates the evolution process with visualization.
    """

    def __init__(self,
                 population_size: int = 10,
                 max_frames_per_bot: int = 5000,
                 show_display: bool = True,
                 speed_multiplier: float = 1.0):
        """
        Initialize the evolution runner.

        Args:
            population_size: Number of bots per generation
            max_frames_per_bot: Maximum frames each bot can play
            show_display: Whether to show the game window
            speed_multiplier: Game speed (higher = faster, 0 = max speed)
        """
        self.population_size = population_size
        self.max_frames_per_bot = max_frames_per_bot
        self.show_display = show_display
        self.speed_multiplier = speed_multiplier

        # Create evolution manager
        self.evolution_manager = EvolutionManager(
            population_size=population_size,
            elite_count=2,
            mutation_rate=0.15
        )

        # Initialize environment
        self.env = None
        self.screen = None
        self.clock = None
        self.init_game()

    def init_game(self):
        """Initialize the game environment and display."""
        # Create environment
        render_mode = "rgb_array" if self.show_display else "rgb_array"
        self.env = gym.make(
            "ALE/Assault-v5",
            render_mode=render_mode,
            frameskip=1,
            repeat_action_probability=0.0
        )

        if self.show_display:
            # Initialize pygame
            pygame.init()

            # Get screen dimensions
            observation, _ = self.env.reset()
            screen_height, screen_width = observation.shape[:2]

            # Create display
            window_scale = 3
            self.screen = pygame.display.set_mode(
                (screen_width * window_scale, screen_height * window_scale)
            )
            pygame.display.set_caption("Assault Bot Evolution")
            self.clock = pygame.time.Clock()

    def evaluate_bot(self, bot: EvolvingBot, bot_index: int, generation: int) -> float:
        """
        Run a bot through the game and return its fitness.

        Args:
            bot: The bot to evaluate
            bot_index: Index in population
            generation: Current generation number

        Returns:
            Fitness score
        """
        observation, info = self.env.reset()
        bot.reset()

        action_meanings = self.env.unwrapped.get_action_meanings()

        running = True
        frames = 0
        total_reward = 0

        while running and frames < self.max_frames_per_bot:
            # Check for quit events
            if self.show_display:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return bot.get_fitness()
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        return bot.get_fitness()

            # Bot chooses action
            action = bot.get_action(observation, action_meanings)

            # Step environment
            observation, reward, terminated, truncated, info = self.env.step(action)
            total_reward += reward

            # Update bot
            bot.update(reward, terminated, truncated)

            # Render if display enabled
            if self.show_display:
                self.render_frame(observation, bot, bot_index, generation, frames)

                # Control speed
                if self.speed_multiplier > 0:
                    self.clock.tick(60 * self.speed_multiplier)

            frames += 1

            # End if episode over
            if terminated or truncated:
                running = False

        fitness = bot.get_fitness()
        return fitness

    def render_frame(self, observation: np.ndarray, bot: EvolvingBot,
                    bot_index: int, generation: int, frame: int):
        """
        Render the game frame with overlay information.

        Args:
            observation: Game frame
            bot: Current bot
            bot_index: Bot index in population
            generation: Current generation
            frame: Current frame number
        """
        # Swap axes for pygame
        observation_swapped = np.swapaxes(observation, 0, 1)
        surface = pygame.surfarray.make_surface(observation_swapped)

        # Scale up
        screen_width, screen_height = self.screen.get_size()
        scaled_surface = pygame.transform.scale(surface, (screen_width, screen_height))

        # Draw game
        self.screen.blit(scaled_surface, (0, 0))

        # Create info overlay
        font = pygame.font.Font(None, 24)
        info_lines = [
            f"Generation: {generation}",
            f"Bot: {bot_index + 1}/{self.population_size}",
            f"Frame: {frame}/{self.max_frames_per_bot}",
            f"Reward: {bot.total_reward:.0f}",
            f"Fitness: {bot.get_fitness():.1f}",
            f"Style: {bot.dna.describe()}",
        ]

        # Best ever
        if self.evolution_manager.best_fitness > 0:
            info_lines.append(f"Best: {self.evolution_manager.best_fitness:.1f} (Gen {self.evolution_manager.best_generation})")

        # Render text
        y_offset = 10
        for line in info_lines:
            # Black background
            text = font.render(line, True, (255, 255, 255))
            bg_rect = text.get_rect()
            bg_rect.topleft = (10, y_offset)
            bg_rect.inflate_ip(10, 4)

            bg_surface = pygame.Surface(bg_rect.size)
            bg_surface.set_alpha(180)
            bg_surface.fill((0, 0, 0))
            self.screen.blit(bg_surface, bg_rect)

            # White text
            self.screen.blit(text, (10, y_offset))
            y_offset += 25

        pygame.display.flip()

    def run_generation(self, generation: int):
        """
        Run all bots in a generation.

        Args:
            generation: Generation number
        """
        print(f"\n{'='*60}")
        print(f"GENERATION {generation}")
        print(f"{'='*60}")

        population = self.evolution_manager.population

        for i, dna in enumerate(population):
            print(f"\n🤖 Bot {i+1}/{len(population)}: {dna.describe()}")

            # Create and evaluate bot
            bot = EvolvingBot(dna)
            fitness = self.evaluate_bot(bot, i, generation)

            # Record fitness
            self.evolution_manager.record_fitness(i, fitness)

            stats = bot.get_stats()
            print(f"   Fitness: {fitness:.1f} | Frames: {stats['frames_survived']} | Reward: {stats['total_reward']:.0f}")

        # Print generation summary
        self.evolution_manager.print_summary()

    def run_evolution(self, num_generations: Optional[int] = None):
        """
        Run the evolution process.

        Args:
            num_generations: Number of generations to run (None = infinite)
        """
        print("\n🧬 Starting Evolution Process")
        print(f"   Population size: {self.population_size}")
        print(f"   Max frames per bot: {self.max_frames_per_bot}")
        print(f"   Display: {'ON' if self.show_display else 'OFF'}")

        # Initialize population if needed
        if not self.evolution_manager.population:
            self.evolution_manager.initialize_population()

        generation = self.evolution_manager.current_generation
        max_gen = generation + num_generations if num_generations else float('inf')

        try:
            while generation < max_gen:
                self.run_generation(generation)

                # Evolve to next generation
                self.evolution_manager.evolve_population()
                generation += 1

                # Ask user if they want to continue
                if num_generations is None and generation % 5 == 0:
                    if self.show_display:
                        print("\n⏸️  Pausing after 5 generations. Close window or press ESC to stop, or press any key to continue...")
                        # Wait a bit for user input
                        time.sleep(2)

        except KeyboardInterrupt:
            print("\n\n⏹️  Evolution interrupted by user")

        finally:
            self.cleanup()

    def watch_best_bot(self, num_episodes: int = 5):
        """
        Watch the best bot play.

        Args:
            num_episodes: Number of episodes to watch
        """
        if self.evolution_manager.best_dna is None:
            print("❌ No best bot found. Run evolution first!")
            return

        print(f"\n🏆 Watching best bot (Fitness: {self.evolution_manager.best_fitness:.1f})")
        print(f"   {self.evolution_manager.best_dna.describe()}")

        bot = EvolvingBot(self.evolution_manager.best_dna)

        for episode in range(num_episodes):
            print(f"\n▶️  Episode {episode + 1}/{num_episodes}")

            fitness = self.evaluate_bot(bot, 0, self.evolution_manager.current_generation)
            stats = bot.get_stats()

            print(f"   Fitness: {fitness:.1f} | Frames: {stats['frames_survived']} | Reward: {stats['total_reward']:.0f}")

            bot.reset()

        self.cleanup()

    def cleanup(self):
        """Clean up resources."""
        if self.env:
            self.env.close()
        if self.show_display:
            pygame.quit()

        print("\n✅ Evolution complete!")
        self.evolution_manager.print_summary()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Evolve bots to play Assault!")

    parser.add_argument('--population', type=int, default=10,
                       help='Population size (default: 10)')
    parser.add_argument('--generations', type=int, default=None,
                       help='Number of generations to run (default: infinite)')
    parser.add_argument('--max-frames', type=int, default=5000,
                       help='Max frames per bot (default: 5000)')
    parser.add_argument('--no-display', action='store_true',
                       help='Run without display (faster)')
    parser.add_argument('--speed', type=float, default=2.0,
                       help='Game speed multiplier (default: 2.0, 0=max)')
    parser.add_argument('--watch', action='store_true',
                       help='Watch the best bot instead of evolving')
    parser.add_argument('--watch-episodes', type=int, default=5,
                       help='Number of episodes to watch (default: 5)')

    args = parser.parse_args()

    # Create runner
    runner = EvolutionRunner(
        population_size=args.population,
        max_frames_per_bot=args.max_frames,
        show_display=not args.no_display,
        speed_multiplier=args.speed
    )

    if args.watch:
        # Watch best bot
        runner.watch_best_bot(num_episodes=args.watch_episodes)
    else:
        # Run evolution
        runner.run_evolution(num_generations=args.generations)


if __name__ == "__main__":
    main()
