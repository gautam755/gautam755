# Virus Invasion: Human Body Edition (3D-Style)

Educational action-strategy game built with Python + Pygame and a perspective 3D-style renderer.

## Run locally

```bash
python -m pip install pygame
python src/main.py
```

## Controls

- Move: `WASD` / Arrow Keys
- Depth movement (3D lane): `Z` (near) / `X` (far)
- Basic Attack (Antibody): Left Mouse
- Phagocytosis: `E`
- Immune Boost: `Q`
- Cytokine Storm (ultimate): `R`
- Pause: `P`
- Menu/Game Over Confirm: `Enter`
- Quiz answers: `1`,`2`,`3`

## 3D Features

- Camera + perspective projection (`src/renderer3d.py`)
- Depth-sorted drawing for player, pathogens, projectiles
- 3D bloodstream tunnel effect
- Z-axis combat range for close-contact immune actions

## Put it online (web build)

You can publish it in browser using `pygbag`:

```bash
python -m pip install pygbag
python -m pygbag src
```

Then deploy the generated `build/web` folder to Netlify, Vercel, GitHub Pages, or itch.io.

## Educational systems

- Six organ systems with biology popups and infection consequences
- Graph-based infection spread and mutation waves
- Boss quizzes for immune-learning boosts
