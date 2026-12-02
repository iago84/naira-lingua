# OpenRussian live-page spot checks — Russian reconciliation

**Checked:** 2026-12-02  
**Scope:** manual live-page spot checks only; not a replacement for the complete TogetherDB CSV snapshot.  
**Corpus status:** unchanged; all Russian records remain under review.

## Findings

| NAIRA concept | Current Russian item | Live-page evidence | Editorial interpretation |
|---|---|---|---|
| `c:comida-y-bebida.cena` | `ужин` | OpenRussian currently displays one learner-facing noun entry: stressed `у́жин`, masculine, inanimate, countable; “dinner, supper”; full six-case singular/plural declension. | The old CSV's two same-POS candidates are not exposed as two distinct learner-facing entries on this page. Treat the ambiguity as provisionally resolved for the meaning “dinner”, but retain the database-ID check until the live export is processed. |
| `c:naturaleza-y-clima.hoja` | `лист` | OpenRussian shows two noun senses/entries: “leaf (of a plant)” and “sheet; sheet of metal; certificate”. The displayed declension marks a stress change; plural nominative is `ли́стья`. | The NAIRA concept is nature/plant leaf, so it must map to the plant-leaf sense, not the paper/document sense. The stress alternation must be preserved in the paradigm. |
| `c:saludos-y-expresiones.hola` | `Привет!` | The current page gives stressed `приве́т`, noun masculine, colloquial “hello, hi”, with an explicit note that it is used among friends, family and peers rather than strangers or superiors. | This is a lexical noun/colloquial greeting, not an unanalysed phrase. The current curriculum POS should be reviewed and the register note retained in the teaching context. |

## Source pages

- [OpenRussian: ужин](https://en.openrussian.org/ru/ужин)
- [OpenRussian: лист](https://en.openrussian.org/ru/лист)
- [OpenRussian: привет](https://en.openrussian.org/ru/привет)
- [OpenRussian dictionary data and licence](https://en.openrussian.org/dictionary-data)

OpenRussian states that its public database contains words, translations and declensions, is exported nightly through TogetherDB, and is licensed under CC BY-SA. The data page does not specify the licence version. Attribution and ShareAlike obligations must therefore be retained without assuming a version not stated by the current page.

## Limits and next step

These checks use the public learner-facing word pages. They do **not** expose all underlying database IDs or guarantee that every duplicate row in the old CSV has been resolved. The full current TogetherDB export remains necessary to reconcile all 46 old unmatched terms and to validate the 131 genders and 177 paradigms.

No corpus records, translations, gender fields, IPA values or paradigms were changed by this spot check. No entry is marked `verified`.
