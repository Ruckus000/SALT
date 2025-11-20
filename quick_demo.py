"""
Quick Demo - Run a short evolution session to see how it works!

This runs a quick 3-generation evolution with small population
and reduced frames to give you a taste of the system.
"""

import sys

# Run a quick demo
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🤖 BOT EVOLUTION QUICK DEMO")
    print("="*60)
    print("\nThis will run a quick 3-generation evolution with:")
    print("  - Population of 5 bots")
    print("  - 2000 frames max per bot")
    print("  - 2x speed")
    print("\nThis should take about 2-3 minutes total.")
    print("\nWatch as bots try different strategies and improve!")
    print("="*60 + "\n")

    response = input("Ready to start? (y/n): ")
    if response.lower() != 'y':
        print("Demo cancelled.")
        sys.exit(0)

    # Import here so users see the message first
    from run_evolution import EvolutionRunner

    print("\n✅ Using FIXED bot with proper vision and game understanding!")
    print("   - Frame differencing for motion detection")
    print("   - Proper player/enemy detection")
    print("   - Improved fitness function")
    print("   - All DNA parameters utilized\n")

    # Create runner with demo settings
    runner = EvolutionRunner(
        population_size=5,
        max_frames_per_bot=2000,
        show_display=True,
        speed_multiplier=2.0
    )

    print("\n🚀 Starting demo evolution...\n")

    # Initialize population
    runner.evolution_manager.initialize_population()

    # Run 3 generations
    try:
        for gen in range(3):
            runner.run_generation(gen)
            if gen < 2:  # Don't evolve after last generation
                runner.evolution_manager.evolve_population()

        print("\n" + "="*60)
        print("🎉 DEMO COMPLETE!")
        print("="*60)

        runner.evolution_manager.print_summary()

        print("\n💡 Next steps:")
        print("   - Run full evolution: python run_evolution.py")
        print("   - Watch best bot:     python run_evolution.py --watch")
        print("   - View stats:         python view_evolution_stats.py")
        print("\nSee BOT_README.md for full documentation!")
        print("="*60 + "\n")

    except KeyboardInterrupt:
        print("\n\nDemo interrupted!")
    finally:
        runner.cleanup()
