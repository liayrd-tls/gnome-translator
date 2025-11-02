"""Database layer for storing saved translations."""

import sqlite3
import os
import csv
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict


class Database:
    """Handles all database operations for saved translations."""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize database connection.

        Args:
            db_path: Path to SQLite database file. If None, uses default location.
        """
        if db_path is None:
            # Use XDG_DATA_HOME or fallback to ~/.local/share
            data_home = os.environ.get('XDG_DATA_HOME',
                                      os.path.join(Path.home(), '.local', 'share'))
            app_dir = os.path.join(data_home, 'gnome-translator')
            os.makedirs(app_dir, exist_ok=True)
            db_path = os.path.join(app_dir, 'translations.db')

        self.db_path = db_path
        self.conn = None
        self._connect()
        self._create_tables()

    def _connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Access columns by name

    def _create_tables(self):
        """Create database tables if they don't exist."""
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_text TEXT NOT NULL,
                translated_text TEXT NOT NULL,
                source_lang TEXT,
                target_lang TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT
            )
        ''')

        # Create index for faster searches
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_original_text
            ON words(original_text)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_created_at
            ON words(created_at DESC)
        ''')

        self.conn.commit()

    def save_word(self, original: str, translated: str,
                  source_lang: Optional[str] = None,
                  target_lang: Optional[str] = None,
                  notes: Optional[str] = None) -> int:
        """Save a translation to the database.

        Args:
            original: Original text
            translated: Translated text
            source_lang: Source language code (e.g., 'en')
            target_lang: Target language code (e.g., 'ru')
            notes: Optional user notes

        Returns:
            ID of the saved word
        """
        cursor = self.conn.cursor()

        cursor.execute('''
            INSERT INTO words (original_text, translated_text, source_lang,
                             target_lang, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (original, translated, source_lang, target_lang, notes))

        self.conn.commit()
        return cursor.lastrowid

    def get_all_words(self, limit: Optional[int] = None) -> List[Dict]:
        """Get all saved translations, ordered by most recent.

        Args:
            limit: Maximum number of words to return

        Returns:
            List of dictionaries containing word data
        """
        cursor = self.conn.cursor()

        query = 'SELECT * FROM words ORDER BY created_at DESC'
        if limit:
            query += f' LIMIT {limit}'

        cursor.execute(query)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def search_words(self, search_term: str) -> List[Dict]:
        """Search for translations by original or translated text.

        Args:
            search_term: Text to search for

        Returns:
            List of matching translations
        """
        cursor = self.conn.cursor()

        cursor.execute('''
            SELECT * FROM words
            WHERE original_text LIKE ? OR translated_text LIKE ?
            ORDER BY created_at DESC
        ''', (f'%{search_term}%', f'%{search_term}%'))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def delete_word(self, word_id: int) -> bool:
        """Delete a translation by ID.

        Args:
            word_id: ID of the word to delete

        Returns:
            True if deleted, False if not found
        """
        cursor = self.conn.cursor()

        cursor.execute('DELETE FROM words WHERE id = ?', (word_id,))
        self.conn.commit()

        return cursor.rowcount > 0

    def update_notes(self, word_id: int, notes: str) -> bool:
        """Update notes for a saved translation.

        Args:
            word_id: ID of the word
            notes: New notes text

        Returns:
            True if updated, False if not found
        """
        cursor = self.conn.cursor()

        cursor.execute('UPDATE words SET notes = ? WHERE id = ?',
                      (notes, word_id))
        self.conn.commit()

        return cursor.rowcount > 0

    def get_word_by_id(self, word_id: int) -> Optional[Dict]:
        """Get a specific translation by ID.

        Args:
            word_id: ID of the word

        Returns:
            Dictionary containing word data, or None if not found
        """
        cursor = self.conn.cursor()

        cursor.execute('SELECT * FROM words WHERE id = ?', (word_id,))
        row = cursor.fetchone()

        return dict(row) if row else None

    def word_exists(self, original: str, translated: str) -> bool:
        """Check if a translation already exists.

        Args:
            original: Original text
            translated: Translated text

        Returns:
            True if exists, False otherwise
        """
        cursor = self.conn.cursor()

        cursor.execute('''
            SELECT COUNT(*) FROM words
            WHERE original_text = ? AND translated_text = ?
        ''', (original, translated))

        count = cursor.fetchone()[0]
        return count > 0

    def get_statistics(self) -> Dict:
        """Get database statistics.

        Returns:
            Dictionary with statistics (total words, languages used, etc.)
        """
        cursor = self.conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM words')
        total_words = cursor.fetchone()[0]

        cursor.execute('''
            SELECT target_lang, COUNT(*) as count
            FROM words
            WHERE target_lang IS NOT NULL
            GROUP BY target_lang
            ORDER BY count DESC
        ''')
        languages = cursor.fetchall()

        return {
            'total_words': total_words,
            'languages': [dict(lang) for lang in languages]
        }

    def export_to_csv(self, file_path: str) -> bool:
        """Export saved words to CSV file.

        Args:
            file_path: Path to save CSV file

        Returns:
            True if export succeeded, False otherwise
        """
        try:
            words = self.get_all_words()

            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                if not words:
                    # Write header only
                    writer = csv.writer(f)
                    writer.writerow(['Original', 'Translation', 'Source Lang',
                                   'Target Lang', 'Date', 'Notes'])
                    return True

                # Write header and data
                fieldnames = ['original_text', 'translated_text', 'source_lang',
                            'target_lang', 'created_at', 'notes']
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writerow({
                    'original_text': 'Original',
                    'translated_text': 'Translation',
                    'source_lang': 'Source Lang',
                    'target_lang': 'Target Lang',
                    'created_at': 'Date',
                    'notes': 'Notes'
                })

                for word in words:
                    writer.writerow({
                        'original_text': word['original_text'],
                        'translated_text': word['translated_text'],
                        'source_lang': word['source_lang'] or '',
                        'target_lang': word['target_lang'] or '',
                        'created_at': word['created_at'],
                        'notes': word['notes'] or ''
                    })

            print(f"Exported {len(words)} words to {file_path}")
            return True

        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False

    def export_to_json(self, file_path: str) -> bool:
        """Export saved words to JSON file.

        Args:
            file_path: Path to save JSON file

        Returns:
            True if export succeeded, False otherwise
        """
        try:
            words = self.get_all_words()

            export_data = {
                'exported_at': datetime.now().isoformat(),
                'total_words': len(words),
                'words': words
            }

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)

            print(f"Exported {len(words)} words to {file_path}")
            return True

        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            return False

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


if __name__ == '__main__':
    # Test the database
    db = Database(':memory:')  # Use in-memory database for testing

    # Save some test words
    id1 = db.save_word('hello', 'привет', 'en', 'ru')
    id2 = db.save_word('goodbye', 'до свидания', 'en', 'ru')
    id3 = db.save_word('thank you', 'спасибо', 'en', 'ru')

    print("Saved words:")
    for word in db.get_all_words():
        print(f"  {word['original_text']} → {word['translated_text']}")

    print("\nSearch for 'hello':")
    for word in db.search_words('hello'):
        print(f"  {word['original_text']} → {word['translated_text']}")

    print("\nStatistics:")
    stats = db.get_statistics()
    print(f"  Total words: {stats['total_words']}")

    db.close()
