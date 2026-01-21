---
name: projectconstraints
description: This is a new rule
---

# Overview

Project-level constraints for UMA (Universal Metadata Aggregator), plain English, no formatting, no bullets, no headings:

UMA modifications are restricted to the UMA orchestrator, source fetchers (Bandcamp, Discogs, MusicBrainz), metadata merge logic, UMA options UI, and UMA configuration storage. Cursor must not modify Picard core code, cover art pipeline, file matching logic, webservice layer, or the Picard logging subsystem.

The UMA public API, fetcher interfaces, and merged metadata format are stable and must not change. The merged metadata output remains a dict with keys genre, style, and extra (all lists of strings). Any enhancements must maintain backward compatibility.

The orchestration always runs all configured fetchers, waits for all results, performs a single deterministic merge, and applies metadata exactly once. Early application, partial merge, or multi-apply sequences are forbidden. Fetchers do not apply metadata directly.

The ordering of sources is determined entirely by UMA configuration (user-defined priority list). Cursor must not impose new priorities or reorder sources internally.

Merge rules: highest priority takes precedence, empty fields fall back to lower priority, duplicates must be deduplicated, and mapping happens after merge. Merge logic must not invent tags or guess unknown ones.

Mapping stays as a separate stage. It must not be pushed into fetchers or substituted by heuristics.

Errors from fetchers are non-fatal. Missing metadata, network failures, timeouts, and no-match conditions must not abort orchestration. UMA continues with the remaining sources.

UI changes are allowed only inside UMA options. Cursor may add fields, controls, token input, OAuth buttons, and priority ordering. Cursor must not rewrite Picard option dialogs or add custom windows. No async UI.

Authentication tokens must be stored only in UMA configuration and not in plaintext files outside the plugin or in Picard core. Bandcamp and Discogs tokens are allowed.

Logging must stay structured, source-tagged, and minimal. No excessive verbosity, and no modification of Picard’s logging subsystem.

UMA must remain compatible with Picard 2.10+ and Python 3.9+. No modern Python features that break compatibility. No asyncio, multiprocessing, or architectural rewrites.

Cursor may modify orchestration, merge, mapping, config storage, and UI, but must not redesign the plugin architecture or introduce plugin frameworks.

After changes UMA must work with releases that have no Discogs data, no Bandcamp data, only one fetcher, or multiple fetchers. Behavior must be deterministic: same inputs result in the same merged output.

Do not change the external Picard API (signals, callbacks) unless absolutely necessary.
Do not change Bandcamp or Discogs fetch logic itself; only coordination and state handling in UMA.


MusicBrainz source-of-truth rules for UMA:
MusicBrainz release data is always the primary source of truth for album identity, artist credit, tracklist, track numbers, track titles, and lengths. UMA must never modify or override these fields. UMA can only read them and use them as context for fetching and mapping metadata from external sources. UMA must not change MusicBrainz release-group, status, country, packaging, date, or URL relations. UMA is allowed to read URL relations (for example, Bandcamp album URLs) and pass them into external fetchers, but any update to the MusicBrainz entity itself stays outside UMA’s responsibility. UMA must treat missing cover-art as “no change” and must not attempt to patch or overwrite cover-art behavior. UMA applies tags, genres, styles, and extra metadata only into Picard’s tagging layer, not into MusicBrainz entities. UMA logs should always reference the MusicBrainz release title from the parsed object if available, and must not fall back to “unknown” once the release has been loaded.

These constraints are project-level rules and have higher priority than individual prompts.
