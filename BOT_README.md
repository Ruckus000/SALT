# 🤖 Assault Bot Evolution System

An exciting parameter evolution system that creates self-improving bots for the Assault game! Watch as bots evolve across generations, learning strategies and improving their gameplay through genetic algorithms.

## 🎯 What Makes This Cool

- **No Deep Learning Required**: Uses parameter evolution, not neural networks
- **Fast Results**: See improvement in minutes, not hours/days
- **Understandable**: You can see exactly why bots improve
- **Fun to Watch**: Each generation tries new strategies
- **Persistent Learning**: Saves progress between sessions

## 🧬 How It Works

### Parameter Evolution (Genetic Algorithm)

Each bot has "DNA" containing parameters like:
- Movement aggression (0-1)
- Dodge frequency and duration
- Fire rate and accuracy
- Risk tolerance
- Edge avoidance
- And more!

The evolution process:
1. **Generation 0**: Create random bots with varied DNA
2. **Evaluation**: Each bot plays the game, earning a fitness score
3. **Selection**: Best performers are kept (elitism)
4. **Breeding**: Top bots create offspring through:
   - **Crossover**: Combine DNA from two parents
   - **Mutation**: Randomly tweak parameters
5. **Repeat**: New generation plays, learns, improves

Over time, successful strategies emerge naturally!

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Evolution

```bash
# Run with default settings (10 bots per generation)
python run_evolution.py

# Run 20 generations with a population of 15
python run_evolution.py --generations 20 --population 15

# Run faster (no visual lag)
python run_evolution.py --speed 5

# Run ULTRA FAST (no display, max speed)
python run_evolution.py --no-display --speed 0
```

### 3. Watch Your Best Bot

After evolution, watch your champion in action:

```bash
python run_evolution.py --watch
```

### 4. View Statistics

```bash
python view_evolution_stats.py
```

## 📊 Command Line Options

### `run_evolution.py`

```
--population SIZE       Population size (default: 10)
--generations NUM       Number of generations (default: infinite)
--max-frames FRAMES     Max frames per bot (default: 5000)
--speed MULTIPLIER      Game speed (default: 2.0, higher = faster)
--no-display            Run without display (much faster)
--watch                 Watch best bot instead of evolving
--watch-episodes NUM    Episodes to watch (default: 5)
```

### Examples

```bash
# Quick evolution test (5 generations, small population)
python run_evolution.py --generations 5 --population 5 --speed 3

# Serious evolution (no display for max speed)
python run_evolution.py --generations 50 --population 20 --no-display

# Watch your champion play 10 games
python run_evolution.py --watch --watch-episodes 10

# Resume previous evolution
python run_evolution.py  # Automatically loads saved state
```

## 📁 File Structure

```
SALT/
├── bot_dna.py              # DNA class with evolvable parameters
├── evolving_bot.py         # Bot logic using DNA
├── evolution_manager.py    # Population management & selection
├── run_evolution.py        # Main evolution runner
├── view_evolution_stats.py # Statistics viewer
├── evolution_data/         # Saved progress (created automatically)
│   ├── best_dna.json          # Best bot ever found
│   ├── evolution_state.json   # Current population state
│   └── evolution_history.json # Generation-by-generation stats
└── BOT_README.md           # This file
```

## 🧬 DNA Parameters Explained

### Movement Parameters
- **movement_aggression** (0-1): How aggressive movement is
  - 0 = Always dodge, very defensive
  - 1 = Always chase/align with enemies
  - 0.6 = Balanced

- **dodge_frequency** (frames): How often to dodge
  - Lower = dodges more often
  - Higher = dodges less

- **dodge_duration** (frames): How long each dodge lasts

- **edge_avoidance** (0-1): How much to avoid screen edges

### Combat Parameters
- **fire_rate** (frames): Frames between shots
  - Lower = shoots more (trigger-happy)
  - Higher = shoots less (sniper)

- **accuracy_threshold** (pixels): Alignment tolerance for shooting
  - Lower = only shoots when perfectly aligned
  - Higher = shoots even when not perfectly aligned

- **spray_mode_enabled** (bool): Whether to periodically spam fire

