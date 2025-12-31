# Terminal Anki

A minimal CLI vocabulary learning application using spaced repetition (SM-2 algorithm).

## Installation

### Option 1: Add to PATH (Recommended)

Add the qanki directory to your PATH to run from anywhere:

```bash
# Add to ~/.zshrc or ~/.bashrc
export PATH="$PATH:$HOME/qanki"

# Reload shell
source ~/.zshrc  # or source ~/.bashrc

# Now you can run from anywhere
anki              # Start learning
anki --menu       # Show menu
```

### Option 2: Create Symlink

```bash
# Create symlink in /usr/local/bin (adjust path as needed)
ln -s ~/qanki/anki /usr/local/bin/anki

# Now you can run from anywhere
anki
```

### Option 3: Run Directly

```bash
# From project directory
cd ~/qanki
./anki

# Or with full path
~/qanki/anki
```

## Quick Start

```bash
# Start learning immediately
anki

# Show menu (for deck management and settings)
anki --menu
```

**Note**: All data (vocab.db, config.json, decks/) is stored in the qanki directory, regardless of where you run the command.

## Features

- **Direct Learning Mode**: Run and start learning immediately
- **Spaced Repetition**: SM-2 algorithm for optimal review scheduling
- **Deck System**: Import and manage multiple Anki decks (.apkg format)
- **Minimal UI**: Clean interface with red/green/black-white colors only
- **Single-Key Input**: Fast navigation without pressing Enter
- **Instant Quit**: Press `q` or `Ctrl+C` to save and exit anytime

## Learning Controls

| Key | Function |
|-----|----------|
| `Space` | Flip card (show answer) |
| `1` | Again (forgot completely) |
| `2` | Hard (difficult recall) |
| `3` | Good (correct with effort) |
| `4` | Easy (perfect recall) |
| `q` | Quit and save |
| `Ctrl+C` | Quit and save |

## Rating System

| Rating | Next Review | Description |
|--------|-------------|-------------|
| 1 (Again) | Soon | Reset progress, relearn |
| 2 (Hard) | 1-3 days | Weak recall, reduced interval |
| 3 (Good) | 6+ days | Normal mastery, algorithm progression |
| 4 (Easy) | 10+ days | Perfect recall, accelerated interval |

## Menu Mode

```bash
python3 terminal_anki.py --menu
```

**Main Menu**:
- `[1]` Start Learning
- `[2]` Select Deck
- `[3]` Manage Decks (Import/Export/Delete/Reset)
- `[4]` Settings
- `[0]` Exit

**Settings**:
- New cards per day (default: 20)
- Review cards per day (default: 200)
- Show phonetic (default: ON)
- Show example (default: ON)
- Auto play audio (default: ON)

## Importing Decks

1. Place `.apkg` files in the `decks/` folder
2. Run `python3 terminal_anki.py --menu`
3. Select `[3] Manage Decks` → `[1] Import`
4. Enter package path and deck name

## File Structure

```
qanki/
├── terminal_anki.py        # Main application
├── anki_package.py         # Deck manager (.apkg import/export)
├── coca_parser.py          # COCA vocabulary parser
├── .gitignore              # Git ignore rules
├── QUICK_REFERENCE.md      # Quick reference guide
├── decks/                  # .apkg packages folder
│   ├── COCA_0001-1000.apkg
│   ├── COCA_1001-2000.apkg
│   └── ...
└── coca-vocabulary-20000/  # COCA source data (optional)
```

## Dependencies

- Python 3.6+
- Standard library only (no external packages required)

## Data Safety

- ✅ Auto-save after each card rating
- ✅ Progress saved to SQLite database
- ✅ Export decks as `.apkg` for backup
- ✅ Settings saved to `config.json`

## Credits

### COCA Vocabulary Database

The COCA vocabulary decks included in this project are based on:
- **Source**: [coca-vocabulary-20000](https://github.com/llt22/coca-vocabulary-20000)
- **Author**: llt22
- **License**: MIT License
- **Description**: 20,000 most common English words from the Corpus of Contemporary American English (COCA)

We thank the original author for making this valuable resource available under an open license.

### Example Sentences

Example sentences are fetched from the [Free Dictionary API](https://dictionaryapi.dev/), a free and open-source dictionary API.

## License

MIT License - see [LICENSE](LICENSE) file for details.

This project includes third-party content under the MIT License. See the LICENSE file for full attribution.

## Version

v3.3 - Direct Learning Mode with Quit Support
