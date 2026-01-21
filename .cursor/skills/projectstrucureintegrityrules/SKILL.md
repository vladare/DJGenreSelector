---
description: "This rule enforces strict preservation of the plugin’s current file and class structure. Its purpose is to prevent refactoring operations from relocating functions, classes, or modules across files without explicit instruction. It ensures that existing module boundaries, imports, and execution flow remain intact so that the plugin continues to load and execute correctly within Picard."
globs:
alwaysApply: true
---

In this project, the file and class structure is intentional and must not be altered automatically.

Behavior constraints for refactoring:
1. Do not relocate functions or classes between files.
2. Preserve existing module boundaries and imports.
3. When adding new functionality, place it in the most contextually relevant existing file; do not create new files unless explicitly instructed.
4. Never refactor by merging or splitting modules without explicit instruction.
5. Treat the following files as structure-locked and non-relocatable:
   - plugin_core.py
   - handlers.py
   - actions.py
   - config.py

Refactor only inside the current file unless I explicitly ask otherwise.

If a change requires structural modification, ask first: “Structural change required: proceed?”
