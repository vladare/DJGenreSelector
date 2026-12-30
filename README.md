# DJ Genre Selector

A MusicBrainz Picard plugin for intelligent genre selection from multiple metadata sources. Designed specifically for DJ workflows, it aggregates and intelligently selects precise genre clusters from Bandcamp and Discogs.

## Overview

DJ Genre Selector reduces noisy tag systems (Bandcamp, Discogs, MusicBrainz tags) into a stable, predictable structure. It provides higher resolution metadata for electronic, psy, organic, downtempo, and related subgenres. The plugin focuses on factual metadata that exists on external sources—it does not invent, classify, or predict genres.

## Features

- **Multi-Source Aggregation**: Fetches metadata from Bandcamp and Discogs
- **Intelligent Genre Clustering**: Maps tags to precise genre clusters (Psychill, Psybient, PsyDub, Prog-Psy, etc.)
- **Configurable Priority System**: Define source priority and cluster selection order
- **Tag Mapping Engine**: Custom mapping rules with wildcard support
- **Generic Genre Filtering**: Suppress generic terms (Electronic, Electronica, etc.) when specific clusters are available
- **Preview Mode**: Test processing on specific MusicBrainz releases before applying
- **Validation Tools**: Comprehensive mapping rule validation with detailed error reporting

## Genre Clusters

Genre clusters are defined entirely by the user in the mapping configuration. There are no hardcoded cluster names—you define your own clusters and their priority order.

**Cluster Definition:**
- Clusters are defined in mapping rules: `<pattern> = <ClusterName>`
- Clusters can be listed in the priority section to define selection order
- Cluster names are case-sensitive
- Any cluster name can be used—there are no predefined restrictions

**Example clusters** (you can use any names you prefer):
- Psychill, Psybient, PsyDub
- Prog-Psy, Prog-Trance
- Downtempo, Ambient, Organic
- Techno, Chillhouse, Melodic House & Techno
- Electronica

## Requirements

- **MusicBrainz Picard**: Version 2.10, 2.11, or 2.12 (2.x series — Picard 3.x is not yet supported, see Installation)
- **Python**: 3.9 or higher
- **Discogs API Token**: (Optional but recommended) For Discogs metadata fetching

## Installation

**DJ Genre Selector targets the Picard 2.x plugin system.** The plugin declares
`PLUGIN_API_VERSIONS = ["2.10", "2.11", "2.12"]` in `dj_genre_selector/__init__.py` and
has no `MANIFEST.toml`, which is the format Picard 3.x requires. A user running
Picard 3.0.2 confirmed in issue #1 (@Burinis) that copying the plugin folder into
Picard 3's plugins location does not make it appear in the plugin list.

### Installing for Picard 2.10 – 2.12

