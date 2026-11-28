# NAIRA LINGUA — Architecture 2.0

## Principles
- Local-first, static-first and offline-capable. No mandatory account or backend.
- Corpus is language-neutral at the concept layer; UI and learning logic do not own linguistic data.
- Browser APIs are adapters. TTS, storage and future audio providers can be replaced without rewriting features.
- Keep Vanilla JS + ES Modules. Refactor incrementally; no framework migration.

## Layers
1. Presentation: js/views, accessible responsive UI.
2. Application/core: js/core, language-neutral reading metadata and learning rules.
3. Services/adapters: js/services, browser TTS, storage and future audio providers.
4. Content: corpus is source of truth; tools validate and compile static JSON into data.
5. Offline runtime: service worker caches shell and datasets with explicit cache versioning.

## Data flow
corpus JSONL -> validators/auditors -> deterministic build -> data/*.json -> PWA.
Progress remains local. The v1 localStorage namespace is retained and extended with per-card SRS schedules.

## Learning
SM-2-inspired intervals: failed recall schedules a one-day retry; successful grades increase intervals. Future work: daily limits, session history, export/import and IndexedDB migration.

## Any-to-any lessons
Lesson concept IDs are language-neutral. The active source language is resolved at runtime from shared concept IDs, avoiding a separate lesson corpus for every ordered language pair.

## Backend boundary
A backend is optional and should be introduced only for accounts, sync, teacher dashboards or paid services. If required, use an API adapter and PostgreSQL; never make the static learning experience depend on it.
