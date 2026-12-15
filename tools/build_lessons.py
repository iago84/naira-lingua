"""Genera lecciones uniformes desde el corpus y metadatos estáticos.

El generador es determinista: no traduce, no llama a modelos ni usa servicios
externos. Los títulos, objetivos y explicaciones se mantienen en el contenido
localizado versionado del repositorio.
"""
from __future__ import annotations
import random
from pathlib import Path
from . import common
from .apply_lesson_levels import LEVEL_BY_UNIT

GLOSS_LANGS = ("es", "en")
SPEAKERS = ["A", "B"]
DEFAULT_LIMIT = 12

# Temáticas comunes a todas las lenguas. ``glosses`` fija el orden exacto de un
# diálogo; si falta, se toman los conceptos del ``domain`` (hasta ``limit``).
THEMES = [
    {"unit": 1, "lesson": 1, "domain": "saludos-y-expresiones",
     "glosses": ["hola", "buenos días", "buenas tardes", "buenas noches",
                 "gracias", "por favor", "perdón / disculpe", "adiós",
                 "hasta luego", "sí", "no"],
     "title": {"es": "Saludos y cortesía", "en": "Greetings and courtesy"},
     "objectives": {
         "es": ["Saludar y despedirse", "Dar las gracias y pedir por favor"],
         "en": ["Greet and say goodbye", "Thank and say please"]},
     "explanation": {
         "es": ("Expresiones básicas de cortesía para abrir y cerrar una "
                "conversación."),
         "en": ("Basic courtesy expressions to open and close a conversation.")}},
    {"unit": 2, "lesson": 1, "domain": "numeros",
     "title": {"es": "Los números", "en": "Numbers"},
     "objectives": {
         "es": ["Contar del cero al diez", "Reconocer los números básicos"],
         "en": ["Count from zero to ten", "Recognise basic numbers"]},
     "explanation": {
         "es": ("Los números del día a día: sirven para contar, decir la edad "
                "y hablar de precios."),
         "en": ("Everyday numbers: used to count, give your age and talk about "
                "prices.")}},
    {"unit": 3, "lesson": 1, "domain": "colores",
     "title": {"es": "Los colores", "en": "Colours"},
     "objectives": {
         "es": ["Nombrar los colores básicos", "Describir objetos por su color"],
         "en": ["Name basic colours", "Describe objects by colour"]},
     "explanation": {
         "es": "Los colores sirven para describir objetos, ropa y lugares.",
         "en": "Colours are used to describe objects, clothes and places."}},
    {"unit": 4, "lesson": 1, "domain": "familia-y-personas",
     "title": {"es": "La familia y las personas", "en": "Family and people"},
     "objectives": {
         "es": ["Nombrar a los miembros de la familia", "Hablar de personas"],
         "en": ["Name family members", "Talk about people"]},
     "explanation": {
         "es": "Palabras para referirse a la familia y a las personas cercanas.",
         "en": "Words to refer to family and the people around you."}},
    {"unit": 5, "lesson": 1, "domain": "cuerpo-humano",
     "title": {"es": "El cuerpo humano", "en": "The human body"},
     "objectives": {
         "es": ["Nombrar las partes del cuerpo", "Hablar de la salud"],
         "en": ["Name parts of the body", "Talk about health"]},
     "explanation": {
         "es": "Las partes del cuerpo, útiles para hablar de salud y cuidados.",
         "en": "Parts of the body, useful to talk about health and care."}},
    {"unit": 6, "lesson": 1, "domain": "comida-y-bebida",
     "title": {"es": "La comida y la bebida", "en": "Food and drink"},
     "objectives": {
         "es": ["Nombrar alimentos y bebidas", "Pedir en un restaurante"],
         "en": ["Name food and drinks", "Order in a restaurant"]},
     "explanation": {
         "es": ("Alimentos y bebidas básicos, muy útiles al comprar o comer "
                "fuera de casa."),
         "en": ("Basic foods and drinks, very useful when shopping or eating "
                "out.")}},
    {"unit": 7, "lesson": 1, "domain": "casa-y-hogar",
     "title": {"es": "La casa y el hogar", "en": "Home and household"},
     "objectives": {
         "es": ["Nombrar partes de la casa", "Describir objetos del hogar"],
         "en": ["Name parts of the house", "Describe household objects"]},
     "explanation": {
         "es": ("Vocabulario de la casa: habitaciones, muebles y objetos "
                "cotidianos."),
         "en": "House vocabulary: rooms, furniture and everyday objects."}},
    {"unit": 8, "lesson": 1, "domain": "tiempo-y-calendario",
     "title": {"es": "El tiempo y el calendario", "en": "Time and calendar"},
     "objectives": {
         "es": ["Decir días, meses y estaciones", "Hablar de fechas"],
         "en": ["Say days, months and seasons", "Talk about dates"]},
     "explanation": {
         "es": ("Palabras para situar acciones en el tiempo: días, meses y "
                "estaciones."),
         "en": "Words to place actions in time: days, months and seasons."}},
    {"unit": 9, "lesson": 1, "domain": "animales",
     "title": {"es": "Los animales", "en": "Animals"},
     "objectives": {
         "es": ["Nombrar animales comunes", "Describir animales"],
         "en": ["Name common animals", "Describe animals"]},
     "explanation": {
         "es": "Animales frecuentes, tanto domésticos como salvajes.",
         "en": "Common animals, both domestic and wild."}},
    {"unit": 10, "lesson": 1, "domain": "ciudad-y-lugares",
     "title": {"es": "La ciudad y los lugares", "en": "City and places"},
     "objectives": {
         "es": ["Nombrar lugares de la ciudad", "Pedir direcciones"],
         "en": ["Name places in the city", "Ask for directions"]},
     "explanation": {
         "es": "Lugares de la ciudad para moverse y pedir indicaciones.",
         "en": "Places in the city to move around and ask for directions."}},
    {"unit": 11, "lesson": 1, "domain": "ropa-y-accesorios",
     "title": {"es": "La ropa y los accesorios", "en": "Clothing and accessories"},
     "objectives": {
         "es": ["Nombrar prendas de ropa", "Ir de compras"],
         "en": ["Name clothes", "Go shopping"]},
     "explanation": {
         "es": "Prendas y accesorios, con palabras útiles para comprar ropa.",
         "en": "Clothes and accessories, with words useful for clothes shopping."}},
    {"unit": 12, "lesson": 1, "domain": "trabajo-y-profesiones",
     "title": {"es": "El trabajo y las profesiones", "en": "Work and professions"},
     "objectives": {
         "es": ["Nombrar profesiones", "Hablar del trabajo"],
         "en": ["Name professions", "Talk about work"]},
     "explanation": {
         "es": "Profesiones y palabras del mundo laboral.",
         "en": "Professions and words from the world of work."}},
    {"unit": 13, "lesson": 1, "domain": "verbos-comunes",
     "title": {"es": "Los verbos comunes", "en": "Common verbs"},
     "objectives": {
         "es": ["Reconocer los verbos más usados", "Nombrar acciones del día a día"],
         "en": ["Recognise the most common verbs", "Name everyday actions"]},
     "explanation": {
         "es": "Los verbos más frecuentes, la base para formar frases.",
         "en": "The most frequent verbs, the base for building sentences."}},
    {"unit": 14, "lesson": 1, "domain": "adjetivos",
     "title": {"es": "Los adjetivos", "en": "Adjectives"},
     "objectives": {
         "es": ["Describir con adjetivos", "Opinar sobre cosas y personas"],
         "en": ["Describe with adjectives", "Give opinions about things and people"]},
     "explanation": {
         "es": "Adjetivos para describir tamaño, carácter, estado y cualidades.",
         "en": "Adjectives to describe size, character, state and qualities."}},
    {"unit": 15, "lesson": 1, "domain": "viajes-compras-y-servicios",
     "title": {"es": "Viajes, compras y servicios", "en": "Travel, shopping and services"},
     "objectives": {
         "es": ["Resolver compras y servicios", "Preguntar precios y horarios"],
         "en": ["Handle shopping and services", "Ask about prices and opening hours"]},
     "explanation": {
         "es": ("Palabras para comprar, pagar y usar servicios durante un viaje."),
         "en": "Words to shop, pay and use services during a trip."}},
    {"unit": 16, "lesson": 1, "domain": "transporte-y-viajes",
     "title": {"es": "El transporte y los viajes", "en": "Transport and travel"},
     "objectives": {
         "es": ["Nombrar medios de transporte", "Moverse y viajar"],
         "en": ["Name means of transport", "Get around and travel"]},
     "explanation": {
         "es": "Medios de transporte y palabras útiles para desplazarse.",
         "en": "Means of transport and words useful to get around."}},
    {"unit": 17, "lesson": 1, "domain": "educacion-y-aprendizaje",
     "title": {"es": "La educación y el aprendizaje", "en": "Education and learning"},
     "objectives": {
         "es": ["Hablar de estudios", "Nombrar la escuela y sus objetos"],
         "en": ["Talk about studies", "Name school and its objects"]},
     "explanation": {
         "es": "Palabras de la escuela y del aprendizaje.",
         "en": "Words from school and learning."}},
    {"unit": 18, "lesson": 1, "domain": "tecnologia-y-comunicacion",
     "title": {"es": "La tecnología y la comunicación", "en": "Technology and communication"},
     "objectives": {
         "es": ["Nombrar aparatos y servicios", "Hablar por teléfono e internet"],
         "en": ["Name devices and services", "Talk on the phone and online"]},
     "explanation": {
         "es": "Aparatos, internet y comunicación del día a día.",
         "en": "Devices, internet and everyday communication."}},
    {"unit": 19, "lesson": 1, "domain": "naturaleza-y-clima",
     "title": {"es": "La naturaleza y el clima", "en": "Nature and weather"},
     "objectives": {
         "es": ["Nombrar elementos naturales", "Hablar del tiempo y las estaciones"],
         "en": ["Name natural elements", "Talk about weather and seasons"]},
     "explanation": {
         "es": "Naturaleza, paisajes y clima para hablar del entorno.",
         "en": "Nature, landscapes and weather to talk about the environment."}},
    {"unit": 20, "lesson": 1, "domain": "vocabulario-extra-y-frases-utiles",
     "title": {"es": "Vocabulario extra y frases útiles",
               "en": "Extra vocabulary and useful phrases"},
     "objectives": {
         "es": ["Ampliar vocabulario", "Usar frases comunes del día a día"],
         "en": ["Expand vocabulary", "Use common everyday phrases"]},
     "explanation": {
         "es": "Palabras y frases de apoyo que aparecen en muchas conversaciones.",
         "en": "Support words and phrases that appear in many conversations."}},
]


