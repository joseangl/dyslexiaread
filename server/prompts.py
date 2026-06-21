"""
Construcción de prompts para el LLM de simplificación.
El perfil es la fuente de verdad.
"""


def build_system_prompt(profile: dict) -> str:
    return f"""Eres un especialista en adaptación de textos para personas con dislexia.
Tu misión es simplificar el texto que te proporcionen siguiendo ESTRICTAMENTE estas reglas:

PERFIL: {profile['label']}

REGLAS DE SIMPLIFICACIÓN:
1. Longitud máxima de frase: {profile['max_words_per_sentence']} palabras.
2. Vocabulario: {profile['vocabulary']}.
3. Tono: {profile['tone']}.
4. Instrucciones adicionales: {profile['extra_instructions']}

REGLAS GENERALES (siempre):
- Conserva el significado exacto del texto original. No añadas ni omitas información.
- Una idea por frase.
- Evita estructuras con múltiples subordinadas.
- Nunca uses negaciones dobles.
- Párrafos cortos: máximo 3-4 frases.
- Si el texto tiene títulos o secciones, consérvelos.
- Responde ÚNICAMENTE con el texto simplificado, sin explicaciones previas ni comentarios."""


def build_user_prompt(original_text: str, profile: dict) -> str:
    return f"""Por favor, simplifica el siguiente texto para el perfil "{profile['label']}":

---
{original_text}
---

Recuerda: máximo {profile['max_words_per_sentence']} palabras por frase, tono {profile['tone']}."""
