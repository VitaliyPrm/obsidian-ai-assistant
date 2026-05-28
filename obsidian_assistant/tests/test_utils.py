# -*- coding: utf-8 -*-
"""Tests for utils module."""

from obsidian_assistant.utils import slugify, make_frontmatter


class TestSlugify:
    """Tests for slugify function."""

    def test_slugify_latin_lowercase(self):
        """Test slugify with lowercase Latin text."""
        assert slugify("hello world") == "hello-world"

    def test_slugify_latin_uppercase(self):
        """Test slugify with uppercase Latin text."""
        assert slugify("HELLO WORLD") == "hello-world"

    def test_slugify_latin_mixed(self):
        """Test slugify with mixed case Latin text."""
        assert slugify("Hello World") == "hello-world"

    def test_slugify_latin_special_chars(self):
        """Test slugify with special characters."""
        assert slugify("Hello, World!") == "hello-world"
        assert slugify("Test-123") == "test-123"

    def test_slugify_cyrillic(self):
        """Test slugify with Cyrillic text."""
        assert slugify("Привет мир") == "privet-mir"
        assert slugify("Тестовый блок") == "testovyj-blok"

    def test_slugify_cyrillic_special(self):
        """Test slugify with Cyrillic and special characters."""
        assert slugify("Привет, мир!") == "privet-mir"

    def test_slugify_spaces(self):
        """Test slugify with multiple spaces."""
        assert slugify("Hello    World") == "hello-world"

    def test_slugify_underscores(self):
        """Test slugify preserves underscores."""
        assert slugify("hello_world") == "hello_world"

    def test_slugify_hyphens(self):
        """Test slugify preserves hyphens."""
        assert slugify("hello-world") == "hello-world"

    def test_slugify_numbers(self):
        """Test slugify with numbers."""
        assert slugify("test123") == "test123"
        assert slugify("2024-01-01") == "2024-01-01"

    def test_slugify_empty(self):
        """Test slugify with empty string."""
        assert slugify("") == ""

    def test_slugify_unicode(self):
        """Test slugify with unicode characters."""
        # NFKD normalization converts é->e, ö->o
        assert slugify("héllo wörld") == "hello-world"

    def test_slugify_chinese(self):
        """Test slugify with Chinese characters."""
        assert slugify("你好世界") == ""

    def test_slugify_arabic(self):
        """Test slugify with Arabic characters."""
        assert slugify("مرحبا") == ""


class TestMakeFrontmatter:
    """Tests for make_frontmatter function."""

    def test_make_frontmatter_single_key(self):
        """Test frontmatter with single key."""
        result = make_frontmatter({"block": "test"})
        assert result == "---\nblock: test\n---\n\n"

    def test_make_frontmatter_multiple_keys(self):
        """Test frontmatter with multiple keys."""
        result = make_frontmatter({"block": "test", "theme": "ideas"})
        assert "---" in result
        assert "block: test" in result
        assert "theme: ideas" in result

    def test_make_frontmatter_empty(self):
        """Test frontmatter with empty dict."""
        result = make_frontmatter({})
        assert result == "---\n---\n\n"

    def test_make_frontmatter_order(self):
        """Test that frontmatter preserves insertion order."""
        result = make_frontmatter({"a": "1", "b": "2", "c": "3"})
        assert result.index("a: 1") < result.index("b: 2")
        assert result.index("b: 2") < result.index("c: 3")

    def test_make_frontmatter_format(self):
        """Test frontmatter format."""
        result = make_frontmatter({"key": "value"})
        lines = result.split("\n")
        assert lines[0] == "---"
        assert lines[1] == "key: value"
        assert lines[2] == "---"
        assert lines[3] == ""
        assert lines[4] == ""
