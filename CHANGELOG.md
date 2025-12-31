# Changelog

All notable changes to Terminal Anki will be documented in this file.

## [1.0.0] - 2025-12-31

### Features

#### Core Functionality
- **Spaced Repetition**: SM-2 algorithm for optimal review scheduling
- **Deck System**: Support for multiple Anki decks (.apkg format)
- **Direct Learning Mode**: Start learning immediately without menu navigation
- **Minimal UI**: Clean interface with red/green/black-white colors only
- **Single-Key Navigation**: Fast menu navigation without pressing Enter

#### Learning Experience
- **Daily Limits**: Configurable new cards and review cards per day
- **Smart Scheduling**: Automatic tracking of daily learning progress
- **Continue Learning**: Option to exceed daily limits when finished
- **Session Stats**: Real-time feedback on new vs review cards
- **Progress Tracking**: Shows today's progress and tomorrow's due cards

#### Card Management
- **Import/Export**: Support for .apkg file format
- **Multiple Decks**: Switch between different vocabulary sets
- **Progress Reset**: Reset learning progress for any deck
- **Example Sentences**: Auto-fetch from Free Dictionary API (optional)

#### User Interface
- **Card Separators**: Visual separation between cards
- **Completion Summary**: Daily statistics when all cards are done
- **Quit Anytime**: Press 'q' or Ctrl+C to save and exit
- **Portable**: Run from anywhere, data stays in installation directory

#### Content Included
- **COCA Vocabulary**: 21 decks covering 20,200 most common English words
- **Word Details**: Phonetic transcription, meanings, and examples
- **Pre-populated**: Example sentences for 3000-5000 word range

### Technical
- **Python 3.6+**: Standard library only, no external dependencies
- **Cross-platform**: Works on macOS, Linux, and Windows
- **SQLite Database**: Reliable local data storage
- **Git Tracked**: Version control ready

### Installation
- Automated install scripts for macOS, Linux, and Windows
- Manual installation instructions
- PATH integration options

## [Unreleased]

### Planned Features
- Audio pronunciation support
- Custom deck creation from text files
- Statistics and learning analytics
- Configurable keyboard shortcuts
- Theme customization

---

**Version Format**: [Major.Minor.Patch]
- **Major**: Breaking changes
- **Minor**: New features (backward compatible)
- **Patch**: Bug fixes
