# WLM.py — Terminal Lily Bouquet

Animated 3D lily bouquet that runs in the terminal (ANSI truecolor). Pure Python, no external dependencies. Renders a rotating bouquet of lilies and buds using custom 3D projection, depth buffer, and character-based shading.

## Features
3D rendering in the terminal — custom perspective projection, z-buffer, and soft anti-aliasing using ASCII/Unicode characters
Animated bouquet — 7 lilies (4 regular + 3 accent) and 3 buds that gradually bloom
Realistic petals — curved petals with midrib, freckles, throat gradient, and shimmer
Stamens & anthers — animated stamens with pulsing anthers
Foliage — cone of radiating stems + arching lance-shaped leaves with sway
Ambient effects — twinkling stars, floating hearts, sparkles, and drifters
4 color palettes — stargazer, white, tiger, violet
Reveal message — optional text message that appears at the bottom with a glow effect
Configurable frame rate — 60/30 FPS

## Requirements
Python 3.8+ and a terminal that supports 24-bit truecolor ANSI escape codes (iTerm2, Windows Terminal, GNOME Terminal, Kitty, Alacritty, VS Code terminal, etc.).

## Run Locally
python wlm.py

## Configuration
Edit the constants at the top of wlm.py:

python
MESSAGE = ""              # text shown at the bottom (e.g. "Happy Valentine's!")
PALETTE = "stargazer"     # stargazer, white, tiger, violet
ROTATION_SPEED = 0.35     # rotation speed (radians/sec)
USE_DARK_BG = True        # dark terminal background
FPS = 30                  # target frames per second

## License
Free to use and modify. Enjoy! 🌷

