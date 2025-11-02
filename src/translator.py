"""Translation service using Google Translate API."""

from typing import Optional, Dict, Tuple
from googletrans import Translator, LANGUAGES
import time


class TranslationService:
    """Wrapper for translation API with caching and error handling."""

    def __init__(self, default_target_lang: str = 'en'):
        """Initialize translation service.

        Args:
            default_target_lang: Default target language code (e.g., 'en', 'ru')
        """
        self.translator = Translator()
        self.default_target_lang = default_target_lang
        self._cache = {}  # Simple in-memory cache
        self._cache_timeout = 300  # Cache for 5 minutes

    def translate(self, text: str, target_lang: Optional[str] = None,
                  source_lang: str = 'auto') -> Dict:
        """Translate text to target language.

        Args:
            text: Text to translate
            target_lang: Target language code. If None, uses default.
            source_lang: Source language code. 'auto' for auto-detection.

        Returns:
            Dictionary with translation results:
            {
                'original': str,
                'translated': str,
                'source_lang': str,
                'target_lang': str,
                'pronunciation': Optional[str],
                'confidence': Optional[float]
            }

        Raises:
            Exception: If translation fails
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        if target_lang is None:
            target_lang = self.default_target_lang

        # Check cache
        cache_key = f"{text}:{source_lang}:{target_lang}"
        if cache_key in self._cache:
            cached_result, timestamp = self._cache[cache_key]
            if time.time() - timestamp < self._cache_timeout:
                return cached_result

        try:
            # Perform translation
            result = self.translator.translate(
                text,
                src=source_lang,
                dest=target_lang
            )

            translation_result = {
                'original': text,
                'translated': result.text,
                'source_lang': result.src,
                'target_lang': result.dest,
                'pronunciation': getattr(result, 'pronunciation', None),
                'confidence': None  # googletrans doesn't provide confidence
            }

            # Cache the result
            self._cache[cache_key] = (translation_result, time.time())

            return translation_result

        except Exception as e:
            raise Exception(f"Translation failed: {str(e)}")

    def detect_language(self, text: str) -> Dict:
        """Detect the language of text.

        Args:
            text: Text to detect language for

        Returns:
            Dictionary with detection results:
            {
                'lang': str,
                'confidence': Optional[float],
                'language_name': str
            }
        """
        try:
            detection = self.translator.detect(text)
            lang_code = detection.lang
            lang_name = LANGUAGES.get(lang_code, lang_code)

            return {
                'lang': lang_code,
                'confidence': detection.confidence,
                'language_name': lang_name
            }
        except Exception as e:
            raise Exception(f"Language detection failed: {str(e)}")

    def get_supported_languages(self) -> Dict[str, str]:
        """Get all supported languages.

        Returns:
            Dictionary mapping language codes to language names
        """
        return LANGUAGES.copy()

    def set_default_target_language(self, lang_code: str):
        """Set the default target language.

        Args:
            lang_code: Language code (e.g., 'en', 'ru', 'es')

        Raises:
            ValueError: If language code is not supported
        """
        if lang_code not in LANGUAGES:
            raise ValueError(f"Unsupported language code: {lang_code}")

        self.default_target_lang = lang_code

    def clear_cache(self):
        """Clear the translation cache."""
        self._cache.clear()

    def get_language_name(self, lang_code: str) -> str:
        """Get the full name of a language from its code.

        Args:
            lang_code: Language code (e.g., 'en', 'ru')

        Returns:
            Language name (e.g., 'english', 'russian')
        """
        return LANGUAGES.get(lang_code, lang_code)

    def format_language_pair(self, source_lang: str, target_lang: str) -> str:
        """Format a language pair for display.

        Args:
            source_lang: Source language code
            target_lang: Target language code

        Returns:
            Formatted string like "en → ru" or "English → Russian"
        """
        return f"{source_lang} → {target_lang}"

    def is_translation_needed(self, text: str, target_lang: Optional[str] = None) -> bool:
        """Check if translation is needed (source lang != target lang).

        Args:
            text: Text to check
            target_lang: Target language code

        Returns:
            True if translation is needed, False if source and target are the same
        """
        if target_lang is None:
            target_lang = self.default_target_lang

        try:
            detected = self.detect_language(text)
            return detected['lang'] != target_lang
        except:
            # If detection fails, assume translation is needed
            return True


class TranslationError(Exception):
    """Custom exception for translation errors."""
    pass


class LanguageNotSupportedError(TranslationError):
    """Exception raised when a language is not supported."""
    pass


class NetworkError(TranslationError):
    """Exception raised when network request fails."""
    pass


if __name__ == '__main__':
    # Test the translation service
    service = TranslationService(default_target_lang='ru')

    print("Testing translation service...\n")

    # Test translation
    try:
        result = service.translate('Hello, world!')
        print(f"Translation: {result['original']} → {result['translated']}")
        print(f"Languages: {result['source_lang']} → {result['target_lang']}")
        print()
    except Exception as e:
        print(f"Translation error: {e}\n")

    # Test language detection
    try:
        detection = service.detect_language('Привет, мир!')
        print(f"Detected language: {detection['language_name']} ({detection['lang']})")
        print(f"Confidence: {detection['confidence']}")
        print()
    except Exception as e:
        print(f"Detection error: {e}\n")

    # Test language listing
    languages = service.get_supported_languages()
    print(f"Supported languages: {len(languages)}")
    print(f"Examples: {list(languages.items())[:5]}")
