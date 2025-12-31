#!/usr/bin/env python3
"""
Terminal Anki v3.1 - Deck System Integration
Updated main program to use deck-based learning
"""

import sqlite3
import subprocess
import sys
import os
import re
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import shutil
import tty
import termios

# Import deck system
from anki_package import DeckManager


# ==================== Path Helper ====================
def get_script_dir():
    """Get the directory where this script is located"""
    return Path(__file__).parent.absolute()


# ==================== Exceptions ====================
class QuitException(Exception):
    """Raised when user wants to quit (press q)"""
    pass


# ==================== ANSI Color Codes ====================
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"

    # Simplified color scheme: red, green, black/white only
    RED = "\033[31m"
    GREEN = "\033[32m"

    # Aliases for compatibility
    CYAN = ""  # Remove cyan
    YELLOW = ""  # Remove yellow
    BLUE = ""  # Remove blue
    MAGENTA = ""  # Remove magenta
    ITALIC = ""  # Remove italic

    BOLD_GREEN = "\033[1;32m"
    BOLD_RED = "\033[1;31m"

    # Compatibility aliases
    BOLD_BLUE = BOLD
    BOLD_CYAN = BOLD
    BOLD_YELLOW = BOLD


# ==================== Single Character Input ====================
class KeyPress:
    """Cross-platform single character input without Enter"""

    @staticmethod
    def getch():
        """Get a single character from user (Unix/macOS)"""
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    @staticmethod
    def wait_for_key(valid_keys=None, allow_quit=False):
        """
        Wait for a single keypress
        Args:
            valid_keys: list of valid keys (e.g., ['1','2','3','4'])
            allow_quit: if True, 'q' will raise QuitException
        Returns:
            The pressed key
        """
        while True:
            key = KeyPress.getch()

            # Handle Ctrl+C
            if key == '\x03':  # Ctrl+C
                raise KeyboardInterrupt

            # Handle quit key if allowed
            if allow_quit and key.lower() == 'q':
                raise QuitException()

            # If no validation needed, return any key
            if valid_keys is None:
                return key

            # Validate key
            if key in valid_keys:
                return key
            # Allow Enter/Return to count as any valid key (for backwards compat)
            elif key in ['\n', '\r']:
                if valid_keys:
                    return valid_keys[0]  # Default to first option
                return key


# ==================== Settings Manager ====================
class Settings:
    """Manages application settings"""

    DEFAULT_SETTINGS = {
        "new_cards_per_day": 20,        # 每天学习多少个新词
        "review_cards_per_day": 200,    # 每天最多复习多少个
        "show_phonetic": True,          # 是否显示音标
        "show_example": True,           # 是否显示例句
        "auto_play_audio": True,        # 是否自动播放音频
        "current_deck_id": None         # 当前学习的deck
    }

    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.settings = self.load_settings()

    def load_settings(self):
        """Load settings from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge with defaults to handle new settings
                    settings = self.DEFAULT_SETTINGS.copy()
                    settings.update(loaded)
                    return settings
            except Exception:
                return self.DEFAULT_SETTINGS.copy()
        return self.DEFAULT_SETTINGS.copy()

    def save_settings(self):
        """Save current settings to file"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=2, ensure_ascii=False)

    def get(self, key):
        """Get setting value"""
        return self.settings.get(key, self.DEFAULT_SETTINGS.get(key))

    def set(self, key, value):
        """Set setting value"""
        self.settings[key] = value
        self.save_settings()

    def show_menu(self):
        """Interactive settings menu"""
        while True:
            print("\n  Settings\n")

            print(f"  [1] New cards per day: {self.get('new_cards_per_day')}")
            print(f"  [2] Review cards per day: {self.get('review_cards_per_day')}")

            show_phonetic = "ON" if self.get('show_phonetic') else "OFF"
            print(f"  [3] Show phonetic: {Colors.GREEN if self.get('show_phonetic') else Colors.RED}{show_phonetic}{Colors.RESET}")

            show_example = "ON" if self.get('show_example') else "OFF"
            print(f"  [4] Show example: {Colors.GREEN if self.get('show_example') else Colors.RED}{show_example}{Colors.RESET}")

            auto_audio = "ON" if self.get('auto_play_audio') else "OFF"
            print(f"  [5] Auto audio: {Colors.GREEN if self.get('auto_play_audio') else Colors.RED}{auto_audio}{Colors.RESET}")

            print(f"  [0] Return\n")

            print(f"  > ", end='', flush=True)
            choice = KeyPress.wait_for_key(valid_keys=['0', '1', '2', '3', '4', '5'])
            print(f"{choice}")  # Echo the choice

            if choice == '0':
                break
            elif choice == '1':
                val = input(f"  新值 (当前: {self.get('new_cards_per_day')}) > ").strip()
                try:
                    self.set('new_cards_per_day', int(val))
                    print(f"  {Colors.GREEN}✓ 已保存{Colors.RESET}")
                except ValueError:
                    print(f"  {Colors.RED}✗ 无效输入{Colors.RESET}")
            elif choice == '2':
                val = input(f"  新值 (当前: {self.get('review_cards_per_day')}) > ").strip()
                try:
                    self.set('review_cards_per_day', int(val))
                    print(f"  {Colors.GREEN}✓ 已保存{Colors.RESET}")
                except ValueError:
                    print(f"  {Colors.RED}✗ 无效输入{Colors.RESET}")
            elif choice == '3':
                self.set('show_phonetic', not self.get('show_phonetic'))
                print(f"  {Colors.GREEN}✓ 已切换{Colors.RESET}")
            elif choice == '4':
                self.set('show_example', not self.get('show_example'))
                print(f"  {Colors.GREEN}✓ 已切换{Colors.RESET}")
            elif choice == '5':
                self.set('auto_play_audio', not self.get('auto_play_audio'))
                print(f"  {Colors.GREEN}✓ 已切换{Colors.RESET}")


