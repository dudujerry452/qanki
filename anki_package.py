#!/usr/bin/env python3
"""
Anki Package (.apkg) Format Support for Terminal Anki
Supports importing and exporting Anki packages
"""

import sqlite3
import json
import zipfile
import os
import tempfile
from pathlib import Path
from datetime import datetime
import shutil


class AnkiPackage:
    """
    Handles Anki package (.apkg) format

    .apkg format:
    - ZIP archive containing:
      - collection.anki2 (SQLite database)
      - media (JSON file mapping media files)
      - [media files]
    """

    def __init__(self, package_path=None):
        self.package_path = package_path
        self.temp_dir = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()

    def cleanup(self):
        """Clean up temporary files"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            self.temp_dir = None

    def extract_package(self):
        """
        Extract .apkg file to temporary directory
        Returns: path to extracted collection.anki2
        """
        if not self.package_path or not os.path.exists(self.package_path):
            raise FileNotFoundError(f"Package not found: {self.package_path}")

        # Create temp directory
        self.temp_dir = tempfile.mkdtemp(prefix='anki_pkg_')

        # Extract ZIP
        with zipfile.ZipFile(self.package_path, 'r') as zip_ref:
            zip_ref.extractall(self.temp_dir)

        collection_path = os.path.join(self.temp_dir, 'collection.anki2')
        if not os.path.exists(collection_path):
            raise ValueError("Invalid Anki package: collection.anki2 not found")

        return collection_path

    def read_cards(self):
        """
        Read cards from Anki package
        Returns: list of card dictionaries
        """
        collection_path = self.extract_package()

        conn = sqlite3.connect(collection_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Anki schema: notes table contains the actual content
        # cards table links to notes
        cursor.execute("""
            SELECT
                n.id as note_id,
                n.flds as fields,
                n.tags as tags,
                c.id as card_id,
                c.due as due,
                c.ivl as interval,
                c.factor as ease_factor,
                c.reps as repetitions,
                c.type as card_type
            FROM notes n
            LEFT JOIN cards c ON n.id = c.nid
        """)

        cards = []
        for row in cursor.fetchall():
            # Parse fields (separated by \x1f)
            fields = row['fields'].split('\x1f')

            card = {
                'note_id': row['note_id'],
                'card_id': row['card_id'],
                'tags': row['tags'],
                'due': row['due'],
                'interval': row['interval'],
                'ease_factor': row['ease_factor'] / 1000.0 if row['ease_factor'] else 2.5,
                'repetitions': row['repetitions'],
                'card_type': row['card_type']
            }

            # Detect format based on number of fields
            if len(fields) >= 4:
                # 4-field vocabulary format: Word | Phonetic | Meaning | Example
                card['word'] = fields[0]
                card['phonetic'] = fields[1]
                card['meaning'] = fields[2]
                card['example'] = fields[3]
            elif len(fields) >= 2:
                # 2-field generic format: Front | Back
                card['front'] = fields[0]
                card['back'] = fields[1]
            else:
                # Single field
                card['front'] = fields[0] if fields else ''
                card['back'] = ''

            card['fields'] = fields
            cards.append(card)

        conn.close()
        return cards

    @staticmethod
    def create_package(output_path, cards, deck_name="Terminal Anki Deck"):
        """
        Create an Anki package from cards

        Args:
            output_path: Path for output .apkg file
            cards: List of card dictionaries with keys:
                   - word, phonetic, meaning, example (or front, back)
            deck_name: Name of the deck
        """
        temp_dir = tempfile.mkdtemp(prefix='anki_create_')

        try:
            # Create collection.anki2
            collection_path = os.path.join(temp_dir, 'collection.anki2')
            conn = sqlite3.connect(collection_path)
            cursor = conn.cursor()

            # Create Anki schema (simplified)
            cursor.execute("""
                CREATE TABLE col (
                    id INTEGER PRIMARY KEY,
                    crt INTEGER NOT NULL,
                    mod INTEGER NOT NULL,
                    scm INTEGER NOT NULL,
                    ver INTEGER NOT NULL,
                    dty INTEGER NOT NULL,
                    usn INTEGER NOT NULL,
                    ls INTEGER NOT NULL,
                    conf TEXT NOT NULL,
                    models TEXT NOT NULL,
                    decks TEXT NOT NULL,
                    dconf TEXT NOT NULL,
                    tags TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE notes (
                    id INTEGER PRIMARY KEY,
                    guid TEXT NOT NULL,
                    mid INTEGER NOT NULL,
                    mod INTEGER NOT NULL,
                    usn INTEGER NOT NULL,
                    tags TEXT NOT NULL,
                    flds TEXT NOT NULL,
                    sfld TEXT NOT NULL,
                    csum INTEGER NOT NULL,
                    flags INTEGER NOT NULL,
                    data TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE cards (
                    id INTEGER PRIMARY KEY,
                    nid INTEGER NOT NULL,
                    did INTEGER NOT NULL,
                    ord INTEGER NOT NULL,
                    mod INTEGER NOT NULL,
                    usn INTEGER NOT NULL,
                    type INTEGER NOT NULL,
                    queue INTEGER NOT NULL,
                    due INTEGER NOT NULL,
                    ivl INTEGER NOT NULL,
                    factor INTEGER NOT NULL,
                    reps INTEGER NOT NULL,
                    lapses INTEGER NOT NULL,
                    left INTEGER NOT NULL,
                    odue INTEGER NOT NULL,
                    odid INTEGER NOT NULL,
                    flags INTEGER NOT NULL,
                    data TEXT NOT NULL
                )
            """)

            # Insert collection metadata
            now = int(datetime.now().timestamp())
            deck_id = 1
            model_id = 1

            decks = {
                str(deck_id): {
                    "id": deck_id,
                    "name": deck_name,
                    "desc": "",
                    "mod": now,
                    "collapsed": False
                }
            }

            models = {
                str(model_id): {
                    "id": model_id,
                    "name": "Basic",
                    "type": 0,
                    "flds": [
                        {"name": "Front", "ord": 0},
                        {"name": "Back", "ord": 1}
                    ],
                    "tmpls": [
                        {
                            "name": "Card 1",
                            "qfmt": "{{Front}}",
                            "afmt": "{{FrontSide}}\n\n<hr>\n\n{{Back}}"
                        }
                    ]
                }
            }

            cursor.execute("""
                INSERT INTO col VALUES (
                    1, ?, ?, 0, 11, 0, 0, 0, '{}', ?, ?, '{}', '{}'
                )
            """, (now, now, json.dumps(models), json.dumps(decks)))

            # Insert cards
            note_id = 1
            card_id = 1

            for card in cards:
                # Prepare fields (4-field format for vocabulary cards)
                if 'word' in card:
                    # Terminal Anki format: Word | Phonetic | Meaning | Example
                    word = card['word']
                    phonetic = card.get('phonetic', '')
                    meaning = card.get('meaning', '')
                    example = card.get('example', '')
                    fields = f"{word}\x1f{phonetic}\x1f{meaning}\x1f{example}"
                    sfld = word  # Sort field
                else:
                    # Generic format (2-field for backwards compatibility)
                    front = card.get('front', '')
                    back = card.get('back', '')
                    fields = f"{front}\x1f{back}"
                    sfld = front

                # Insert note
                cursor.execute("""
                    INSERT INTO notes VALUES (
                        ?, ?, ?, ?, -1, '', ?, ?, 0, 0, ''
                    )
                """, (note_id, f"guid{note_id}", model_id, now, fields, sfld))

                # Insert card
                interval = card.get('interval', 0)
                ease_factor = int(card.get('ease_factor', 2.5) * 1000)
                repetitions = card.get('repetitions', 0)

                cursor.execute("""
                    INSERT INTO cards VALUES (
                        ?, ?, ?, 0, ?, -1, 0, 0, 0, ?, ?, ?, 0, 0, 0, 0, 0, ''
                    )
                """, (card_id, note_id, deck_id, now, interval, ease_factor, repetitions))

                note_id += 1
                card_id += 1

            conn.commit()
            conn.close()

            # Create media file (empty for now)
            media_path = os.path.join(temp_dir, 'media')
            with open(media_path, 'w') as f:
                json.dump({}, f)

            # Create ZIP package
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(collection_path, 'collection.anki2')
                zipf.write(media_path, 'media')

            return output_path

        finally:
            # Cleanup
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)


class DeckManager:
    """Manages multiple decks in Terminal Anki"""

    def __init__(self, db_path="vocab.db"):
        self.db_path = db_path
        self.conn = None
        self.init_database()

    def init_database(self):
        """Initialize database with deck support"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        cursor = self.conn.cursor()

        # Create decks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS decks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                source_package TEXT,
                created_at TEXT NOT NULL,
                card_count INTEGER DEFAULT 0
            )
        """)

        # Update cards table to include deck_id
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cards_v3 (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deck_id INTEGER NOT NULL,
                word TEXT NOT NULL,
                phonetic TEXT,
                meaning TEXT NOT NULL,
                example TEXT,
                audio_path TEXT,
                card_state TEXT DEFAULT 'new',
                next_review_time TEXT NOT NULL,
                interval REAL DEFAULT 0,
                ease_factor REAL DEFAULT 2.5,
                repetitions INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                last_reviewed_at TEXT,
                review_count INTEGER DEFAULT 0,
                FOREIGN KEY (deck_id) REFERENCES decks(id)
            )
        """)

        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_deck_review
            ON cards_v3(deck_id, next_review_time, card_state)
        """)

        self.conn.commit()

    def create_deck(self, name, description="", source_package=None):
        """
        Create a new deck or return existing deck ID if name already exists

        Returns:
            deck_id: ID of created or existing deck
        """
        cursor = self.conn.cursor()

        # Check if deck already exists
        cursor.execute("SELECT id FROM decks WHERE name = ?", (name,))
        existing = cursor.fetchone()

        if existing:
            return existing['id']

        # Create new deck
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO decks (name, description, source_package, created_at)
            VALUES (?, ?, ?, ?)
        """, (name, description, source_package, now))

        self.conn.commit()
        return cursor.lastrowid

    def list_decks(self):
        """List all decks with statistics"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                d.*,
                COUNT(c.id) as total_cards,
                SUM(CASE WHEN c.card_state = 'new' THEN 1 ELSE 0 END) as new_cards,
                SUM(CASE WHEN c.next_review_time <= datetime('now')
                    AND c.card_state != 'new' THEN 1 ELSE 0 END) as due_cards
            FROM decks d
            LEFT JOIN cards_v3 c ON d.id = c.deck_id
            GROUP BY d.id
            ORDER BY d.created_at DESC
        """)

        return cursor.fetchall()

    def import_apkg(self, package_path, deck_name=None):
        """
        Import an Anki package as a new deck

        Args:
            package_path: Path to .apkg file
            deck_name: Optional deck name (uses package filename if not provided)

        Returns:
            (deck_id, cards_imported): Tuple of deck ID and number of cards imported
        """
        if deck_name is None:
            deck_name = Path(package_path).stem

        # Create or get existing deck
        deck_id = self.create_deck(
            name=deck_name,
            description=f"Imported from {Path(package_path).name}",
            source_package=package_path
        )

        # Check if deck already has cards
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM cards_v3 WHERE deck_id = ?", (deck_id,))
        existing_count = cursor.fetchone()['count']

        if existing_count > 0:
            print(f"  ⚠ Deck '{deck_name}' already has {existing_count} cards, skipping import")
            return (deck_id, 0)

        # Read cards from package
        with AnkiPackage(package_path) as pkg:
            cards = pkg.read_cards()

        # Import cards
        now = datetime.now().isoformat()

        for card in cards:
            # Handle both 4-field vocabulary format and 2-field generic format
            if 'word' in card:
                # 4-field vocabulary format: word, phonetic, meaning, example
                word = card['word']
                phonetic = card.get('phonetic', '')
                meaning = card.get('meaning', '')
                example = card.get('example', '')
            else:
                # 2-field generic format: front, back
                word = card.get('front', '')
                phonetic = ''
                meaning = card.get('back', '')
                example = ''

            cursor.execute("""
                INSERT INTO cards_v3
                (deck_id, word, phonetic, meaning, example, next_review_time, created_at,
                 interval, ease_factor, repetitions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                deck_id, word, phonetic, meaning, example, now, now,
                card.get('interval', 0),
                card.get('ease_factor', 2.5),
                card.get('repetitions', 0)
            ))

        # Update deck card count
        cursor.execute("""
            UPDATE decks SET card_count = ? WHERE id = ?
        """, (len(cards), deck_id))

        self.conn.commit()
        return (deck_id, len(cards))

    def export_deck(self, deck_id, output_path):
        """Export a deck as Anki package"""
        cursor = self.conn.cursor()

        # Get deck info
        cursor.execute("SELECT * FROM decks WHERE id = ?", (deck_id,))
        deck = cursor.fetchone()

        if not deck:
            raise ValueError(f"Deck {deck_id} not found")

        # Get cards
        cursor.execute("""
            SELECT * FROM cards_v3 WHERE deck_id = ?
        """, (deck_id,))

        cards = []
        for row in cursor.fetchall():
            cards.append({
                'word': row['word'],
                'phonetic': row['phonetic'],
                'meaning': row['meaning'],
                'example': row['example'],
                'interval': row['interval'],
                'ease_factor': row['ease_factor'],
                'repetitions': row['repetitions']
            })

        # Create package
        AnkiPackage.create_package(output_path, cards, deck['name'])
        return output_path

    def close(self):
        if self.conn:
            self.conn.close()


if __name__ == "__main__":
    # Demo usage
    print("Anki Package Format Support")
    print("=" * 50)

    # Example: Create a test package
    test_cards = [
        {
            'word': 'test',
            'phonetic': 'test',
            'meaning': 'a procedure for testing',
            'example': 'This is a test.'
        }
    ]

    output = "test_deck.apkg"
    AnkiPackage.create_package(output, test_cards, "Test Deck")
    print(f"✓ Created test package: {output}")
