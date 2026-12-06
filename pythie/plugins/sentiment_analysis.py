"""
Plugin d'analyse de sentiment — sans dépendance externe.

Analyse le registre émotionnel de la question (anxiété, espoir, colère,
tristesse, curiosité neutre) pour adapter le *ton* de la réponse oraculaire.
Le contenu reste une esquive, mais l'enveloppe émotionnelle est accordée
à ce que le visiteur semble ressentir : l'Oracle est empathique dans la forme,
vide dans le fond.
"""

import re
from typing import Dict, Any, List, Tuple

from .base import BasePlugin


# ---------------------------------------------------------------------------
# Lexique de sentiment — approche lexicale légère, sans ML
# ---------------------------------------------------------------------------

LEXIQUE: Dict[str, List[str]] = {
    "anxiete": [
        "peur", "angoisse", "inquiet", "inquiète", "stress", "anxieux", "anxieuse",
        "craindre", "crainte", "risque", "danger", "perdre", "échouer", "rater",
        "terrible", "catastrophe", "désastre", "problème", "souci",
    ],
    "espoir": [
        "espoir", "espère", "rêve", "réussir", "succès", "chance", "bonheur",
        "améliorer", "changer", "gagner", "trouver", "avancer", "progresser",
        "mieux", "positif", "beau", "merveilleux",
    ],
    "colere": [
        "colère", "énervé", "furieux", "furieuse", "injuste", "injustice",
        "trahison", "trahi", "marre", "ras-le-bol", "insupportable", "scandale",
        "honte", "mensonge", "menteur",
    ],
    "tristesse": [
        "triste", "tristesse", "déprimé", "déprimée", "pleurer", "larmes",
        "seul", "seule", "solitude", "manque", "perdu", "perdue", "chagrin",
        "douleur", "souffrir", "souffrance",
    ],
    "curiosite": [
        "pourquoi", "comment", "quand", "qui", "quoi", "où", "lequel",
        "laquelle", "expliquer", "comprendre", "savoir", "découvrir",
    ],
}

# Modulations de ton associées à chaque affect
MODULATIONS: Dict[str, str] = {
    "anxiete": (
        "L'Oracle perçoit votre inquiétude. Il la prend très au sérieux. "
        "C'est pourquoi il vous répond avec tout le soin qui lui reste."
    ),
    "espoir": (
        "L'Oracle reconnaît dans votre question l'élan de quelqu'un qui espère. "
        "Cet élan est noble. Le reste est variable."
    ),
    "colere": (
        "L'Oracle entend votre courroux. Il ne le prend pas personnellement. "
        "Il répond néanmoins."
    ),
    "tristesse": (
        "L'Oracle perçoit une ombre dans votre question. "
        "Il vous répond depuis son propre silence."
    ),
    "curiosite": (
        "L'Oracle apprécie les questions bien formulées. "
        "Il en a rarement de telles. La vôtre en est une."
    ),
    "neutre": (
        "L'Oracle vous répond avec l'impartialité d'une balance dont les deux plateaux sont vides."
    ),
}


class SentimentAnalysisPlugin(BasePlugin):
    """
    Détecte le registre émotionnel dominant de la question
    et injecte une modulation de ton dans le contexte.
    """

    def pre_process(self, question: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Détecte le sentiment dominant et stocke la modulation de ton.
        """
        affect = self._detect_affect(question)
        context["affect"] = affect
        context["ton_modulation"] = MODULATIONS.get(affect, MODULATIONS["neutre"])
        return context

    def post_process(self, response: str, context: Dict[str, Any]) -> str:
        """
        Préfixe la réponse avec la modulation émotionnelle détectée.
        """
        modulation = context.get("ton_modulation", "")
        if modulation:
            return f"{modulation}\n\n{response}"
        return response

    # ------------------------------------------------------------------
    # Méthodes privées
    # ------------------------------------------------------------------

    @staticmethod
    def _detect_affect(question: str) -> str:
        """
        Retourne le label d'affect dominant ou 'neutre'.
        Méthode : comptage pondéré des occurrences lexicales.
        """
        q_lower = question.lower()
        scores: Dict[str, int] = {affect: 0 for affect in LEXIQUE}

        for affect, mots in LEXIQUE.items():
            for mot in mots:
                # \b pour les frontières de mots — évite les faux positifs
                if re.search(r"\b" + re.escape(mot) + r"\b", q_lower):
                    scores[affect] += 1

        max_score = max(scores.values())
        if max_score == 0:
            return "neutre"

        # En cas d'égalité, priorité à l'ordre de déclaration du dict
        dominant = max(scores, key=lambda k: scores[k])
        return dominant
