import sys
from unittest.mock import MagicMock

# Mock picard modules
sys.modules["picard"] = MagicMock()
sys.modules["picard.config"] = MagicMock()
sys.modules["picard.log"] = MagicMock()
sys.modules["picard.metadata"] = MagicMock()
sys.modules["picard.ui.options"] = MagicMock()
sys.modules["PyQt5.QtWidgets"] = MagicMock()
sys.modules["PyQt5.QtNetwork"] = MagicMock()
sys.modules["PyQt5.QtCore"] = MagicMock()
sys.modules["PyQt5.QtGui"] = MagicMock()

# Configure mock config
from picard import config
config.setting = {
    "uma_debug": True,
    "uma_priority_genre": "bandcamp,discogs",
    "uma_priority_style": "discogs,bandcamp",
    "uma_priority_comment": "bandcamp,discogs",
    "uma_mode_genre": "append",
    "uma_mode_style": "append",
    "uma_mode_comment": "append",
    # Shared generic terms list (used by genre fallback + style always-drop)
    "uma_generic_genres": "electronic\nelectronica\nlondon\nrock\npop",
}

# Import our modules
# Add parent dir to path to find package
import os
sys.path.append(os.getcwd())

from dj_genre_selector.collector import AlbumCollector, SourceBlock
from dj_genre_selector import utils

def test_collector_logic():
    print("Testing AlbumCollector Logic...")
    
    # Mock Album and Metadata
    mock_album = MagicMock()
    mock_album.album_id = "test_album_1"
    
    mock_track = MagicMock()
    mock_track.metadata = MagicMock()
    
    # Mock metadata methods
    def get_all(key):
        return []
    mock_track.metadata.get_all.side_effect = get_all
    
    # Capture set calls
    set_calls = {}
    def metadata_set(key, val):
        set_calls[key] = val
    mock_track.metadata.set.side_effect = metadata_set
    
    def metadata_add(key, val):
        if key not in set_calls:
            set_calls[key] = []
        if isinstance(set_calls[key], list):
             set_calls[key].append(val)
        else:
             set_calls[key] = [set_calls[key], val]
    mock_track.metadata.add.side_effect = metadata_add
    
    def metadata_setitem(*args):
        # Handle (key, val) or (self, key, val)
        if len(args) == 3:
            key, val = args[1], args[2]
        else:
            key, val = args[0], args[1]
        set_calls[key] = val
    mock_track.metadata.__setitem__ = metadata_setitem
    mock_track.metadata.get.side_effect = lambda k, d=None: set_calls.get(k, d)
    
    mock_album.tracks = [mock_track]
    
    # Initialize Collector
    col = AlbumCollector("test_album_1")
    
    # Add Bandcamp Data
    bc_block = SourceBlock(
        name="bandcamp",
        genres=[],
        tags=["chill", "downtempo"],
    )
    col.add_source_data("bandcamp", bc_block)
    
    # Add Discogs Data
    discogs_block = SourceBlock(
        name="discogs",
        genres=["Electronica"],
        styles=["Breaks", "Electronica", "London"],
    )
    col.add_source_data("discogs", discogs_block)
    
    # Merge
    col.merge()
    
    print(f"Merged Genres: {col.merged_genres}")
    print(f"Merged Styles: {col.merged_styles}")
    print(f"Merged Tags: {col.merged_tags}")
    print(f"Merged Comment: {col.merged_comment}")
    
    # Expected Results
    # Genre Priority: Bandcamp (Electronic, Ambient, Psybient) -> Discogs (Electronic - dup)
    # Styles Priority: Discogs (Ambient, Downtempo) -> Bandcamp (none in styles, but we put tags in tags)
    
    # Genre filtering behavior:
    # - Discogs provided "Electronica" only -> considered generic but kept as fallback (no non-generic present)
    assert col.merged_genres == ["Electronica"], f"Expected ['Electronica'] fallback, got {col.merged_genres}"
    
    # Style filtering behavior:
    # - Always drop generic terms from styles -> keep only Breaks
    assert col.merged_styles == ["Breaks"], f"Expected ['Breaks'], got {col.merged_styles}"
    
    assert "chill" in col.merged_tags
    
    # Apply
    col.apply_to_album(mock_album)
    
    print("Metadata set on track:", set_calls)
    
    # Verify Application
    assert set_calls["genre"] == col.merged_genres
    assert set_calls["style"] == col.merged_styles
    # Comment should contain hashtags
    assert "#chill" in set_calls["comment"]
    assert "#downtempo" in set_calls["comment"]
    
    print("Collector Logic Test Passed!")


def test_genre_non_generic_wins():
    print("Testing genre filter: non-generic wins over generic...")

    col = AlbumCollector("test_album_2")

    # Only Discogs provides genres here; one generic, one non-generic
    discogs_block = SourceBlock(
        name="discogs",
        genres=["Electronica", "Psybient"],
        styles=[],
    )
    col.add_source_data("discogs", discogs_block)

    col.merge()
    print(f"Merged Genres: {col.merged_genres}")

    assert col.merged_genres == ["Psybient"], f"Expected ['Psybient'], got {col.merged_genres}"
    print("  [PASS] Non-generic genre kept, generic dropped")

if __name__ == "__main__":
    try:
        test_collector_logic()
        test_genre_non_generic_wins()
    except Exception as e:
        print(f"Test Failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
