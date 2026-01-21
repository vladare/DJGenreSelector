"""
Test generic filter (B) for comment hashtags.

Verifies that generic tags are removed from comment output
after whitelist filtering but before comment building.
"""

import sys
import os

# Mock Picard modules
sys.modules["picard"] = type(sys)("picard")
sys.modules["picard.config"] = type(sys)("picard.config")
sys.modules["picard.log"] = type(sys)("picard.log")
sys.modules["PyQt5.QtWidgets"] = type(sys)("PyQt5.QtWidgets")
sys.modules["PyQt5.QtNetwork"] = type(sys)("PyQt5.QtNetwork")
sys.modules["PyQt5.QtCore"] = type(sys)("PyQt5.QtCore")
sys.modules["PyQt5.QtGui"] = type(sys)("PyQt5.QtGui")

# Mock utils
class MockUtils:
    @staticmethod
    def normalize_tag(tag):
        return tag.lower().strip() if tag else ""
    
    @staticmethod
    def log_debug(msg):
        pass
    
    @staticmethod
    def log_info(msg):
        pass
    
    @staticmethod
    def log_warning(msg):
        pass

sys.modules["dj_genre_selector"] = type(sys)("dj_genre_selector")
sys.modules["dj_genre_selector.utils"] = MockUtils()

# Add path
sys.path.append(os.getcwd())

from unittest.mock import MagicMock
from picard import config

# Configure mock config
config.setting = {
    "uma_debug": True,
    "uma_priority_genre": "bandcamp,discogs",
    "uma_priority_style": "discogs,bandcamp",
    "uma_generic_genres": "Electronic\nElectronica\nelectronic\nelectronica\n*bandcamp*\nLondon",
    "uma_filter_tags_with_mapping": False,  # Disable whitelist for this test
    "uma_tag_mapping": "",
    "uma_mapping_use_regex": False,
    "uma_mapping_first_match_only": False,
    "uma_mapping_mode": "first_match",
}

from dj_genre_selector.collector import AlbumCollector, SourceBlock


def test_generic_filter_b():
    """Test that generic tags are removed from comment hashtags."""
    print("Test: Generic filter (B) removes generic tags from comment")
    
    col = AlbumCollector("test_album")
    
    # Simulate Shpongle case
    discogs = SourceBlock(
        name="discogs",
        genres=["Electronic"],
        styles=["Ambient", "Downtempo"],
        tags=[]
    )
    bandcamp = SourceBlock(
        name="bandcamp",
        genres=[],
        styles=[],
        tags=["electronic", "ambient", "chill out", "chillout", "electronica", "London"]
    )
    
    col.add_source_data("discogs", discogs)
    col.add_source_data("bandcamp", bandcamp)
    col.merge()
    
    print(f"  Comment: {col.merged_comment}")
    
    # Verify generic tags are removed
    assert "#electronic" not in col.merged_comment, "Should not contain #electronic"
    assert "#electronica" not in col.merged_comment, "Should not contain #electronica"
    assert "#london" not in col.merged_comment, "Should not contain #london"
    
    # Verify non-generic tags are present
    assert "#ambient" in col.merged_comment, "Should contain #ambient"
    assert "#chill-out" in col.merged_comment or "#chillout" in col.merged_comment, "Should contain chillout variant"
    assert "#downtempo" in col.merged_comment, "Should contain #downtempo"
    
    print("  [PASS] Generic tags removed from comment, non-generic tags preserved")


def test_generic_filter_with_whitelist():
    """Test generic filter (B) works after whitelist filtering."""
    print("Test: Generic filter (B) after whitelist")
    
    # Enable whitelist
    config.setting["uma_filter_tags_with_mapping"] = True
    config.setting["uma_tag_mapping"] = "ambient=Ambient\nchillout=Downtempo\nchill out=Downtempo"
    
    col = AlbumCollector("test_album")
    
    bandcamp = SourceBlock(
        name="bandcamp",
        genres=[],
        styles=[],
        tags=["electronic", "ambient", "chillout", "electronica", "London", "random-tag"]
    )
    
    col.add_source_data("bandcamp", bandcamp)
    col.merge()
    
    print(f"  Comment: {col.merged_comment}")
    
    # Whitelist should drop: London, random-tag (not in mapping)
    # Generic filter (B) should drop: electronic, electronica
    # Should keep: ambient, chillout (mapped to clusters)
    
    assert "#electronic" not in col.merged_comment
    assert "#electronica" not in col.merged_comment
    assert "#london" not in col.merged_comment
    assert "#random-tag" not in col.merged_comment
    
    assert "#ambient" in col.merged_comment
    assert "#chillout" in col.merged_comment
    
    print("  [PASS] Generic filter (B) works correctly after whitelist")


if __name__ == "__main__":
    test_generic_filter_b()
    test_generic_filter_with_whitelist()
    print("\nAll generic filter (B) tests passed!")
