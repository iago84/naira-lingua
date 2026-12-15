"""Canonical UI copy used by lesson-exercise generators.

These labels are mirrored in js/views/lessons.js and covered by parity tests.
They describe exercise controls only; they do not define answer direction.
"""

LANGUAGES = ("de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh")

TEXT = {
    "choice_title": {
        "de": "Wähle die Antwort", "en": "Choose the answer", "es": "Elige la respuesta",
        "fr": "Choisissez la réponse", "gl": "Escolle a resposta", "hi": "उत्तर चुनें",
        "it": "Scegli la risposta", "ja": "答えを選んでください", "pt": "Escolha a resposta",
        "ru": "Выберите ответ", "sw": "Chagua jibu", "ur": "جواب منتخب کریں", "zh": "选择答案",
    },
    "typing_title": {
        "de": "Schreibe die Übersetzung", "en": "Write the translation", "es": "Escribe la traducción",
        "fr": "Écrivez la traduction", "gl": "Escribe a tradución", "hi": "अनुवाद लिखें",
        "it": "Scrivi la traduzione", "ja": "訳を書いてください", "pt": "Escreva a tradução",
        "ru": "Напишите перевод", "sw": "Andika tafsiri", "ur": "ترجمہ لکھیں", "zh": "写出翻译",
    },
    "listening_title": {
        "de": "Höre zu und antworte", "en": "Listen and answer", "es": "Escucha y responde",
        "fr": "Écoutez et répondez", "gl": "Escoita e responde", "hi": "सुनें और उत्तर दें",
        "it": "Ascolta e rispondi", "ja": "聞いて答えてください", "pt": "Ouça e responda",
        "ru": "Прослушайте и ответьте", "sw": "Sikiliza na ujibu", "ur": "سنیں اور جواب دیں", "zh": "听一听并回答",
    },
    "matching_title": {
        "de": "Ordne die Begriffe zu", "en": "Match the terms", "es": "Relaciona los términos",
        "fr": "Associez les termes", "gl": "Relaciona os termos", "hi": "शब्दों का मिलान करें",
        "it": "Abbina i termini", "ja": "語句を組み合わせてください", "pt": "Associe os termos",
        "ru": "Сопоставьте слова", "sw": "Oanisha maneno", "ur": "الفاظ کا ملاپ کریں", "zh": "匹配词语",
    },
    "ordering_title": {
        "de": "Bringe die Wörter in die richtige Reihenfolge", "en": "Put the words in order", "es": "Ordena la frase",
        "fr": "Remettez les mots dans l’ordre", "gl": "Ordena a frase", "hi": "शब्दों को सही क्रम में रखें",
        "it": "Metti le parole nell’ordine corretto", "ja": "語句を正しい順序に並べてください", "pt": "Ordene a frase",
        "ru": "Расположите слова по порядку", "sw": "Panga maneno kwa mpangilio", "ur": "الفاظ کو درست ترتیب دیں", "zh": "按正确顺序排列词语",
    },
    "typing_prompt": {
        "de": "Übersetze ins Englische", "en": "Translate into English", "es": "Traduce al inglés",
        "fr": "Traduisez en anglais", "gl": "Traduce ao inglés", "hi": "अंग्रेज़ी में अनुवाद करें",
        "it": "Traduci in inglese", "ja": "英語に翻訳してください", "pt": "Traduza para inglês",
        "ru": "Переведите на английский", "sw": "Tafsiri kwa Kiingereza", "ur": "انگریزی میں ترجمہ کریں",
        "zh": "翻译成英语",
    },
    "listening_instruction": {
        "de": "Höre zu und wähle die Bedeutung", "en": "Listen and choose the meaning", "es": "Escucha y elige el significado",
        "fr": "Écoutez et choisissez le sens", "gl": "Escoita e escolle o significado", "hi": "सुनें और अर्थ चुनें",
        "it": "Ascolta e scegli il significato", "ja": "聞いて意味を選んでください", "pt": "Ouça e escolha o significado",
        "ru": "Прослушайте и выберите значение", "sw": "Sikiliza na uchague maana", "ur": "سنیں اور معنی منتخب کریں",
        "zh": "听一听并选择含义",
    },
}

def exercise_text(key, lang):
    """Return verified UI copy for a supported locale; never silently fall back."""
    if lang not in LANGUAGES:
        raise ValueError(f"Unsupported exercise UI language: {lang}")
    try:
        return TEXT[key][lang]
    except KeyError as exc:
        raise ValueError(f"Missing exercise localization: {key}/{lang}") from exc


def validate_catalog():
    missing = {
        key: sorted(set(LANGUAGES) - set(values))
        for key, values in TEXT.items()
        if set(values) != set(LANGUAGES)
    }
    if missing:
        raise ValueError(f"Incomplete exercise localization catalog: {missing}")
    return True