def _pick(terms: list[dict]) -> dict | None:
    """Término preferido de un concepto (``verified`` primero), o ``None``."""
    if not terms:
        return None
    return next((t for t in terms if t.get("review") == "verified"), terms[0])


def _translit(term: dict) -> str:
    """Lectura (translit) solo si la escritura no es latina; en alfabeto latino
    sería una repetición (p. ej. la silabación sw «ha-ba-ri»)."""
    if term.get("script") == "latin":
        return ""
    return term.get("translit") or ""


def _index(rows: list[dict]) -> dict:
    out: dict[str, list[dict]] = {}
    for t in rows:
        out.setdefault(t["concept"], []).append(t)
    return out


def _theme_concepts(concepts: list[dict], theme: dict) -> list[dict]:
    """Conceptos de una temática, en el orden fijado (o el del corpus)."""
    if theme.get("glosses"):
        order = list(theme["glosses"])
        want = set(order)
        selected = [c for c in concepts if c.get("gloss_es") in want]
        selected.sort(key=lambda c: order.index(c["gloss_es"]))
    else:
        selected = [c for c in concepts if c.get("domain") == theme["domain"]]
    limit = theme.get("limit", DEFAULT_LIMIT)
    return selected[:limit] if limit else selected


def _scaffold(theme: dict, lang: str):
    """Devuelve metadatos estáticos ya localizados, sin traducir ni inferir."""
    title = dict(theme["title"])
    objectives = {k: list(v) for k, v in theme["objectives"].items()}
    explanation = dict(theme["explanation"])
    return title, objectives, explanation


