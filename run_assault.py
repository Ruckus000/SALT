"""
Assault v5 Atari Game - Interactive Keyboard Control

This script provides an interactive keyboard-controlled interface for playing
the Assault v5 Atari game using Gymnasium and pygame.

Controls:
    - Arrow keys: LEFT/RIGHT for movement, UP for fire up
    - Spacebar: Fire
    - Arrow + Spacebar: Move and fire simultaneously
    - ESC: Quit

The game uses pygame for rendering and keyboard input handling, which provides
reliable cross-platform support for interactive gameplay.
"""

import gymnasium as gym
import ale_py  # Required to register ALE environments with Gymnasium
import pygame
import numpy as np


def main():
    """
    Main game loop that initializes the environment, sets up pygame,
    handles keyboard input, and renders the game.
    """
    # Create the Assault v5 environment with settings optimized for human play
    # render_mode="rgb_array": Returns frames as numpy arrays for pygame rendering
    # frameskip=1: More responsive controls (lower = more responsive)
    # repeat_action_probability=0.0: Disables "sticky actions" for predictable controls
    env = gym.make(
        "ALE/Assault-v5",
        render_mode="rgb_array",
        frameskip=1,                  # More responsive gameplay
        repeat_action_probability=0.0 # Disable sticky actions for predictable controls
    )

    # Initialize pygame subsystems (display, font, etc.)
    pygame.init()

    # Reset the environment to get the initial observation and screen dimensions
    # The observation is a numpy array with shape (height, width, channels)
    observation, info = env.reset()
    screen_height, screen_width = observation.shape[:2]

    # Set up the pygame display window
    # window_scale: Multiplier for window size (3x makes the game more visible)
    window_scale = 3
    screen = pygame.display.set_mode(
        (screen_width * window_scale, screen_height * window_scale)
    )
    pygame.display.set_caption("Assault v5 - Left/Right: Move, Up: Fire Up, Space: Fire, ESC: Quit")
    clock = pygame.time.Clock()  # Used to control frame rate

    # Get the action meanings from the environment
    # This returns a list like ["NOOP", "FIRE", "UP", "RIGHT", "LEFT", "RIGHTFIRE", "LEFTFIRE"]
    # We use this to dynamically map action names to indices, making the code more robust
    action_meanings = env.unwrapped.get_action_meanings()
    print("Action meanings from env:", action_meanings)

    # Create a reverse mapping: action name -> action index
    # This allows us to look up actions by name instead of hardcoding indices
    action_idx = {name: i for i, name in enumerate(action_meanings)}

    # Map action names to their indices with fallback values
    # Using .get() with fallbacks ensures the code works even if action names change
    NOOP = action_idx.get("NOOP", 0)          # No operation (do nothing)
    FIRE = action_idx.get("FIRE", NOOP)      # Fire weapon
    UP = action_idx.get("UP", NOOP)           # Fire up (not movement)
    RIGHT = action_idx.get("RIGHT", NOOP)     # Move right
    LEFT = action_idx.get("LEFT", NOOP)       # Move left
    RIGHTFIRE = action_idx.get("RIGHTFIRE", FIRE)  # Move right and fire simultaneously
    LEFTFIRE = action_idx.get("LEFTFIRE", FIRE)    # Move left and fire simultaneously

    # Print the resolved action mappings for debugging
    print("Resolved controls -> action indices:")
    print(f"  NOOP      = {NOOP}")
    print(f"  FIRE      = {FIRE}")
    print(f"  UP        = {UP}")
    print(f"  RIGHT     = {RIGHT}")
    print(f"  LEFT      = {LEFT}")
    print(f"  RIGHTFIRE = {RIGHTFIRE}")
    print(f"  LEFTFIRE  = {LEFTFIRE}")

    # Display control instructions to the user
    print("Controls:")
    print("  UP: Fire up")
    print("  RIGHT: Move right")
    print("  LEFT: Move left")
    print("  SPACE: Fire")
    print("  RIGHT+SPACE: Move right and fire")
    print("  LEFT+SPACE: Move left and fire")
    print("  ESC: Quit")
    print("Click the game window once to focus it.")
    print("Game will start when you press an arrow key or SPACE.")

    # Track the state of each key we care about
    # We use a dictionary to track whether each key is currently pressed
    # This allows us to handle simultaneous key presses (e.g., LEFT + SPACE)
    key_state = {
        pygame.K_UP: False,      # Up arrow key
        pygame.K_RIGHT: False,   # Right arrow key
        pygame.K_LEFT: False,    # Left arrow key
        pygame.K_SPACE: False,   # Spacebar
    }

    # Configuration flags
    DEBUG = False  # Set to True to enable verbose logging of key presses and actions
    running = True  # Main game loop flag
    started = False  # Whether the player has started playing (prevents auto-advance)
    last_observation = observation  # Store the last frame for rendering before game starts

    # Main game loop
    while running:
        # Process all pygame events (keyboard, mouse, window close, etc.)
        # This must be called regularly to keep the window responsive
        for event in pygame.event.get():
            # Handle window close button
            if event.type == pygame.QUIT:
                running = False

            # Handle key press events
            elif event.type == pygame.KEYDOWN:
                # ESC key quits the game
                if event.key == pygame.K_ESCAPE:
                    running = False
                # Update key state for game control keys
                elif event.key in key_state:
                    key_state[event.key] = True
                    started = True  # Player has started interacting
                    if DEBUG:
                        print(f"Key pressed: {pygame.key.name(event.key)}")

            # Handle key release events
            elif event.type == pygame.KEYUP:
                # Update key state when keys are released
                if event.key in key_state:
                    key_state[event.key] = False
                    if DEBUG:
                        print(f"Key released: {pygame.key.name(event.key)}")

        # Determine which action to take based on current key states
        # Priority order: combinations first, then individual keys, then NOOP
        # This ensures that RIGHT+SPACE is treated as RIGHTFIRE, not just RIGHT
        if key_state[pygame.K_RIGHT] and key_state[pygame.K_SPACE]:
            action = RIGHTFIRE  # Move right and fire
        elif key_state[pygame.K_LEFT] and key_state[pygame.K_SPACE]:
            action = LEFTFIRE  # Move left and fire
        elif key_state[pygame.K_SPACE]:
            action = FIRE  # Fire only
        elif key_state[pygame.K_UP]:
            action = UP  # Fire up (not movement)
        elif key_state[pygame.K_RIGHT]:
            action = RIGHT  # Move right
        elif key_state[pygame.K_LEFT]:
            action = LEFT  # Move left
        else:
            action = NOOP  # No input, do nothing

        # Debug output: log the action being sent to the environment
        if DEBUG:
            print(f"Action: {action} ({action_meanings[action]})")

        # Advance the game environment only after the player has started playing
        # This prevents the game from auto-playing before the player is ready
        if started:
            # Send the action to the environment and get the result
            # observation: The new game frame (numpy array)
            # reward: Score/reward for this step
            # terminated: True if episode ended (e.g., game over)
            # truncated: True if episode was cut short (e.g., time limit)
            # info: Additional debug information
            observation, reward, terminated, truncated, info = env.step(action)
            last_observation = observation

            # Reset the environment if the episode ended
            # This starts a new game automatically
            if terminated or truncated:
                observation, info = env.reset()
                last_observation = observation
        else:
            # Before the player starts, keep showing the initial frame
            observation = last_observation

        # Render the game frame to the pygame window
        # The observation is in (height, width, channels) format
        # pygame.surfarray expects (width, height), so we swap axes 0 and 1
        observation_swapped = np.swapaxes(observation, 0, 1)
        
        # Convert the numpy array to a pygame surface
        surface = pygame.surfarray.make_surface(observation_swapped)
        
        # Scale up the surface for better visibility (3x zoom)
        scaled_surface = pygame.transform.scale(
            surface,
            (screen_width * window_scale, screen_height * window_scale),
        )
        
        # Draw the scaled surface to the screen
        screen.blit(scaled_surface, (0, 0))
        
        # Update the display to show the new frame
        pygame.display.flip()

        # Control frame rate: limit to 60 FPS
        # This prevents the game from running too fast and consuming excessive CPU
        clock.tick(60)

    # Cleanup: close pygame and the environment
    pygame.quit()
    env.close()
    print("Game closed.")


if __name__ == "__main__":
    main()