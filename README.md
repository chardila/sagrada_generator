# Sagrada Card Generator

A Python-based card generator for creating print-and-play (PnP) cards for the Sagrada board game. This tool generates professional-quality PNG images with precise layouts and 300 DPI resolution suitable for printing.

## Features

- 🎨 **Professional Print Quality**: 300 DPI output (90×80 mm cards)
- 🎲 **Complete Tile System**: Support for numbered dice (1-6) and colored constraint tiles
- 📐 **Precise Layout**: 4×5 grid positioning with proper spacing
- 🎯 **Difficulty Indicators**: Visual ball system for card difficulty rating
- 🖋️ **Custom Typography**: UncialAntiqua font for authentic card styling
- 📦 **Batch Processing**: Generate multiple cards from a single input file

## Project Origin

This project evolved from a [BoardGameGeek PowerShell script](https://boardgamegeek.com/filepage/219948/sagrada-card-generator), was [migrated to Python](https://gitlab.com/jirsis/sagrada-generator), and enhanced with additional features. The millimetre-based layout and the text-positioning fix were adapted from the [pabnas/sagrada_generator](https://github.com/pabnas/sagrada_generator) fork. It includes the complete collection of Sagrada promos and packs as listed in this [BGG reference](https://boardgamegeek.com/thread/2737742/list-all-sagrada-promos-and-packs).

## Requirements

- Python 3.11+
- PIL/Pillow library

## Testing

To run the unit and integration tests:

1.  **Install test dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run tests using pytest**:
    ```bash
    pytest
    ```

3.  **Run specific test file**:
    ```bash
    pytest test_sagrada_generator.py
    ```

## Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd sagrada_generator
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify required assets** are present in `assets/`:
   ```
   assets/
   ├── UncialAntiqua-Regular.ttf    # Font file
   ├── 1.png, 2.png ... 6.png      # Dice tiles
   ├── R.png, G.png, B.png, P.png, Y.png, W.png, A.png  # Color/extra tiles
   └── O.png                        # Difficulty balls
   ```

## Usage

### Basic Usage

Generate all cards defined in `card.txt`:

```bash
python sagrada_generator.py
```

This creates a `sagrada_output/` directory with PNG files for each card.

### Command-line options

```bash
python sagrada_generator.py [card_file] [-o OUTPUT_DIR] [--font FONT.ttf] [--assets ASSETS_DIR]
```

| Option | Default | Description |
|--------|---------|-------------|
| `card_file` | `card.txt` | Card definition file |
| `-o`, `--output` | `sagrada_output` | Output directory |
| `--font` | `assets/UncialAntiqua-Regular.ttf` | Font used for card names |
| `--assets` | `assets/` | Directory with the tile PNGs |

Example:

```bash
python sagrada_generator.py my_cards.txt -o my_output
```

On a validation error the message is printed to stderr and the exit code is 1.

## Card Format Specification

Each card in `card.txt` follows a 7-line format:

```
Vitraux          ← Card name (displayed on card)
5                ← Difficulty (1-6 balls)
3wrw2            ← Row 1: 5 characters
wg6pw            ← Row 2: 5 characters
yw1wb            ← Row 3: 5 characters
w5w4w            ← Row 4: 5 characters
1A               ← Output filename (without .png)
```

### Character Mapping

| Character | Tile Type | Image File |
|-----------|-----------|------------|
| `1`-`6`   | Numbered dice | `1.png` - `6.png` |
| `w`       | White/empty space | `W.png` |
| `a`       | Extra tile (used by some promo cards) | `A.png` |
| `r`       | Red constraint | `R.png` |
| `g`       | Green constraint | `G.png` |
| `b`       | Blue constraint | `B.png` |
| `p`       | Purple constraint | `P.png` |
| `y`       | Yellow constraint | `Y.png` |

### Example Card Definition

```
Aurora Sagradis
4
2g3r6
y1b4p
5w2g1
p6y3b
aurora_sagradis
```

This creates a card named "Aurora Sagradis" with difficulty 4, saves as `aurora_sagradis.png`.

## File Structure

```
sagrada_generator/
├── sagrada_generator.py           # Generator script and CLI
├── card.txt                       # Card definitions
├── requirements.txt               # Python dependencies
├── test_sagrada_generator.py      # Unit tests
├── test_smoke.py                  # End-to-end smoke test
├── minitourney_rules/             # Mini-tournament rules images
├── .github/workflows/             # CI (pytest on push and pull requests)
├── assets/                        # Font and tile images
│   ├── UncialAntiqua-Regular.ttf
│   ├── {1-6}.png                  # Dice
│   ├── {R,G,B,P,Y,W,A}.png        # Color/extra tiles
│   └── O.png                      # Difficulty ball
└── sagrada_output/               # Generated cards (created at runtime)
```

## Technical Specifications

- **Card Dimensions**: 90×80 mm at 300 DPI (1063×945 pixels), no bleed
- **Print Resolution**: 300 DPI
- **Grid Layout**: 4 rows × 5 columns, centered horizontally
- **Layout units**: defined in millimetres (class constants in `CardGenerator`) and converted to pixels at 300 DPI
- **Tiles**: 15.4 mm squares (182 px) with a 2 mm gap and a 2 mm top margin; tile PNGs of any other size are resized to fit, so they should be square
- **Typography**: 42px UncialAntiqua, white, centered by its visible bounding box and placed 3 mm below the grid
- **Difficulty balls**: right-aligned to the grid and vertically centered on the card name
- **Output Format**: PNG with embedded DPI metadata

## Troubleshooting

### Common Issues

**Missing asset files**: Ensure all PNG assets (1-6.png, R.png, G.png, etc.) are in `assets/` (or the directory given with `--assets`).

**Font not found**: Verify `assets/UncialAntiqua-Regular.ttf` exists or pass `--font`.

**Running from another directory**: the default assets and `card.txt` are resolved relative to the script, so it can be run from any working directory (output goes to `sagrada_output/` in the current one).

**Permission errors**: Check write permissions for the output directory.

**Invalid card format**: Ensure each card has exactly 7 lines and grid rows have 5 characters each.

### Error Messages

All errors are raised as `CardGenerationError` and name the offending card:

- `difficulty must be a number`: the second line of a card is not an integer
- `invalid row '...'`: a grid row is not exactly 5 valid tile characters
- `missing output filename` / `duplicate output filename`: the last line of a card is empty or already used by another card (each file name must be unique, otherwise one card would overwrite the other)
- `IOError opening tile image`: missing PNG asset file
- `Error loading font`: missing or corrupted font file

## Contributing

When adding new cards:
1. Follow the 7-line format exactly, with a unique output filename
2. Test with a small batch before adding many cards
3. Verify all referenced tile characters have corresponding PNG assets
4. Use descriptive but concise card names

## License

This project builds upon community contributions from BoardGameGeek and GitLab. Please respect the original creators' work and any applicable game licensing.