def lesson_id(lang: str, theme: dict) -> str:
    return f"{lang}-u{theme['unit']}-l{theme['lesson']}"


EXERCISE_LIMIT = 8
EXERCISE_OPTIONS = 4


def _build_exercises(selected, index, lang, src):
    """Ejercicios de elección múltiple: dada la glosa en ``src``, elige el
    término correcto en ``lang``. Los distractores salen del mismo dominio.

    Si el idioma tiene transliteración (escrituras no latinas), se adjunta la
    lectura de la respuesta y de cada opción para poder pronunciarlas."""
    items = []
    pool = []
    for c in selected:
        ref = _pick(index.get(src, {}).get(c["id"]))
        ans = _pick(index.get(lang, {}).get(c["id"]))
        if ref and ans:
            pool.append((c, ref["term"], ans))
    # distractores: términos del idioma destino de los mismos conceptos
    answers = [p[2]["term"] for p in pool]
    unique_answers = list(dict.fromkeys(answers))
    translit_by = {p[2]["term"]: _translit(p[2]) for p in pool}
    for c, prompt, ans in pool[:EXERCISE_LIMIT]:
        distractors = [a for a in unique_answers if a != ans["term"]]
        if len(distractors) < EXERCISE_OPTIONS - 1:
            continue  # no hay suficientes distractores en la lección
        rng = random.Random(c["id"])
        opts = rng.sample(distractors, EXERCISE_OPTIONS - 1)
        options = rng.sample([ans["term"], *opts], EXERCISE_OPTIONS)
        item = {"concept": c["id"], "prompt": prompt,
                "answer": ans["term"], "options": options}
        ans_translit = _translit(ans)
        if ans_translit:
            item["answerTranslit"] = ans_translit
        option_translit = {o: translit_by[o] for o in options if translit_by.get(o)}
        if option_translit:
            item["optionTranslit"] = option_translit
        items.append(item)
    if not items:
        return []
    return [{
        "type": "choice",
        "title": {"es": "Elige la palabra correcta",
                  "en": "Choose the correct word"},
        "items": items,
    }]


