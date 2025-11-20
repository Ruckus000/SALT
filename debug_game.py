"""
Debug script to understand the actual Assault game mechanics
"""

import gymnasium as gym
import ale_py
import numpy as np
import pygame
from collections import Counter

def analyze_assault_game():
    """Analyze the actual Assault game to understand its characteristics."""

    env = gym.make("ALE/Assault-v5", render_mode="rgb_array", frameskip=1)

    print("="*60)
    print("ASSAULT V5 GAME ANALYSIS")
    print("="*60)

    # 1. Action space
    print("\n1. ACTION SPACE")
    print("-" * 60)
    action_meanings = env.unwrapped.get_action_meanings()
    print(f"Number of actions: {len(action_meanings)}")
    for i, action in enumerate(action_meanings):
        print(f"   {i}: {action}")

    # 2. Observation space
    print("\n2. OBSERVATION SPACE")
    print("-" * 60)
    observation, _ = env.reset()
    print(f"Shape: {observation.shape}")
    print(f"Height: {observation.shape[0]}, Width: {observation.shape[1]}, Channels: {observation.shape[2]}")
    print(f"Value range: [{observation.min()}, {observation.max()}]")

    # 3. Color analysis
    print("\n3. COLOR ANALYSIS (Initial Frame)")
    print("-" * 60)

    # Background colors
    bg_colors = observation[:20, :, :].reshape(-1, 3)
    unique_bg = np.unique(bg_colors, axis=0, return_counts=True)
    print(f"Top 3 background colors (RGB):")
    for i in range(min(3, len(unique_bg[0]))):
        color = unique_bg[0][i]
        count = unique_bg[1][i]
        print(f"   {color} (count: {count})")

    # Bottom section (where player is)
    bottom = observation[-30:, :, :]
    print(f"\nBottom section (player area):")
    print(f"   Shape: {bottom.shape}")
    print(f"   Mean color: {bottom.mean(axis=(0, 1))}")
    print(f"   Max values: {bottom.max(axis=(0, 1))}")

    # 4. Play a few frames to see changes
    print("\n4. FRAME ANALYSIS (Playing 100 frames with random actions)")
    print("-" * 60)

    rewards_seen = []
    frames_data = []

    for i in range(100):
        action = env.action_space.sample()
        observation, reward, terminated, truncated, info = env.step(action)

        if reward != 0:
            rewards_seen.append(reward)

        if i % 20 == 0:
            frames_data.append(observation.copy())

    print(f"Rewards seen: {Counter(rewards_seen)}")
    print(f"Frames collected: {len(frames_data)}")

    # 5. Analyze differences between frames to find moving objects
    print("\n5. MOTION DETECTION")
    print("-" * 60)

    if len(frames_data) >= 2:
        diff = np.abs(frames_data[1].astype(float) - frames_data[0].astype(float))
        diff_sum = diff.sum(axis=2)

        # Find regions with significant change
        changed_pixels = np.where(diff_sum > 30)

        print(f"Pixels changed significantly: {len(changed_pixels[0])}")

        if len(changed_pixels[0]) > 0:
            print(f"Change Y range: [{changed_pixels[0].min()}, {changed_pixels[0].max()}]")
            print(f"Change X range: [{changed_pixels[1].min()}, {changed_pixels[1].max()}]")

    # 6. Color distribution analysis
    print("\n6. UNIQUE COLORS IN GAME")
    print("-" * 60)

    all_colors = frames_data[0].reshape(-1, 3)
    unique_colors = np.unique(all_colors, axis=0)

    print(f"Total unique colors: {len(unique_colors)}")
    print(f"Sample of colors present (RGB):")
    for i in range(min(10, len(unique_colors))):
        print(f"   {unique_colors[i]}")

    # 7. Player position tracking
    print("\n7. PLAYER POSITION TRACKING")
    print("-" * 60)

    # Reset and take specific actions
    observation, _ = env.reset()

    # Move right
    for _ in range(10):
        observation, _, _, _, _ = env.step(action_meanings.index("RIGHT") if "RIGHT" in action_meanings else 3)

    bottom_after_right = observation[-30:, :, :]

    # Find bright pixels in bottom section
    bright_pixels = np.where(bottom_after_right.max(axis=2) > 100)

    if len(bright_pixels[1]) > 0:
        player_x_right = int(np.mean(bright_pixels[1]))
        print(f"Player X position after moving RIGHT: ~{player_x_right}")

    # Move left
    observation, _ = env.reset()
    for _ in range(10):
        observation, _, _, _, _ = env.step(action_meanings.index("LEFT") if "LEFT" in action_meanings else 4)

    bottom_after_left = observation[-30:, :, :]
    bright_pixels = np.where(bottom_after_left.max(axis=2) > 100)

    if len(bright_pixels[1]) > 0:
        player_x_left = int(np.mean(bright_pixels[1]))
        print(f"Player X position after moving LEFT: ~{player_x_left}")

    # 8. Save sample frames for visual inspection
    print("\n8. SAVING SAMPLE FRAMES")
    print("-" * 60)

    try:
        from PIL import Image

        for i, frame in enumerate(frames_data[:3]):
            img = Image.fromarray(frame)
            filename = f"debug_frame_{i}.png"
            img.save(filename)
            print(f"   Saved: {filename}")
    except ImportError:
        print("   PIL not available, skipping frame save")

    env.close()

    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)

if __name__ == "__main__":
    analyze_assault_game()
