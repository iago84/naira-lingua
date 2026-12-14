# Dictionary data-loading audit

## Scope

This increment changes only dictionary loading behavior. The application remains Vanilla JS with ES modules; linguistic corpus files and generated data are unchanged.

## Previous behavior

Opening the dictionary requested every language term pack, even when the learner only needed the active source/target pair. This increased initial network transfer and memory use for the view.

## New behavior

- The dictionary initializes with the active source and target languages.
- Other languages are requested only after the learner selects them.
- Multiple languages remain visible at once.
- At least one language must remain selected.
- A per-language promise cache deduplicates concurrent requests during the view lifetime.
- Deselected language data is removed from the dictionary view's active map.
- Failed requests resolve to an empty pack so one unavailable language does not prevent the rest of the dictionary from rendering.

## Integrity constraints

- No term, concept, lesson, alphabet, manifest, or generated corpus data is edited.
- Existing concept IDs and linguistic values are preserved.
- The dictionary's search, domain filter, transliteration, and speech controls remain available.
- The change does not remove or rewrite the legacy multilingual aggregate.

## Validation

The CI pipeline is the release gate. It runs the existing Node tests, Python/data checks, and Playwright accessibility/browser suite. The added unit test checks language selector rendering and selected-state semantics.