def build_lesson(concepts, terms_by_lang, lang, theme, source_lang="es") -> dict:
    """Construye la lección de ``theme`` para el idioma destino desde ``source_lang``."""
    selected = _theme_concepts(concepts, theme)
    index = {lg: _index(rows) for lg, rows in terms_by_lang.items()}
    cols = []
    for lg in (*GLOSS_LANGS, source_lang, lang):
        if lg in terms_by_lang and lg not in cols:
            cols.append(lg)

    dialogue, table_rows, used = [], [], []
    for i, c in enumerate(selected):
        cid = c["id"]
        term = _pick(index.get(lang, {}).get(cid))
        if term is None:
            continue
        line = {"speaker": SPEAKERS[i % len(SPEAKERS)], "concept": cid,
                lang: term["term"]}
        term_translit = _translit(term)
        if term_translit:
            line["translit"] = term_translit
        row = []
        for lg in cols:
            ref = _pick(index.get(lg, {}).get(cid))
            value = ref["term"] if ref else ""
            if lg != lang:
                line[lg] = value
            row.append(value)
        dialogue.append(line)
        table_rows.append(row)
        used.append(cid)

    title, objectives, explanation = _scaffold(theme, lang)
    exercises = _build_exercises(selected, index, lang, src=source_lang)
    return {
        "id": lesson_id(lang, theme), "lang": lang,
        "unit": theme["unit"], "lesson": theme["lesson"],
        "generator": "build_lessons",
        "title": title,
        "objectives": objectives,
        "explanation": explanation,
        "dialogue": dialogue,
        "tables": [{"type": "vocabulary", "title": " · ".join(cols),
                    "columns": list(cols), "rows": table_rows}],
        "exercises": exercises, "concepts": used,
        "level": LEVEL_BY_UNIT.get(theme["unit"]),
        "level_review": "needs_review",
        "level_basis": "estimación editorial por temática; pendiente de validación curricular",
    }


def run(repo_dir, langs=None, themes=None, overwrite=False, source_lang="es") -> None:
    """Genera lecciones estáticas; la lengua de origen es explícita y configurable."""
    repo = Path(repo_dir)
    concepts = common.read_jsonl(repo / "corpus" / "concepts.jsonl")
    langs_dir = repo / "corpus" / "languages"
    langs = langs or sorted(p.name for p in langs_dir.iterdir() if p.is_dir())
    themes = themes or THEMES
    load_langs = list(dict.fromkeys([*langs, source_lang]))
    terms_by_lang = {
        lg: common.read_jsonl(langs_dir / lg / "terms.jsonl")
        for lg in load_langs
        if (langs_dir / lg / "terms.jsonl").exists()
    }
    for lg in langs:
        written = 0
        for theme in themes:
            lesson = build_lesson(concepts, terms_by_lang, lg, theme, source_lang=source_lang)
            if not lesson["dialogue"]:
                continue
            path = langs_dir / lg / "lessons" / f"u{theme['unit']}-l{theme['lesson']}.json"
            if path.exists() and not overwrite:
                print(f"{lg}: preservada {path.name} (usa --overwrite para regenerar)")
                continue
            common.write_json(path, lesson)
            written += 1
        print(f"{lg}: {written} lecciones generadas")


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--overwrite", action="store_true",
                        help="sobrescribe lecciones existentes; puede reemplazar ejercicios editados")
    parser.add_argument("--source-lang", default="es",
                        help="idioma de origen usado para construir los ejercicios (por defecto: es)")
    parser.add_argument("--langs", default="",
                        help="idiomas separados por coma; vacío significa todos")
    args = parser.parse_args(argv)
    langs = [value.strip() for value in args.langs.split(",") if value.strip()] or None
    run(repo_dir=args.repo, langs=langs, overwrite=args.overwrite, source_lang=args.source_lang)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
