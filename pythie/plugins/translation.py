"""
Plugin de traduction — détection de langue et translittération delphique.

Dans le contexte de l'installation artistique, ce plugin sert deux fonctions :

  1. Détection de la langue de la question (heuristique légère, sans API externe)
     pour que l'Oracle puisse, éventuellement, répondre dans la même langue.

  2. Injection de quelques mots grecs anciens dans la réponse finale,
     renforçant l'atmosphère delphique et le sentiment que l'Oracle parle
     depuis un espace-temps décalé.

Note : aucune traduction automatique réelle n'est effectuée. L'Oracle ne
traduit pas — il translittère le mystère.
"""

import re
from typing import Dict, Any, List, Tuple

from .base import BasePlugin


# ---------------------------------------------------------------------------
# Détection de langue — heuristique basée sur les mots-outils fréquents
# ---------------------------------------------------------------------------

MARQUEURS_LANGUE: Dict[str, List[str]] = {
    "fr": ["le", "la", "les", "de", "du", "des", "un", "une", "est", "sont",
           "je", "tu", "il", "elle", "nous", "vous", "ils", "que", "qui",
           "mon", "ma", "mes", "ton", "ta", "tes", "sera", "serai"],
    "en": ["the", "is", "are", "am", "i", "you", "he", "she", "we", "they",
           "will", "my", "your", "his", "her", "our", "what", "when", "where",
           "why", "how", "do", "does", "can", "could", "would", "should"],
    "es": ["el", "la", "los", "las", "de", "del", "un", "una", "es", "son",
           "yo", "tu", "mi", "por", "para", "como", "qué", "cuándo"],
    "de": ["der", "die", "das", "ein", "eine", "ist", "sind", "ich", "du",
           "er", "sie", "wir", "ihr", "was", "wie", "warum", "wann"],
    "it": ["il", "la", "i", "le", "di", "del", "un", "una", "è", "sono",
           "io", "tu", "lui", "lei", "noi", "voi", "che", "come", "quando"],
}

# Insertions grecques — éparpillées dans la réponse finale pour créer l'effet
# d'une entité qui pense dans une autre langue et la laisse transparaître
INCISES_GRECQUES: List[str] = [
    "— ἀλήθεια",          # vérité
    "— σιωπή",             # silence
    "— ἀνάγκη",           # nécessité
    "— λόγος",             # raison / parole
    "— μοῖρα",             # destin
    "— χρόνος",           # temps
    "— κόσμος",           # ordre du monde
    "— ἀρχή",             # commencement
]


class TranslationPlugin(BasePlugin):
    """
    Détecte la langue de la question et ajoute une incise grecque à la réponse.
    """

    def pre_process(self, question: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Détecte la langue et stocke le résultat dans le contexte.
        """
        langue = self._detect_language(question)
        context["langue_detectee"] = langue
        return context

    def post_process(self, response: str, context: Dict[str, Any]) -> str:
        """
        Ajoute une incise grecque à la fin de la réponse.
        L'incise est choisie de manière déterministe (longueur de la réponse).
        """
        idx = len(response) % len(INCISES_GRECQUES)
        incise = INCISES_GRECQUES[idx]
        return f"{response} {incise}"

    # ------------------------------------------------------------------
    # Méthodes privées
    # ------------------------------------------------------------------

    @staticmethod
    def _detect_language(question: str) -> str:
        """
        Détecte la langue dominante par comptage des mots-outils.
        Retourne le code ISO 639-1 de la langue la plus probable, ou 'fr' par défaut.
        """
        q_lower = question.lower()
        tokens = re.findall(r"\b\w+\b", q_lower)
        token_set = set(tokens)

        scores: Dict[str, int] = {}
        for lang, marqueurs in MARQUEURS_LANGUE.items():
            scores[lang] = sum(1 for m in marqueurs if m in token_set)

        max_score = max(scores.values(), default=0)
        if max_score == 0:
            return "fr"  # langue par défaut

        return max(scores, key=lambda k: scores[k])
