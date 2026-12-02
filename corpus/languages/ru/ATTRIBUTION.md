# Russian lexicon data attribution

The Russian lexical enrichment in this directory contains a modified subset of
the public OpenRussian dictionary data, distributed under **Creative Commons
Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**.

- Original source: OpenRussian.org, Russian Dictionary Data
- Public data repository: https://github.com/Badestrand/russian-dictionary
- Pinned source commit: `50e210c4803237779cb562bc1abcea529066031c`
- Attribution: OpenRussian.org and the contributors to its public dictionary data
- Licence: https://creativecommons.org/licenses/by-sa/4.0/

Modifications made by NAIRA-LINGUA:
- matched exact Russian headwords to the existing 240 concept-linked terms;
- converted OpenRussian apostrophe stress notation to Unicode combining acute accents;
- normalized noun, adjective and verb paradigms into static JSONL records;
- retained ambiguous and unmatched terms without guessing;
- marked imported content `needs_review` and recorded the source reference.

The CSV files in the upstream repository are explicitly described by their
maintainer as older backup exports. This subset is therefore candidate data,
not a replacement for checking the current OpenRussian/TogetherDB database.