# ==================== Formatter Class ====================
class Formatter:
    """Handles centered text formatting with ANSI styles"""

    @staticmethod
    def get_terminal_width():
        """Get current terminal width"""
        return shutil.get_terminal_size().columns

    @staticmethod
    def strip_ansi(text):
        """Remove ANSI codes for length calculation"""
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)

    @classmethod
    def print_centered(cls, text, style=None):
        """Print centered text with optional style"""
        width = cls.get_terminal_width()
        clean_text = cls.strip_ansi(text)
        padding = (width - len(clean_text)) // 2

        if style:
            print(" " * padding + style + text + Colors.RESET)
        else:
            print(" " * padding + text)

    @classmethod
    def print_separator(cls, char="─"):
        """Print a full-width separator"""
        width = cls.get_terminal_width()
        print(char * width)  # No color

    @classmethod
    def print_word(cls, word):
        """Print word in large, bold format"""
        print()
        cls.print_centered(word, Colors.BOLD)
        print()

    @classmethod
    def print_phonetic(cls, phonetic):
        """Print phonetic"""
        print()
        cls.print_centered(f"/{phonetic}/", None)

    @classmethod
    def print_meaning(cls, meaning):
        """Print meaning"""
        print()
        cls.print_centered(meaning, None)

    @classmethod
    def print_example(cls, example):
        """Print example"""
        print()
        cls.print_centered(f'"{example}"', None)
        print()


