"""
Unit tests for GenericGenreSuppressor.

Tests pattern matching behavior for generic genre suppression:
- Exact match (wildcards off)
- Wildcard patterns (wildcards off)
- Regex patterns (regex mode on)
- Case-insensitive matching
"""

import re
from typing import List, Set


# Simplified version of GenericGenreSuppressor for testing
class GenericGenreSuppressor:
    """
    Suppresses generic genres from the merged genre list.
    """
    
    def __init__(self, generic_patterns: List[str], use_regex: bool = False):
        self.generic_patterns: List[str] = generic_patterns
        self.compiled_patterns: List[re.Pattern] = []
        self.use_regex: bool = use_regex
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile patterns based on mode."""
        self.compiled_patterns = []
        
        for pattern in self.generic_patterns:
            if not pattern:
                continue
            
            if self.use_regex:
                # Treat as full regex (case-insensitive)
                try:
                    compiled = re.compile(pattern, re.IGNORECASE)
                    self.compiled_patterns.append(compiled)
                except re.error:
                    self.compiled_patterns.append(None)
            else:
                # Convert wildcard to regex (Picard-style: * matches any substring)
                escaped = re.escape(pattern)
                wildcard_regex = escaped.replace(r'\*', '.*')
                wildcard_regex = f".*{wildcard_regex}.*"
                try:
                    compiled = re.compile(wildcard_regex, re.IGNORECASE)
                    self.compiled_patterns.append(compiled)
                except re.error:
                    self.compiled_patterns.append(None)
    
    def is_generic(self, genre: str) -> bool:
        """Check if a genre matches any suppression pattern."""
        if not genre or not self.generic_patterns:
            return False
        
        genre_str = str(genre).strip()
        if not genre_str:
            return False
        
        # Check against all patterns
        for idx, pattern in enumerate(self.generic_patterns):
            compiled = self.compiled_patterns[idx] if idx < len(self.compiled_patterns) else None
            
            if compiled is None:
                continue
            
            if self.use_regex:
                # Full regex match
                if compiled.search(genre_str):
                    return True
            else:
                # Wildcard mode: if pattern is literal (no *), do exact match comparison
                if '*' not in pattern:
                    if genre_str.lower() == pattern.lower():
                        return True
                else:
                    # Wildcard pattern: use compiled regex
                    if compiled.search(genre_str):
                        return True
        
        return False
    
    def suppress_generics(self, genres: List[str], clusters: List[str]) -> List[str]:
        """
        Remove generic genres from the merged genre list.
        Only suppresses when clusters are present.
        """
        if not genres:
            return []
        
        if not clusters:
            # No clusters, keep all genres
            return genres
        
        # If we have clusters, remove generic genres
        filtered = []
        for genre in genres:
            if not self.is_generic(genre):
                filtered.append(genre)
        
        # Keep at least one genre if all were generic (fallback)
        return filtered if filtered else genres


def test_exact_match_wildcards_off():
    """Test 1: Exact match (wildcards off, regex off)"""
    print("Test 1: Exact match (wildcards off)")
    
    suppressor = GenericGenreSuppressor(["Electronic", "Pop"], use_regex=False)
    
    genres_in = ["Electronic", "Pop"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    # When all genres are generic, fallback keeps all (to prevent empty list)
    assert result == ["Electronic", "Pop"], f"Expected fallback ['Electronic', 'Pop'], got {result}"
    print("  [PASS] Exact match suppression works (fallback when all generic)")


def test_mixed_genres_wildcards_off():
    """Test 2: Mixed genres (wildcards off)"""
    print("Test 2: Mixed genres (wildcards off)")
    
    suppressor = GenericGenreSuppressor(["Electronic"], use_regex=False)
    
    genres_in = ["Electronic", "Downtempo"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Downtempo"], f"Expected ['Downtempo'], got {result}"
    print("  [PASS] Mixed genres - Electronic removed, Downtempo kept")


def test_wildcard_pattern():
    """Test 3: Country tags (wildcards on)"""
    print("Test 3: Wildcard pattern (*germany*)")
    
    suppressor = GenericGenreSuppressor(["*germany*"], use_regex=False)
    
    genres_in = ["Germany", "Downtempo"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Downtempo"], f"Expected ['Downtempo'], got {result}"
    print("  [PASS] Wildcard pattern removes 'Germany'")


def test_wildcard_electronic():
    """Test 3b: Wildcard pattern for electronic variants"""
    print("Test 3b: Wildcard pattern (*electronic*)")
    
    suppressor = GenericGenreSuppressor(["*electronic*"], use_regex=False)
    
    genres_in = ["Electronic", "Electronic Music", "Electronics Something", "Downtempo"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Downtempo"], f"Expected ['Downtempo'], got {result}"
    print("  [PASS] Wildcard pattern removes all electronic variants")


def test_regex_mode():
    """Test 4: Regex mode"""
    print("Test 4: Regex mode")
    
    suppressor = GenericGenreSuppressor(["(?i)electronic"], use_regex=True)
    
    genres_in = ["Electronic", "Experimental"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Experimental"], f"Expected ['Experimental'], got {result}"
    print("  [PASS] Regex mode removes 'Electronic'")


def test_no_suppression_when_no_match():
    """Test 5: No suppression when no pattern matches"""
    print("Test 5: No suppression when no pattern matches")
    
    suppressor = GenericGenreSuppressor(["Electronic"], use_regex=False)
    
    genres_in = ["Downtempo"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Downtempo"], f"Expected ['Downtempo'], got {result}"
    print("  [PASS] No suppression when pattern doesn't match")


def test_no_clusters_keeps_all():
    """Test 6: No clusters means no suppression"""
    print("Test 6: No clusters means no suppression")
    
    suppressor = GenericGenreSuppressor(["Electronic"], use_regex=False)
    
    genres_in = ["Electronic", "Pop"]
    clusters = []  # No clusters
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Electronic", "Pop"], f"Expected ['Electronic', 'Pop'], got {result}"
    print("  [PASS] No suppression when no clusters")


def test_real_example():
    """Test 7: Real example from user requirement"""
    print("Test 7: Real example - ['Electronic', 'Pop', 'Germany'] with suppression ['Electronic', 'Germany']")
    
    suppressor = GenericGenreSuppressor(["Electronic", "Germany"], use_regex=False)
    
    genres_in = ["Electronic", "Pop", "Germany"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Pop"], f"Expected ['Pop'], got {result}"
    print("  [PASS] Real example works correctly")


def test_case_insensitive():
    """Test 8: Case-insensitive matching"""
    print("Test 8: Case-insensitive matching")
    
    suppressor = GenericGenreSuppressor(["electronic"], use_regex=False)
    
    genres_in = ["ELECTRONIC", "Electronic", "electronic", "Downtempo"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    assert result == ["Downtempo"], f"Expected ['Downtempo'], got {result}"
    print("  [PASS] Case-insensitive matching works")


def test_all_generic_fallback():
    """Test 9: All generic genres - fallback keeps at least one"""
    print("Test 9: All generic genres - fallback behavior")
    
    suppressor = GenericGenreSuppressor(["Electronic", "Pop"], use_regex=False)
    
    genres_in = ["Electronic", "Pop"]
    clusters = ["Techno"]
    result = suppressor.suppress_generics(genres_in, clusters)
    
    # Should keep at least one (fallback)
    assert len(result) > 0, f"Expected at least one genre, got {result}"
    assert result == ["Electronic", "Pop"], f"Expected fallback to keep all, got {result}"
    print("  [PASS] Fallback keeps all genres when all are generic")


if __name__ == "__main__":
    print("Running GenericGenreSuppressor unit tests...\n")
    
    try:
        test_exact_match_wildcards_off()
        test_mixed_genres_wildcards_off()
        test_wildcard_pattern()
        test_wildcard_electronic()
        test_regex_mode()
        test_no_suppression_when_no_match()
        test_no_clusters_keeps_all()
        test_real_example()
        test_case_insensitive()
        test_all_generic_fallback()
        
        print("\n[SUCCESS] All tests passed!")
    except AssertionError as e:
        print(f"\nX Test failed: {e}")
        import sys
        sys.exit(1)
    except Exception as e:
        print(f"\nX Error: {e}")
        import traceback
        traceback.print_exc()
        import sys
        sys.exit(1)
