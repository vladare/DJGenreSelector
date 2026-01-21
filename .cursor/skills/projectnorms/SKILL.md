---
name: projectnorms
description: how UMA operates as a system
---

# Overview

Fetchers are pure functions: input = release information, output = raw metadata. No side effects and no mapping inside fetchers. Merge is deterministic: same inputs produce same outputs. Mapping is deterministic and domain-oriented. Logging via utils.log_info/warning/error only. All failures explicit and visible. No silent fallbacks. No rewriting of category names. No normalization outside mapping stage. No implicit conversion of tags to genres or vice versa.