# ==================== SM-2 Scheduler Class ====================
class SM2Scheduler:
    """
    Implements the SuperMemo-2 spaced repetition algorithm

    Rating system:
    1 = Again (complete blackout, incorrect response)
    2 = Hard (correct response with serious difficulty)
    3 = Good (correct response with some difficulty)
    4 = Easy (perfect response)
    """

    @staticmethod
    def calculate_next_review(rating, interval, ease_factor, repetitions):
        """
        Calculate next review date based on SM-2 algorithm

        Args:
            rating: User rating (1-4)
            interval: Current interval in days
            ease_factor: Current ease factor (minimum 1.3)
            repetitions: Number of consecutive correct responses

        Returns:
            tuple: (new_interval, new_ease_factor, new_repetitions, next_review_date)
        """

        # Rating 1 (Again): Reset the card
        if rating == 1:
            new_interval = 0
            new_repetitions = 0
            new_ease_factor = max(1.3, ease_factor - 0.2)

        # Rating 2 (Hard): Small progression
        elif rating == 2:
            new_repetitions = repetitions + 1
            if new_repetitions == 1:
                new_interval = 1
            elif new_repetitions == 2:
                new_interval = 3
            else:
                new_interval = interval * ease_factor * 0.85
            new_ease_factor = max(1.3, ease_factor - 0.15)

        # Rating 3 (Good): Normal progression
        elif rating == 3:
            new_repetitions = repetitions + 1
            if new_repetitions == 1:
                new_interval = 1
            elif new_repetitions == 2:
                new_interval = 6
            else:
                new_interval = interval * ease_factor
            new_ease_factor = ease_factor

        # Rating 4 (Easy): Faster progression
        elif rating == 4:
            new_repetitions = repetitions + 1
            if new_repetitions == 1:
                new_interval = 4
            elif new_repetitions == 2:
                new_interval = 10
            else:
                new_interval = interval * ease_factor * 1.3
            new_ease_factor = ease_factor + 0.15

        else:
            raise ValueError(f"Invalid rating: {rating}. Must be 1-4.")

        # Calculate next review date
        next_review = datetime.now() + timedelta(days=new_interval)

        return (
            round(new_interval, 2),
            round(new_ease_factor, 2),
            new_repetitions,
            next_review
        )