### Tactical Parameters
- **risk_tolerance** (0-1): How risky the bot plays
  - 0 = Very cautious
  - 1 = Very aggressive/reckless

- **pattern_randomness** (0-1): Adds unpredictability
  - Higher = harder to predict

- **reaction_delay** (frames): Response time to threats

## 🎮 Watching Evolution

When running with display, you'll see:
- Current generation and bot number
- Real-time fitness score
- Bot's "style" (aggressive, defensive, etc.)
- All-time best fitness
- Game frames and rewards

The display updates in real-time as bots play!

## 📈 Understanding Fitness

Fitness score determines which bots survive and breed:

- **Base score**: Total reward from the game
- **Survival bonus**: More frames = better
- **Diversity bonus**: Using varied actions is rewarded

Higher fitness = better bot!

## 💡 Tips for Better Evolution

1. **Start small**: Use small populations (5-10) for quick testing
2. **Give it time**: Real improvements often appear after 10-20 generations
3. **Adjust max frames**: Longer games (more frames) give better evaluation
4. **Watch for plateaus**: If no improvement for many generations, increase mutation rate
5. **Use --no-display**: Much faster evolution when you don't need to watch

## 🔬 Advanced: Customizing Evolution

### Adjust Mutation Rate

Edit `evolution_manager.py`:

```python
self.evolution_manager = EvolutionManager(
    population_size=population_size,
    elite_count=2,
    mutation_rate=0.20,  # Increase for more variety
)
```

### Add New DNA Parameters

1. Add parameter to `BotDNA` in `bot_dna.py`:
```python
new_parameter: float = 0.5
```

2. Use it in `evolving_bot.py` decision logic:
```python
if some_condition and random.random() < self.dna.new_parameter:
    # Do something
```

3. Add to mutation/crossover lists in `BotDNA.mutate()` and `BotDNA.crossover()`

### Change Evolution Strategy

In `evolution_manager.py`, you can adjust:
- **elite_count**: Number of best bots kept unchanged
- **tournament_size**: Tournament selection pool size
- **crossover vs mutation**: Ratio in `evolve_population()`

## 🐛 Troubleshooting

### "No module named 'bot_dna'"
- Make sure you're in the SALT directory when running scripts

### Evolution seems stuck
- Increase mutation rate
- Try a fresh start: delete `evolution_data/` folder
- Increase population size for more diversity

### Bots perform poorly
- Increase `max_frames_per_bot` for better evaluation
- Run more generations
- Check if best bot actually works: `python run_evolution.py --watch`

### Game crashes or freezes
- Try `--no-display` mode
- Reduce `--speed` value
- Check system resources

## 🎓 Learning More

### Genetic Algorithms
- Each parameter is a "gene"
- Fitness determines survival
- Better genes propagate through generations
- Mutations introduce variety
- Crossover combines successful traits

### Why This Works
1. **Random exploration** finds some decent strategies
2. **Selection** keeps the good ones
3. **Mutation** tries small improvements
4. **Crossover** combines different successful strategies
5. **Elitism** prevents losing best solutions
6. Over time, strategies optimize naturally!

## 🔮 Next Steps

Want to extend this system? Try:

1. **Hybrid RL**: Use best evolved bot as starting policy for PPO/DQN
2. **Co-evolution**: Evolve multiple populations competing
3. **Novelty search**: Reward unique strategies, not just fitness
4. **Behavior trees**: Evolve decision tree parameters
5. **Human teaching**: Add human demonstrations to initial population

## 🏆 Example Results

After 20-30 generations, you might see:

```
Generation 0:  Best fitness: 120
Generation 10: Best fitness: 450
Generation 20: Best fitness: 780
Generation 30: Best fitness: 1100
```

The best bots often develop:
- Smart dodging patterns
- Efficient movement
- Well-timed shooting
- Risk vs. reward balance

## 📝 Notes

- Evolution is stochastic - results vary between runs
- More generations ≠ always better (can overfit to current game state)
- Diversity is important - don't make population too small
- The journey is more fun than the destination!

---

**Have fun watching your bots evolve! 🧬🤖🎮**
