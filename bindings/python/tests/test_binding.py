from unittest import TestCase

import tree_sitter
import tree_sitter_longstringscanner


class TestLanguage(TestCase):
    def test_can_load_grammar(self):
        try:
            tree_sitter.Language(tree_sitter_longstringscanner.language())
        except Exception:
            self.fail("Error loading long string scanner grammar")
