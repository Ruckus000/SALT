"""
Evolution Statistics Viewer

View and analyze the evolution progress, showing trends and improvements
over generations.
"""

import json
import os
from typing import Dict, List, Any


def load_history(history_file: str = "evolution_data/evolution_history.json") -> List[Dict[str, Any]]:
    """Load evolution history from file."""
    if not os.path.exists(history_file):
        print(f"❌ No history file found at {history_file}")
        return []

    with open(history_file, 'r') as f:
        return json.load(f)


def load_best(best_file: str = "evolution_data/best_dna.json") -> Dict[str, Any]:
    """Load best DNA from file."""
    if not os.path.exists(best_file):
        return None

    with open(best_file, 'r') as f:
        return json.load(f)


def print_progress_chart(history: List[Dict[str, Any]], width: int = 60):
    """Print an ASCII chart of fitness progress."""
    if not history:
        return

    print("\n" + "="*width)
    print("FITNESS PROGRESS")
    print("="*width)

    # Get data
    generations = [h['generation'] for h in history]
    best_fitness = [h['best_fitness'] for h in history]
    avg_fitness = [h['avg_fitness'] for h in history]

    # Find max for scaling
    max_fitness = max(best_fitness) if best_fitness else 1
    chart_height = 20

    print(f"\nGenerations: {min(generations)} - {max(generations)}")
    print(f"Best Fitness: {max_fitness:.1f}")

    # Create chart
    for row in range(chart_height, -1, -1):
        threshold = (row / chart_height) * max_fitness

        line = f"{threshold:6.0f} │"

        for gen_idx, gen in enumerate(generations):
            best = best_fitness[gen_idx]
            avg = avg_fitness[gen_idx]

            if best >= threshold:
                line += "█"
            elif avg >= threshold:
                line += "▄"
            else:
                line += " "

        print(line)

    # X-axis
    print("       └" + "─" * len(generations))
    print(f"        Generations →")

    # Legend
    print(f"\n        █ = Best    ▄ = Average")


def print_summary_table(history: List[Dict[str, Any]]):
    """Print a summary table of recent generations."""
    if not history:
        return

    print("\n" + "="*80)
    print("RECENT GENERATIONS SUMMARY")
    print("="*80)
    print(f"{'Gen':<6} {'Best':>10} {'Avg':>10} {'Worst':>10} {'Improvement':>12} {'Date/Time':<20}")
    print("-"*80)

    # Show last 10 generations
    recent = history[-10:]

    for i, gen_data in enumerate(recent):
        gen = gen_data['generation']
        best = gen_data['best_fitness']
        avg = gen_data['avg_fitness']
        worst = gen_data['worst_fitness']

        # Calculate improvement from previous
        improvement = ""
        if i > 0:
            prev_best = recent[i-1]['best_fitness']
            diff = best - prev_best
            if diff > 0:
                improvement = f"+{diff:.1f} 📈"
            elif diff < 0:
                improvement = f"{diff:.1f} 📉"
            else:
                improvement = "±0.0"

        timestamp = gen_data.get('timestamp', 'N/A')[:19]  # Trim to datetime

        print(f"{gen:<6} {best:>10.1f} {avg:>10.1f} {worst:>10.1f} {improvement:>12} {timestamp:<20}")

    print("="*80)


def print_best_bot_info(best_data: Dict[str, Any]):
    """Print information about the best bot."""
    if not best_data:
        return

    print("\n" + "="*60)
    print("🏆 BEST BOT EVER")
    print("="*60)

    print(f"Fitness: {best_data['fitness']:.1f}")
    print(f"Generation: {best_data['generation']}")
    print(f"Discovered: {best_data.get('timestamp', 'N/A')[:19]}")

    dna = best_data['dna']

    print("\nDNA Parameters:")
    print(f"  Movement:")
    print(f"    - Aggression: {dna['movement_aggression']:.2f}")
    print(f"    - Dodge freq: every {dna['dodge_frequency']} frames")
    print(f"    - Dodge duration: {dna['dodge_duration']} frames")
    print(f"    - Edge avoidance: {dna['edge_avoidance']:.2f}")

    print(f"\n  Combat:")
    print(f"    - Fire rate: every {dna['fire_rate']} frames")
    print(f"    - Accuracy threshold: {dna['accuracy_threshold']} pixels")
    print(f"    - Spray mode: {'enabled' if dna['spray_mode_enabled'] else 'disabled'}")

    print(f"\n  Tactics:")
    print(f"    - Risk tolerance: {dna['risk_tolerance']:.2f}")
    print(f"    - Pattern randomness: {dna['pattern_randomness']:.2f}")
    print(f"    - Reaction delay: {dna['reaction_delay']} frames")

    print("="*60)


def analyze_evolution_trends(history: List[Dict[str, Any]]):
    """Analyze and print evolution trends."""
    if len(history) < 2:
        return

    print("\n" + "="*60)
    print("EVOLUTION TRENDS")
    print("="*60)

    # Overall improvement
    first_best = history[0]['best_fitness']
    last_best = history[-1]['best_fitness']
    total_improvement = last_best - first_best
    improvement_pct = (total_improvement / first_best * 100) if first_best > 0 else 0

    print(f"Total improvement: {total_improvement:.1f} ({improvement_pct:+.1f}%)")

    # Find longest plateau (no improvement)
    max_plateau = 0
    current_plateau = 0
    last_best_fitness = history[0]['best_fitness']

    for gen_data in history[1:]:
        if gen_data['best_fitness'] <= last_best_fitness:
            current_plateau += 1
            max_plateau = max(max_plateau, current_plateau)
        else:
            current_plateau = 0
            last_best_fitness = gen_data['best_fitness']

    print(f"Longest plateau: {max_plateau} generations")

    # Average improvement per generation
    if len(history) > 1:
        avg_improvement = total_improvement / len(history)
        print(f"Avg improvement per gen: {avg_improvement:.2f}")

    # Recent trend (last 5 generations)
    if len(history) >= 5:
        recent_5 = history[-5:]
        recent_improvement = recent_5[-1]['best_fitness'] - recent_5[0]['best_fitness']

        if recent_improvement > 0:
            trend = "📈 Improving"
        elif recent_improvement < 0:
            trend = "📉 Declining"
        else:
            trend = "➡️  Stable"

        print(f"Recent trend (last 5 gen): {trend} ({recent_improvement:+.1f})")

    print("="*60)


def main():
    """Main entry point."""
    print("\n🧬 Evolution Statistics Viewer\n")

    # Load data
    history = load_history()
    best_data = load_best()

    if not history:
        print("❌ No evolution data found. Run evolution first!")
        print("   Try: python run_evolution.py")
        return

    # Print all the things!
    print_best_bot_info(best_data)
    print_summary_table(history)
    analyze_evolution_trends(history)
    print_progress_chart(history)

    print("\n" + "="*60)
    print("TIP: Run 'python run_evolution.py --watch' to see the best bot in action!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
