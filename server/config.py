"""
Perfiles de simplificación — definen tanto el prompt LLM como los parámetros visuales.
Cada perfil es la fuente de verdad para ambas capas.
"""

PROFILES: dict = {
    "infantil": {
        "label": "Infantil",
        "description": "4–7 años. Frases muy cortas, vocabulario cotidiano, tono lúdico.",
        # ── Prompt hints ──────────────────────────────────────────────────────
        "max_words_per_sentence": 8,
        "vocabulary": "básico y cotidiano, palabras de uso diario",
        "tone": "cálido, lúdico y motivador, como si le hablaras a un niño pequeño",
        "extra_instructions": (
            "Añade un emoji relevante al inicio de cada párrafo. "
            "Usa frases afirmativas. Evita negaciones complejas. "
            "Si hay un concepto difícil, ponlo entre paréntesis con una explicación de una palabra."
        ),
        # ── Display ───────────────────────────────────────────────────────────
        "display": {
            "font_size": 26,
            "line_height": 2.2,
            "letter_spacing": 0.12,
            "word_spacing": 0.25,
            "words_per_line": 5,
            "bg_color": "#FFF8E7",
            "text_color": "#2D2D2D",
            "paragraph_spacing": 28,
            "show_emojis": True,
        },
        # ── TTS ───────────────────────────────────────────────────────────────
        "tts_speed": 0.82,
    },

    "primary": {
        "label": "Primaria",
        "description": "8–12 años. Frases cortas, vocabulario común, estructura clara.",
        "max_words_per_sentence": 12,
        "vocabulary": "común, evita tecnicismos salvo que sean imprescindibles",
        "tone": "cercano y claro, sin ser infantil",
        "extra_instructions": (
            "Si aparece una palabra difícil, añade entre paréntesis una definición muy breve. "
            "Divide los párrafos largos en párrafos de 2-3 frases. "
            "Usa listas con guiones cuando haya enumeraciones."
        ),
        "display": {
            "font_size": 22,
            "line_height": 2.0,
            "letter_spacing": 0.10,
            "word_spacing": 0.20,
            "words_per_line": 7,
            "bg_color": "#F5F5F0",
            "text_color": "#1E1E1E",
            "paragraph_spacing": 24,
            "show_emojis": False,
        },
        "tts_speed": 0.90,
    },

    "secondary": {
        "label": "Secundaria",
        "description": "12–17 años. Frases moderadas, vocabulario medio, glosas opcionales.",
        "max_words_per_sentence": 18,
        "vocabulary": "medio, puedes conservar términos técnicos clave pero explícalos brevemente",
        "tone": "neutral y directo, sin condescendencia",
        "extra_instructions": (
            "Mantén la estructura lógica del texto original. "
            "Usa subtítulos breves si el texto tiene secciones. "
            "Evita frases con más de una subordinada."
        ),
        "display": {
            "font_size": 19,
            "line_height": 1.85,
            "letter_spacing": 0.08,
            "word_spacing": 0.15,
            "words_per_line": 9,
            "bg_color": "#F8F8F8",
            "text_color": "#1A1A1A",
            "paragraph_spacing": 20,
            "show_emojis": False,
        },
        "tts_speed": 0.95,
    },

    "university": {
        "label": "Universitario",
        "description": "17+ años. Conserva terminología técnica, reestructura la sintaxis compleja.",
        "max_words_per_sentence": 22,
        "vocabulary": "técnico del dominio conservado, sin simplificar conceptos específicos",
        "tone": "académico pero claro, sin ambigüedad sintáctica",
        "extra_instructions": (
            "No simplifiques el contenido conceptual. "
            "Divide únicamente las frases gramaticalmente complejas. "
            "Convierte voz pasiva en activa donde sea posible. "
            "Mantén citas, referencias y nomenclatura original."
        ),
        "display": {
            "font_size": 18,
            "line_height": 1.75,
            "letter_spacing": 0.06,
            "word_spacing": 0.12,
            "words_per_line": 11,
            "bg_color": "#FFFFFF",
            "text_color": "#111111",
            "paragraph_spacing": 18,
            "show_emojis": False,
        },
        "tts_speed": 1.0,
    },

    "adult": {
        "label": "Adulto general",
        "description": "18+ años. Lenguaje común amplio, sin infantilizar.",
        "max_words_per_sentence": 15,
        "vocabulary": "común y amplio, evita jerga especializada",
        "tone": "natural y fluido, como en una conversación adulta",
        "extra_instructions": (
            "Prioriza frases activas y directas. "
            "Elimina redundancias y circunloquios. "
            "Conserva el sentido exacto del original."
        ),
        "display": {
            "font_size": 20,
            "line_height": 1.90,
            "letter_spacing": 0.08,
            "word_spacing": 0.15,
            "words_per_line": 8,
            "bg_color": "#FAFAF7",
            "text_color": "#1A1A1A",
            "paragraph_spacing": 22,
            "show_emojis": False,
        },
        "tts_speed": 0.93,
    },
}