1. Download or clone this repository
2. Copy the `dj_genre_selector` folder to your Picard 2.x plugins directory:
   - **Windows**: `%LOCALAPPDATA%\MusicBrainz\Picard\plugins\`
   - **macOS**: `~/Library/Application Support/MusicBrainz/Picard/plugins/`
   - **Linux**: `~/.config/MusicBrainz/Picard/plugins/`
3. Restart Picard
4. Enable the plugin in Picard: `Options` → `Plugins` → Check "DJ Genre Selector"

### On Picard 3.x

Picard 3 rewrote the plugin system. Plugins are loaded from a separate `plugins3`
directory (on Windows: `%APPDATA%\MusicBrainz\Picard\plugins3\`, i.e. the roaming
AppData location; overridable via the `PICARD_PLUGIN_DIR` environment variable), and
each plugin directory must contain a `MANIFEST.toml` manifest. Directories without a
valid manifest are skipped by the loader, so this plugin cannot currently be installed
on Picard 3.0 at all — there is no working copy-into-plugins3 path. Until the plugin
ships a 3.x-compatible manifest, use Picard 2.10–2.12 with the paths above.

## Configuration

### Basic Settings

Access configuration via: `Options` → `Plugins` → `DJ Genre Selector`

**Source Configuration:**
- Enable/disable Bandcamp and Discogs sources
- Configure Discogs API token (recommended for better results)

**Priority Settings:**
- Define source priority for genres, styles, and comments
- Format: comma-separated list (e.g., `bandcamp,discogs`)

**Merge Modes:**
- **Append**: Add UMA genres to existing Picard metadata (recommended)
- **Overwrite**: Replace existing genres with UMA genres
- **Keep**: Keep existing genres, only add if missing

### Tag Mapping

The mapping system supports two syntaxes in a single configuration:

**1. Mapping Rules:**
```
<pattern> = <ClusterName>
```

Examples:
```
psytrance = Prog-Psy
chillout = Downtempo
*ambient* = Ambient
```

**2. Cluster Priority List:**
```
<ClusterName>
```

Example:
```
Psychill
Psybient
PsyDub
Prog-Psy
Downtempo
Electronica
```

**Mapping Features:**
- Wildcard support (`*` matches any substring)
- Case-insensitive pattern matching
- Regex mode (optional)
- Duplicate pattern detection
- Comprehensive validation

### Generic Genre Filtering

Configure generic genres to be suppressed when specific clusters are available:
```
Electronic
Electronica
Electronic Music
Rock
Pop
```

## Usage

### Basic Workflow

1. Configure sources and priorities in plugin options
2. Load albums in Picard
3. The plugin automatically fetches metadata during Picard's processing
4. Review and save tags as usual

### Preview Mode

Test processing on specific releases before applying:

1. Go to plugin options
2. Enter a MusicBrainz Release ID (MBID) in the preview field
3. Click "Refresh Preview"
4. Review the results:
   - Raw source data
   - Merged genres and styles
   - Final cluster selection
   - Comment tags

### Mapping Rule Validation

Validate your mapping rules for syntax errors:

1. Open the Tag Mapping section
2. Enter your mapping rules
3. Click "Validate"
4. Review errors and warnings in the scrollable dialog
5. Export/import mapping rules for backup

## Project Structure

```
project-root/
├── dj_genre_selector/    # Main plugin package
│   ├── __init__.py                   # Plugin entry point & UI
│   ├── collector.py                  # Metadata collection & merging
│   ├── sources.py                    # Source fetchers (Bandcamp, Discogs)
│   ├── mapping_engine.py            # Tag mapping & cluster selection
│   ├── utils.py                      # Utility functions
│   └── bandcamp_html_extractor.py    # Bandcamp HTML parsing
├── tests/                            # Test suite
│   ├── test_uma_logic.py
│   ├── test_cluster_priority.py
│   ├── test_mapping_validation.py
│   └── ...
├── LICENSE                           # GPL v3 License
└── README.md                         # This file
```

## Development

### Running Tests

Tests are located in the `tests/` directory. Run from the project root:

```bash
python tests/test_mapping_validation.py
python tests/test_cluster_priority.py
python tests/test_uma_logic.py
```

### Code Structure

- **Orchestration**: Handled in `__init__.py` via Picard's metadata processor hooks
- **Source Fetchers**: Implemented in `sources.py` (BandcampSource, DiscogsSource)
- **Metadata Collection**: `collector.py` handles merging and cluster selection
- **Tag Mapping**: `mapping_engine.py` provides pattern matching and cluster mapping

## License

This project is licensed under the **GNU General Public License v3.0** (see LICENSE file).

Note: The plugin code header indicates MIT license, but the project LICENSE file contains GPL v3. Please refer to the LICENSE file for the authoritative license terms.

## Author

**Antigravity**

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing style and patterns
- Tests pass for new features
- Documentation is updated
- Changes maintain backward compatibility with Picard 2.10+

## Known Limitations

- Requires internet connection for source fetching
- Discogs API token recommended for best results
- Bandcamp fallback search is optional and may be slower
- Cluster selection is deterministic based on priority configuration

## Support

For issues, questions, or contributions, please use the project's issue tracker.

---

**Note**: This plugin is designed for DJ workflows and focuses on electronic music subgenres. It does not invent metadata—it only uses factual data from external sources.
