#!/usr/bin/env python3
"""The "Copy address" button on every support page (not Mila): localized, hidden without JavaScript, no storage."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import tier1_localize  # noqa: E402

PAGES = ['support/index.html', 'middle-east-2030/support/index.html'] + [
    f'{lang}/support/index.html' for lang in tier1_localize.LANGS]
BUTTON = re.compile(r'<button type="button" data-copy="aviisr@aviisrgames\.com"[^>]*\shidden>([^<]+)</button>\s*'
                    r'<span role="status"[^>]*></span>\s*<span data-copy-done[^>]*\shidden>([^<]+)</span>'
                    r'<span data-copy-fail[^>]*\shidden>([^<]+)</span>')


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


class CopyAddress(unittest.TestCase):
    def test_every_support_page_has_the_button_and_the_unchanged_email_link(self):
        for rel in PAGES:
            with self.subTest(page=rel):
                text = read(rel)
                count = 2 if rel == 'middle-east-2030/support/index.html' else 1
                self.assertEqual(len(BUTTON.findall(text)), count)
                self.assertRegex(text, r'<p class="mail"><a href="mailto:aviisr@aviisrgames\.com[^"]*">(?:<bdi>)?[^<]+(?:</bdi>)?</a></p>')
                self.assertEqual(text.count('src="/assets/copy-mail.js"'), 1)
                self.assertIn('min-height:44px', text)

    def test_each_language_has_its_own_words(self):
        english = BUTTON.search(read('support/index.html')).groups()
        for lang in tier1_localize.LANGS:
            words = BUTTON.search(read(f'{lang}/support/index.html')).groups()
            for word, en in zip(words, english):
                self.assertNotEqual(word, en, lang)

    def test_not_on_mila(self):
        for page in (ROOT / 'mila').rglob('*.html'):
            self.assertNotIn('copy-mail', page.read_text(encoding='utf-8'), str(page))

    def test_script_counts_and_stores_nothing(self):
        script = read('assets/copy-mail.js')
        for word in ('localStorage', 'sessionStorage', 'cookie', 'fetch(', 'XMLHttpRequest', 'sendBeacon',
                     'goatcounter', 'indexedDB'):
            self.assertNotIn(word, script)
        self.assertIn('navigator.clipboard', script)
        self.assertIn('selectNodeContents', script)


if __name__ == '__main__':
    unittest.main()
