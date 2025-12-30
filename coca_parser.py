#!/usr/bin/env python3
"""
COCA Vocabulary Parser
Parses COCA vocabulary markdown files
"""

import re


class COCAParser:
    """Parse COCA vocabulary markdown files"""

    @staticmethod
    def parse_vocabulary_file(file_path):
        """
        Parse a COCA vocabulary markdown file
        Returns list of vocabulary entries
        """
        entries = []

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Look for word entry (format: "1 the" or "2 be")
            if line and line[0].isdigit():
                parts = line.split(' ', 1)
                if len(parts) == 2:
                    word = parts[1].strip()

                    # Next line should have phonetics
                    if i + 1 < len(lines):
                        phonetic_line = lines[i + 1].strip()
                        # Extract first phonetic (usually UK)
                        phonetic_match = re.search(r'\[([^\]]+)\]', phonetic_line)
                        phonetic = phonetic_match.group(1) if phonetic_match else ''
                    else:
                        phonetic = ''

                    # Next line should have meaning
                    if i + 2 < len(lines):
                        meaning_line = lines[i + 2].strip()
                        # Extract meaning (remove markdown and extra brackets)
                        meaning_line = meaning_line.lstrip('- ')
                        # Get first meaning group
                        meaning_match = re.search(r'\["([^"]+)"', meaning_line)
                        if meaning_match:
                            meanings = meaning_match.group(1).split('","')
                            # Take first 2-3 meanings
                            meaning = '；'.join(meanings[:3])
                        else:
                            meaning = 'No definition available'

                        # Extract part of speech
                        pos_match = re.match(r'(.+?)\[', meaning_line)
                        pos = pos_match.group(1).strip() if pos_match else ''
                        if pos:
                            meaning = f"{pos} {meaning}"
                    else:
                        meaning = 'No definition available'

                    entries.append({
                        'word': word,
                        'phonetic': phonetic,
                        'meaning': meaning,
                        'example': ''  # COCA has no example sentences
                    })

            i += 1

        return entries
