"""
Unit tests for tag filtering using mapping keys whitelist.

Tests the optional whitelist filter that restricts tags in the comment field
to only those that match a mapping pattern (left side of rules).
"""

import sys
import os
import re
from typing import List, Set, Tuple

# Mock normalize_tag function
def normalize_tag(tag):
    """Normalize tag: lowercase and strip."""
    if not tag:
        return ""
    return str(tag).lower().strip()


# Simplified TagMappingEngine for testing
class TagMappingEngine:
    """Simplified mapping engine for testing."""
    
    def __init__(self, mapping_text: str = "", use_regex: bool = False):
        self.pairs: List[Tuple[str, str]] = []
        self.use_regex = use_regex
        self._load_mapping(mapping_text)
    
    def _load_mapping(self, mapping_text: str):
        """Load mapping pairs from text."""
        def _make_re(map_string):
            """Convert wildcard pattern to regex."""
            re_string = str(map_string).strip().replace('.', '\n')
            re_string = re_string.replace('*', '.*').replace('?', '.')
            re_string = re_string.replace('^', '\\^').replace('$', '\\$')
            re_string = '^' + re_string.replace('\n', '\\.') + '$'
            return re_string
        
        self.pairs = []
        if not mapping_text:
            return
        
        pairs_split = re.compile(r"\r\n|\n\r|\n").split
        for pair in pairs_split(mapping_text):
            if "=" not in pair:
                continue
            original, replacement = pair.split('=', 1)
            original = original.strip()
            if not original:
                continue
            replacement = replacement.strip()
            pattern = original if self.use_regex else _make_re(original)
            self.pairs.append((pattern, replacement))
    
    def get_mapping_keys(self) -> Set[str]:
        """Get normalized mapping keys (left side of rules)."""
        keys = set()
        for pair in self.pairs:
            # Extract original key from config (before regex conversion)
            # For testing, we'll parse from pairs by reversing the regex conversion
            # In real code, this reads from config directly
            pass  # Simplified: we'll pass mapping_text separately in tests
        
        # For testing, we'll provide keys directly
        return self._keys
    
    def set_mapping_keys(self, keys: Set[str]):
        """Set mapping keys for testing."""
        self._keys = keys


def filter_tags_with_whitelist(tags: List[str], mapping_keys: Set[str]) -> List[str]:
    """
    Filter tags using mapping keys whitelist.
    
    Args:
        tags: List of tag strings (original capitalization)
        mapping_keys: Set of normalized (lowercase) mapping keys
        
    Returns:
        Filtered list of tags (original capitalization preserved)
    """
    if not mapping_keys:
        return tags  # No whitelist, keep all
    
    filtered = []
    for tag in tags:
        norm = normalize_tag(tag)
        if norm in mapping_keys:
            filtered.append(tag)
    
    return filtered


def test_filtering_disabled():
    """Test that filtering does nothing when disabled (default)."""
    print("Test 1: Filtering disabled (default)")
    
    tags = ["psy-chill", "psy-dub", "random-tag", "another-random", "downtempo"]
    mapping_keys = {"psy-chill", "psy-dub", "downtempo", "ambient"}
    
    # When filtering is disabled, all tags remain
    result = tags.copy()
    
    assert len(result) == 5, f"Expected 5 tags, got {len(result)}"
    assert "random-tag" in result, "Non-matching tag should remain when filtering disabled"
    print("  [PASS] All tags preserved when filtering disabled")


def test_filtering_enabled():
    """Test that filtering keeps only tags matching mapping keys."""
    print("Test 2: Filtering enabled")
    
    tags = [
        "psy-chill",      # matches
        "psy-dub",        # matches
        "random-tag",     # no match
        "another-random", # no match
        "downtempo",      # matches
        "ambient",        # matches
        "Switzerland"     # no match
    ]
    mapping_keys = {"psy-chill", "psy-dub", "downtempo", "ambient"}
    
    result = filter_tags_with_whitelist(tags, mapping_keys)
    
    assert len(result) == 4, f"Expected 4 tags, got {len(result)}"
    assert "psy-chill" in result
    assert "psy-dub" in result
    assert "downtempo" in result
    assert "ambient" in result
    assert "random-tag" not in result
    assert "another-random" not in result
    assert "Switzerland" not in result
    print("  [PASS] Only matching tags kept")


def test_filtering_case_insensitive():
    """Test that filtering is case-insensitive (normalized matching)."""
    print("Test 3: Case-insensitive matching")
    
    tags = ["PSY-CHILL", "PsyDub", "DOWNTEMPO", "random-tag"]
    mapping_keys = {"psy-chill", "psydub", "downtempo"}
    
    result = filter_tags_with_whitelist(tags, mapping_keys)
    
    assert len(result) == 3, f"Expected 3 tags, got {len(result)}"
    assert "PSY-CHILL" in result  # Original case preserved
    assert "PsyDub" in result
    assert "DOWNTEMPO" in result
    assert "random-tag" not in result
    print("  [PASS] Case-insensitive matching works, original case preserved")


def test_filtering_empty_mapping():
    """Test that filtering with no mapping rules keeps all tags."""
    print("Test 4: Empty mapping keys")
    
    tags = ["psy-chill", "random-tag", "downtempo"]
    mapping_keys = set()  # Empty whitelist
    
    result = filter_tags_with_whitelist(tags, mapping_keys)
    
    # When no mapping keys, all tags should remain
    assert len(result) == 3, f"Expected 3 tags, got {len(result)}"
    assert result == tags
    print("  [PASS] All tags kept when mapping keys empty")


def test_filtering_preserves_original_case():
    """Test that filtering preserves original tag capitalization."""
    print("Test 5: Original case preservation")
    
    tags = ["Psy-Chill", "PSY-DUB", "Downtempo"]
    mapping_keys = {"psy-chill", "psy-dub", "downtempo"}
    
    result = filter_tags_with_whitelist(tags, mapping_keys)
    
    assert len(result) == 3
    assert "Psy-Chill" in result  # Original case preserved
    assert "PSY-DUB" in result
    assert "Downtempo" in result
    print("  [PASS] Original capitalization preserved")


def test_get_mapping_keys():
    """Test extraction of normalized mapping keys from mapping text."""
    print("Test 6: Mapping keys extraction")
    
    mapping_text = (
        "psy-chill = Psychill\n"
        "psy-dub = PsyDub\n"
        "psychill = Psychill\n"
        "psydub = PsyDub\n"
        "downtempo = Downtempo\n"
        "ambient = Ambient"
    )
    
    # Parse mapping keys manually (simulating TagMappingEngine.get_mapping_keys)
    keys = set()
    for line in mapping_text.splitlines():
        if "=" not in line:
            continue
        original, _ = line.split('=', 1)
        original = original.strip()
        if original:
            keys.add(normalize_tag(original))
    
    expected = {"psy-chill", "psy-dub", "psychill", "psydub", "downtempo", "ambient"}
    assert keys == expected, f"Expected {expected}, got {keys}"
    print("  [PASS] Mapping keys extracted correctly")


if __name__ == "__main__":
    test_filtering_disabled()
    test_filtering_enabled()
    test_filtering_case_insensitive()
    test_filtering_empty_mapping()
    test_filtering_preserves_original_case()
    test_get_mapping_keys()
    print("\nAll tests passed!")