# ==================== Audio Player ====================
class AudioPlayer:
    """Handles audio playback using macOS afplay"""

    @staticmethod
    def play(audio_path):
        """Play audio file using afplay"""
        if not audio_path or not os.path.exists(audio_path):
            return False

        try:
            # Play in background, don't wait
            subprocess.Popen(
                ['afplay', audio_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True
        except Exception:
            return False


# ==================== Main Application ====================
class TerminalAnki:
    """Main application controller with deck support"""

    def __init__(self, settings, script_dir):
        self.settings = settings
        self.script_dir = script_dir
        self.deck_manager = DeckManager(db_path=str(script_dir / "vocab.db"))
        self.formatter = Formatter()
        self.scheduler = SM2Scheduler()
        self.audio_player = AudioPlayer()
        self.current_deck_id = self.settings.get('current_deck_id')

        # Check if there are any decks
        decks = self.deck_manager.list_decks()
        if not decks:
            self.show_welcome_screen()

    def resolve_path(self, path_str):
        """Resolve path relative to script directory if not absolute"""
        path = Path(path_str)
        if path.is_absolute():
            return str(path)
        else:
            return str(self.script_dir / path)

    def show_welcome_screen(self):
        """Welcome screen for first-time users"""
        print("\n  No decks found.\n")

        print("  [1] Import COCA Basic 1000")
        print("  [2] Import from .apkg file")
        print("  [3] Skip")
        print()

        print(f"  > ", end='', flush=True)
        choice = KeyPress.wait_for_key(valid_keys=['1', '2', '3'])
        print(f"{choice}")  # Echo the choice

        if choice == '1':
            try:
                deck_id, cards = self.deck_manager.import_apkg(
                    str(self.script_dir / "decks/COCA_0001-1000.apkg"),
                    "COCA Basic 1-1000"
                )
                print(f"\n  {Colors.GREEN}Imported {cards} cards{Colors.RESET}\n")
                self.current_deck_id = deck_id
                self.settings.set('current_deck_id', deck_id)
            except FileNotFoundError:
                print(f"\n  Package not found\n")

        elif choice == '2':
            package_path = input(f"\n  Package path > ").strip()
            deck_name = input(f"  Deck name > ").strip()
            try:
                # Resolve path relative to script directory
                resolved_path = self.resolve_path(package_path)
                deck_id, cards = self.deck_manager.import_apkg(resolved_path, deck_name)
                print(f"\n  {Colors.GREEN}Imported {cards} cards{Colors.RESET}\n")
                self.current_deck_id = deck_id
                self.settings.set('current_deck_id', deck_id)
            except Exception as e:
                print(f"\n  {Colors.RED}Error: {e}{Colors.RESET}\n")

    def select_deck(self):
        """Deck selection menu"""
        decks = self.deck_manager.list_decks()

        if not decks:
            print(f"\n  No decks available\n")
            return None

        print("\n  Select Deck\n")

        for i, deck in enumerate(decks, 1):
            marker = " *" if deck['id'] == self.current_deck_id else ""
            print(f"  [{i}] {deck['name']}{marker}")
            print(f"      New: {deck['new_cards']} | Due: {deck['due_cards']}")
            print()

        print(f"  [0] Cancel\n")

        try:
            choice = int(input(f"  > ").strip())
            if choice == 0:
                return None
            if 1 <= choice <= len(decks):
                selected_deck = decks[choice - 1]
                self.current_deck_id = selected_deck['id']
                self.settings.set('current_deck_id', self.current_deck_id)
                print(f"\n  {Colors.GREEN}Selected{Colors.RESET}\n")
                return selected_deck['id']
        except (ValueError, IndexError):
            print(f"\n  Invalid\n")

        return None

    def wait_for_enter(self, prompt="[SPACE]", allow_quit=False):
        """Wait for user to press any key"""
        self.formatter.print_centered(prompt, None)
        try:
            KeyPress.wait_for_key(allow_quit=allow_quit)
        except (EOFError, KeyboardInterrupt, QuitException):
            raise

    def get_rating(self, allow_quit=False):
        """Get user rating for the card (single keypress, no Enter needed)"""
        print()
        self.formatter.print_centered(
            f"{Colors.RED}[1] Again  [2] Hard{Colors.RESET}  " +
            f"{Colors.GREEN}[3] Good  [4] Easy{Colors.RESET}",
            None
        )
        if allow_quit:
            self.formatter.print_centered("[q] Quit", None)
        print()

        width = self.formatter.get_terminal_width()
        prompt = "> "
        padding = (width - len(prompt)) // 2

        print(" " * padding + prompt, end='', flush=True)

        try:
            # Wait for valid key press (1, 2, 3, or 4)
            key = KeyPress.wait_for_key(valid_keys=['1', '2', '3', '4'], allow_quit=allow_quit)

            # Echo the key and move to next line
            print(f"{key}")

            return int(key)
        except (EOFError, KeyboardInterrupt, QuitException):
            print()  # New line before exit
            raise

    def review_card(self, card, allow_quit=False):
        """Review a single card"""
        # Separator between cards
        self.formatter.print_separator()

        # Show front (word only)
        print()
        self.formatter.print_word(card['word'])

        # Wait for user to think
        self.wait_for_enter(allow_quit=allow_quit)

        # Show back (phonetic, meaning, example)
        if self.settings.get('show_phonetic') and card['phonetic']:
            self.formatter.print_phonetic(card['phonetic'])

        self.formatter.print_meaning(card['meaning'])

        if self.settings.get('show_example') and card['example']:
            self.formatter.print_example(card['example'])

        # Get rating
        rating = self.get_rating(allow_quit=allow_quit)

        # Calculate next review using SM-2
        new_interval, new_ease, new_reps, next_review = self.scheduler.calculate_next_review(
            rating=rating,
            interval=card['interval'],
            ease_factor=card['ease_factor'],
            repetitions=card['repetitions']
        )

        # Determine card state
        if rating == 1:
            card_state = 'learning'
        elif new_reps < 2:
            card_state = 'learning'
        else:
            card_state = 'review'

        # Update database
        cursor = self.deck_manager.conn.cursor()
        cursor.execute("""
            UPDATE cards_v3
            SET interval = ?,
                ease_factor = ?,
                repetitions = ?,
                next_review_time = ?,
                last_reviewed_at = ?,
                card_state = ?,
                review_count = review_count + 1
            WHERE id = ?
        """, (
            new_interval,
            new_ease,
            new_reps,
            next_review.isoformat(),
            datetime.now().isoformat(),
            card_state,
            card['id']
        ))
        self.deck_manager.conn.commit()

        # Show feedback - minimal
        days = round(new_interval)
        if days > 0:
            color = Colors.GREEN if rating >= 3 else Colors.RED
            print(f"\n  {color}Next: {days}d{Colors.RESET}\n")
        else:
            print(f"\n  {Colors.RED}Soon{Colors.RESET}\n")

    def show_main_menu(self):
        """Show main menu and return user choice"""
        # Get current deck info if selected
        current_deck_name = "None"
        if self.current_deck_id:
            cursor = self.deck_manager.conn.cursor()
            cursor.execute("SELECT name FROM decks WHERE id = ?", (self.current_deck_id,))
            deck = cursor.fetchone()
            if deck:
                current_deck_name = deck['name']

        # Get deck statistics
        cursor = self.deck_manager.conn.cursor()
        if self.current_deck_id:
            cursor.execute("""
                SELECT
                    COUNT(*) as total,
                    SUM(CASE WHEN card_state = 'new' THEN 1 ELSE 0 END) as new,
                    SUM(CASE WHEN next_review_time <= datetime('now')
                        AND card_state != 'new' THEN 1 ELSE 0 END) as due
                FROM cards_v3
                WHERE deck_id = ?
            """, (self.current_deck_id,))
            stats = cursor.fetchone()
        else:
            stats = {'total': 0, 'new': 0, 'due': 0}

        print("\n")
        print(f"  Deck: {Colors.BOLD}{current_deck_name}{Colors.RESET}")
        print(f"  Total: {stats['total']} | New: {Colors.GREEN}{stats['new']}{Colors.RESET} | Due: {stats['due']}")
        print()

        print(f"  [1] Start Learning")
        print(f"  [2] Select Deck")
        print(f"  [3] Manage Decks")
        print(f"  [4] Settings")
        print(f"  [0] Exit")
        print()

        print(f"  > ", end='', flush=True)
        choice = KeyPress.wait_for_key(valid_keys=['0', '1', '2', '3', '4'])
        print(f"{choice}")  # Echo the choice
        return choice

    def start_study_session(self, allow_quit=False, loop=False):
        """Start a study session with current deck

        Args:
            allow_quit: Allow pressing 'q' to quit during session
            loop: If True, continuously loop through available cards
        """
        if not self.current_deck_id:
            print(f"\n  Please select a deck first!\n")
            input(f"  Press ENTER...")
            return

        while True:
            # Get cards for today from current deck
            new_limit = self.settings.get('new_cards_per_day')
            review_limit = self.settings.get('review_cards_per_day')

            cursor = self.deck_manager.conn.cursor()

            # Calculate how many new cards already learned today
            # Count cards that are in 'learning' state with low repetitions (likely new today)
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
            cursor.execute("""
                SELECT COUNT(*) as count FROM cards_v3
                WHERE deck_id = ?
                  AND card_state = 'learning'
                  AND repetitions <= 1
                  AND last_reviewed_at >= ?
            """, (self.current_deck_id, today_start))
            today_new_count = cursor.fetchone()['count']

            # Adjust new card limit based on today's progress
            remaining_new = max(0, new_limit - today_new_count)

            # Get new cards
            cursor.execute("""
                SELECT * FROM cards_v3
                WHERE deck_id = ? AND card_state = 'new'
                ORDER BY id ASC
                LIMIT ?
            """, (self.current_deck_id, remaining_new))
            new_cards = list(cursor.fetchall())

            # Get due cards
            now = datetime.now().isoformat()
            cursor.execute("""
                SELECT * FROM cards_v3
                WHERE deck_id = ?
                  AND card_state IN ('learning', 'review')
                  AND next_review_time <= ?
                ORDER BY next_review_time ASC
                LIMIT ?
            """, (self.current_deck_id, now, review_limit))
            due_cards = list(cursor.fetchall())

            total = len(new_cards) + len(due_cards)

            # No cards message - show daily summary
            if total == 0:
                # Get today's review count
                cursor = self.deck_manager.conn.cursor()
                today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat()

                cursor.execute("""
                    SELECT COUNT(*) as count FROM cards_v3
                    WHERE deck_id = ?
                      AND last_reviewed_at >= ?
                """, (self.current_deck_id, today_start))
                today_count = cursor.fetchone()['count']

                # Get tomorrow's due count
                tomorrow_end = (datetime.now() + timedelta(days=1)).replace(
                    hour=23, minute=59, second=59
                ).isoformat()

                cursor.execute("""
                    SELECT COUNT(*) as count FROM cards_v3
                    WHERE deck_id = ?
                      AND card_state IN ('learning', 'review')
                      AND next_review_time <= ?
                      AND next_review_time > ?
                """, (self.current_deck_id, tomorrow_end, now))
                tomorrow_count = cursor.fetchone()['count']

                # Check if there are more cards available
                cursor.execute("""
                    SELECT COUNT(*) as count FROM cards_v3
                    WHERE deck_id = ? AND card_state = 'new'
                """, (self.current_deck_id,))
                remaining_new_cards = cursor.fetchone()['count']

                print(f"\n  {Colors.GREEN}✓ All done for today!{Colors.RESET}\n")
                if today_count > 0:
                    print(f"  Reviewed: {today_count} cards")
                if tomorrow_count > 0:
                    print(f"  Tomorrow: {tomorrow_count} cards due")
                print()

                # Ask if user wants to continue learning
                if remaining_new_cards > 0:
                    print(f"  Available: {remaining_new_cards} new cards remaining\n")
                    print(f"  [1] Continue learning (+10 new cards)")
                    print(f"  [2] Continue learning (+20 new cards)")
                    print(f"  [0] Stop for today")
                    print()
                    print(f"  > ", end='', flush=True)

                    try:
                        choice = KeyPress.wait_for_key(valid_keys=['0', '1', '2'], allow_quit=allow_quit)
                        print(f"{choice}")  # Echo the choice

                        if choice == '1':
                            # Continue with 10 more cards
                            print(f"\n  {Colors.GREEN}Continuing with 10 more cards...{Colors.RESET}\n")
                            # Temporarily increase the limit for this session
                            cursor.execute("""
                                SELECT * FROM cards_v3
                                WHERE deck_id = ? AND card_state = 'new'
                                ORDER BY id ASC
                                LIMIT 10
                            """, (self.current_deck_id,))
                            new_cards = list(cursor.fetchall())
                            # Continue to the review loop below
                        elif choice == '2':
                            # Continue with 20 more cards
                            print(f"\n  {Colors.GREEN}Continuing with 20 more cards...{Colors.RESET}\n")
                            cursor.execute("""
                                SELECT * FROM cards_v3
                                WHERE deck_id = ? AND card_state = 'new'
                                ORDER BY id ASC
                                LIMIT 20
                            """, (self.current_deck_id,))
                            new_cards = list(cursor.fetchall())
                            # Continue to the review loop below
                        else:  # choice == '0' or quit
                            if not loop:
                                print(f"\n  Press ANY KEY...", end='', flush=True)
                                KeyPress.wait_for_key()
                                print()
                            return
                    except (QuitException, KeyboardInterrupt):
                        print()
                        return

                    # If user chose to continue, set total and continue to review loop
                    due_cards = []  # No due cards since we're in the "all done" branch
                    total = len(new_cards)
                    if total == 0:
                        print(f"\n  {Colors.RED}No more cards available{Colors.RESET}\n")
                        if not loop:
                            print(f"  Press ANY KEY...", end='', flush=True)
                            KeyPress.wait_for_key()
                            print()
                        return
                    # Fall through to the review loop below
                else:
                    # No more new cards available
                    if not loop:
                        print(f"  Press ANY KEY...", end='', flush=True)
                        KeyPress.wait_for_key()
                        print()
                    return

            # Mix new and review cards (interleave them)
            all_cards = []
            max_len = max(len(new_cards), len(due_cards))
            for i in range(max_len):
                if i < len(due_cards):
                    all_cards.append(due_cards[i])
                if i < len(new_cards):
                    all_cards.append(new_cards[i])

            # Review all cards
            reviewed_count = 0
            try:
                for idx, card in enumerate(all_cards, 1):
                    print(f"\n  [{idx}/{total}]")
                    self.review_card(card, allow_quit=allow_quit)
                    reviewed_count += 1
            except (QuitException, KeyboardInterrupt):
                # User quit - save and exit
                if reviewed_count > 0:
                    print(f"\n  {Colors.GREEN}Saved ({reviewed_count} cards reviewed){Colors.RESET}\n")
                else:
                    print(f"\n  {Colors.GREEN}Saved{Colors.RESET}\n")
                return

            # Session complete
            new_reviewed = sum(1 for c in all_cards[:reviewed_count] if c in new_cards)
            due_reviewed = reviewed_count - new_reviewed

            print(f"\n  {Colors.GREEN}✓ Session complete!{Colors.RESET}")
            print(f"  New: {new_reviewed} | Review: {due_reviewed}\n")

            # If not looping, exit
            if not loop:
                print(f"  Press ANY KEY...", end='', flush=True)
                KeyPress.wait_for_key()
                print()
                return

    def manage_decks(self):
        """Deck management menu"""
        while True:
            decks = self.deck_manager.list_decks()

            print("\n  Decks\n")

            if decks:
                for i, deck in enumerate(decks, 1):
                    print(f"  {i}. {deck['name']}")
                    print(f"     Total: {deck['total_cards']} | New: {deck['new_cards']} | Due: {deck['due_cards']}")
                    print()
            else:
                print(f"  No decks found.\n")

            print(f"  [1] Import")
            print(f"  [2] Export")
            print(f"  [3] Delete")
            print(f"  [4] Reset Progress")
            print(f"  [0] Return")
            print()

            print(f"  > ", end='', flush=True)
            choice = KeyPress.wait_for_key(valid_keys=['0', '1', '2', '3', '4'])
            print(f"{choice}")  # Echo the choice

            if choice == '0':
                break
            elif choice == '1':
                self.import_deck_menu()
            elif choice == '2':
                self.export_deck_menu()
            elif choice == '3':
                self.delete_deck_menu()
            elif choice == '4':
                self.reset_progress_menu()

    def import_deck_menu(self):
        """Import deck from .apkg file"""
        print("\n  Available packages in decks/:")
        try:
            packages = sorted((self.script_dir / "decks").glob("*.apkg"))
            for i, pkg in enumerate(packages[:10], 1):  # Show first 10
                print(f"    {i}. {pkg.name}")
            if len(packages) > 10:
                print(f"    ... and {len(packages) - 10} more")
        except:
            pass

        print()
        package_path = input(f"  {Colors.CYAN}Package path > {Colors.RESET}").strip()
        deck_name = input(f"  {Colors.CYAN}Deck name > {Colors.RESET}").strip()

        try:
            # Resolve path relative to script directory
            resolved_path = self.resolve_path(package_path)
            deck_id, cards = self.deck_manager.import_apkg(resolved_path, deck_name)
            if cards > 0:
                print(f"\n  {Colors.GREEN}✓ Imported {cards} cards!{Colors.RESET}\n")
            else:
                print(f"\n  {Colors.YELLOW}Deck already exists.{Colors.RESET}\n")
        except Exception as e:
            print(f"\n  {Colors.RED}✗ Error: {e}{Colors.RESET}\n")

        input(f"  {Colors.CYAN}Press ENTER...{Colors.RESET}")

    def export_deck_menu(self):
        """Export deck to .apkg file"""
        decks = self.deck_manager.list_decks()
        if not decks:
            print(f"\n  {Colors.YELLOW}No decks to export.{Colors.RESET}\n")
            input(f"  {Colors.CYAN}Press ENTER...{Colors.RESET}")
            return

        print("\n  Available decks:")
        for i, deck in enumerate(decks, 1):
            print(f"    {i}. {deck['name']} ({deck['total_cards']} cards)")

        print()
        try:
            choice = int(input(f"  {Colors.CYAN}Select deck > {Colors.RESET}").strip())
            if 1 <= choice <= len(decks):
                deck = decks[choice - 1]
                output_path = input(f"  {Colors.CYAN}Output path > {Colors.RESET}").strip()
                # Resolve path relative to script directory
                resolved_path = self.resolve_path(output_path)
                self.deck_manager.export_deck(deck['id'], resolved_path)
                print(f"\n  {Colors.GREEN}✓ Exported to {resolved_path}{Colors.RESET}\n")
        except Exception as e:
            print(f"\n  {Colors.RED}✗ Error: {e}{Colors.RESET}\n")

        input(f"  {Colors.CYAN}Press ENTER...{Colors.RESET}")

    def delete_deck_menu(self):
        """Delete a deck"""
        decks = self.deck_manager.list_decks()
        if not decks:
            print(f"\n  {Colors.YELLOW}No decks to delete.{Colors.RESET}\n")
            input(f"  {Colors.CYAN}Press ENTER...{Colors.RESET}")
            return

        print("\n  Select deck to delete:")
        for i, deck in enumerate(decks, 1):
            print(f"    {i}. {deck['name']}")

        print()
        try:
            choice = int(input(f"  {Colors.CYAN}Select deck > {Colors.RESET}").strip())
            if 1 <= choice <= len(decks):
                deck = decks[choice - 1]
                confirm = input(f"  {Colors.RED}Delete '{deck['name']}'? (yes/no) > {Colors.RESET}").strip().lower()
                if confirm == 'yes':
                    cursor = self.deck_manager.conn.cursor()
                    cursor.execute("DELETE FROM cards_v3 WHERE deck_id = ?", (deck['id'],))
                    cursor.execute("DELETE FROM decks WHERE id = ?", (deck['id'],))
                    self.deck_manager.conn.commit()
                    print(f"\n  {Colors.GREEN}✓ Deleted{Colors.RESET}\n")
                    if self.current_deck_id == deck['id']:
                        self.current_deck_id = None
                        self.settings.set('current_deck_id', None)
        except Exception as e:
            print(f"\n  {Colors.RED}✗ Error: {e}{Colors.RESET}\n")

        input(f"  {Colors.CYAN}Press ENTER...{Colors.RESET}")

    def reset_progress_menu(self):
        """Reset progress for a deck"""
        decks = self.deck_manager.list_decks()
        if not decks:
            print(f"\n  No decks to reset.\n")
            input(f"  Press ENTER...")
            return

        print("\n  Select deck to reset progress:")
        for i, deck in enumerate(decks, 1):
            reviewed = deck['total_cards'] - deck['new_cards']
            print(f"    {i}. {deck['name']}")
            print(f"       Reviewed: {reviewed} cards")

        print()
        try:
            choice = int(input(f"  > ").strip())
            if 1 <= choice <= len(decks):
                deck = decks[choice - 1]
                confirm = input(f"  {Colors.RED}Reset all progress for '{deck['name']}'? (yes/no) > {Colors.RESET}").strip().lower()
                if confirm == 'yes':
                    cursor = self.deck_manager.conn.cursor()
                    # Reset all cards to new state
                    cursor.execute("""
                        UPDATE cards_v3
                        SET card_state = 'new',
                            interval = 0,
                            ease_factor = 2.5,
                            repetitions = 0,
                            review_count = 0,
                            next_review_time = ?,
                            last_reviewed_at = NULL
                        WHERE deck_id = ?
                    """, (datetime.now().isoformat(), deck['id']))
                    self.deck_manager.conn.commit()

                    rows_affected = cursor.rowcount
                    print(f"\n  {Colors.GREEN}Reset {rows_affected} cards{Colors.RESET}\n")
        except Exception as e:
            print(f"\n  {Colors.RED}Error: {e}{Colors.RESET}\n")

        input(f"  Press ENTER...")

    def run(self, menu_mode=False):
        """Main application loop

        Args:
            menu_mode: If True, show menu. If False, start learning directly.
        """
        if not menu_mode:
            # Direct learning mode - loop until quit
            try:
                self.start_study_session(allow_quit=True, loop=True)
            except (KeyboardInterrupt, QuitException):
                print("\n")
            finally:
                self.deck_manager.close()
            return

        # Menu mode
        try:
            while True:
                choice = self.show_main_menu()

                if choice == '0':
                    print()
                    break

                elif choice == '1':
                    self.start_study_session()

                elif choice == '2':
                    self.select_deck()

                elif choice == '3':
                    self.manage_decks()

                elif choice == '4':
                    self.settings.show_menu()

        except KeyboardInterrupt:
            print("\n")

        finally:
            self.deck_manager.close()


# ==================== Entry Point ====================
def main():
    """Application entry point"""
    # Get script directory for data files
    script_dir = get_script_dir()

    parser = argparse.ArgumentParser(description='Terminal Anki - CLI Vocabulary Trainer')
    parser.add_argument('--config', default=None, help='Config file path')
    parser.add_argument('--menu', action='store_true', help='Show menu instead of starting learning directly')
    args = parser.parse_args()

    # Use script directory for config if not specified
    config_path = args.config if args.config else str(script_dir / 'config.json')

    settings = Settings(config_path)
    app = TerminalAnki(settings, script_dir)
    app.run(menu_mode=args.menu)


if __name__ == "__main__":
    main()
