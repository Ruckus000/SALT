# Assault v5 Atari Game Setup

This project allows you to run the Assault v5 Atari game locally using Gymnasium.

## Prerequisites

- Python 3.9 or higher
- pip (Python package installer)

## Installation

1. **Create a virtual environment (recommended)**:

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

   This will install Gymnasium with Atari support and automatically accept the Atari ROM license.

## Running the Game

Run the game with:

```bash
python run_assault.py
```

This will open a window displaying the Assault v5 game. **Click on the game window to focus it**, then use your keyboard to play.

## Controls

The game uses keyboard controls for interactive gameplay:

- **↑ (UP Arrow)**: Fire up
- **→ (RIGHT Arrow)**: Move right
- **← (LEFT Arrow)**: Move left
- **SPACEBAR**: Fire
- **→ + SPACEBAR**: Move right and fire simultaneously
- **← + SPACEBAR**: Move left and fire simultaneously
- **ESC**: Quit the game

**Note**: The game will start paused. Press any arrow key or spacebar to begin playing.

**Important**: Make sure to click on the game window first to ensure it has keyboard focus, especially on macOS.

## Customization

You can modify `run_assault.py` to:

- Enable debug mode by setting `DEBUG = True` to see key presses and actions in the console
- Adjust the window scale (currently 3x) by changing `window_scale`
- Modify the frame rate by changing `clock.tick(60)` value
- Change environment parameters like `frameskip` and `repeat_action_probability`
- Add custom game logic or AI agent integration

## Troubleshooting

### macOS Display Issues

If you encounter display/rendering issues on macOS:

- Ensure you have X11 or XQuartz installed if needed
- Try running with `render_mode="rgb_array"` instead of `"human"` and save frames
- Check that pygame dependencies are properly installed

### ROM License

The ROM license is automatically accepted when installing from `requirements.txt`. If you need to manually accept it, you can run:

```bash
pip install AutoROM
AutoROM --accept-license
```

## Resources

- [Gymnasium Documentation](https://gymnasium.farama.org/)
- [Atari Environments](https://gymnasium.farama.org/environments/atari/)
- [Assault Environment Details](https://gymnasium.farama.org/environments/atari/assault/)
