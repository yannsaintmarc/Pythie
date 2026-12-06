"""
Plugin de divination — cœur artistique du projet.

Logique centrale : analyser la question pour en extraire des signaux
(domaine, affect, longueur, mots-clés) et sélectionner en conséquence
une réponse qui y correspond en apparence mais n'y répond jamais vraiment.

Trois registres d'esquive :
  - La BLAGUE (registre comique, chute absurde)
  - La TAUTOLOGIE (vérité vide, irréfutable)
  - La FORMULE ABSURDE (sens suspendu, oracle qui se dérobe)

L'indexation dans ces listes est déterministe à partir d'un hash de la
question, ce qui garantit que la même question reçoit toujours la même
réponse — cohérence oraculaire.
"""

import hashlib
import re
from typing import Dict, Any, List, Tuple

from .base import BasePlugin


# ---------------------------------------------------------------------------
# Base de données des esquives
# ---------------------------------------------------------------------------

# Chaque entrée est un tuple (pattern_regex | None, réponse).
# Si le pattern est None, l'entrée est générique.
# L'ordre est important : les patterns spécifiques sont testés en premier.

# ---------------------------------------------------------------------------
# Regex par domaine (factorisées pour éviter les erreurs)
# ---------------------------------------------------------------------------

AMOUR_RE = r"\b(amour|aime|aimer|relation|couple|coeur)\b"
ARGENT_RE = r"\b(argent|richesse|fortune|sou|euro|investir|banque)\b"
TRAVAIL_RE = r"\b(travail|emploi|boulot|carrière|patron|job|licenci)\b"
SANTE_RE = r"\b(morir|mort|décès|maladie|santé|médecin|cancer)\b"
DESTIN_RE = r"\b(destin|avenir|futur|demain|sort|prédire)\b"
EXISTENTIEL_RE = r"\b(vie|sens|pourquoi|exist|dieu|univers|vérité)\b"
POLITIQUE_RE = r"\b(politique|élection|vote|président|gouvernement|loi)\b"

ESQUIVES_PAR_DOMAINE: List[Tuple[str | None, str]] = [

    # --- Amour / relations ---
    (AMOUR_RE, "L'amour est comme une chaussette mouillée : on le sent, mais on ne sait pas toujours où il est passé."),
    (AMOUR_RE, "Aimer, c'est regarder ensemble dans la même direction — surtout si cette direction est la sortie."),
    (AMOUR_RE, "Ce qui se ressemble s'assemble. Ce qui ne se ressemble pas aussi, parfois."),

    # --- Argent / finances ---
    (ARGENT_RE, "L'argent ne fait pas le bonheur, mais il permet de louer une meilleure salle pour pleurer."),
    (ARGENT_RE, "Un sou est un sou. Deux sous sont deux sous. La Pythie vous conseille de vérifier."),
    (ARGENT_RE, "La richesse vient à qui sait attendre — ou à qui a un oncle qui sait attendre."),

    # --- Travail / carrière ---
    (TRAVAIL_RE, "Tout vient à point à qui sait travailler — sauf les vacances, qui arrivent trop tard."),
    (TRAVAIL_RE, "Le travail, c'est la santé. Ne rien faire, c'est la conserver. L'Oracle reste neutre sur ce débat."),
    (TRAVAIL_RE, "Chaque porte qui se ferme en ouvre une autre. Cela dit, les couloirs peuvent être longs."),

    # --- Mort / maladie ---
    (SANTE_RE, "La vie est courte, l'art est long, et la file d'attente chez le médecin est éternelle."),
    (SANTE_RE, "Tout ce qui commence finit. Tout ce qui finit avait commencé. La Pythie a vérifié."),

    # --- Avenir / destin ---
    (DESTIN_RE, "L'avenir appartient à ceux qui se lèvent tôt. Les autres ont l'avenir qu'il leur reste."),
    (DESTIN_RE, "Le futur est certain : il viendra après le présent. Pour le reste, la Pythie consulte son agenda."),
    (DESTIN_RE, "Votre destin est tracé — mais à l'encre sympathique."),

    # --- Questions existentielles ---
    (EXISTENTIEL_RE, "La réponse est 42. La question reste à déterminer."),
    (EXISTENTIEL_RE, "L'univers est une réponse qui attend sa question. En attendant, il tourne."),
    (EXISTENTIEL_RE, "Pourquoi ? Parce que. La Pythie n'a pas d'autres explications à fournir pour le moment."),

    # --- Politique ---
    (POLITIQUE_RE, "Tous les partis ont raison sur au moins un point : les autres ont tort."),
    (POLITIQUE_RE, "Le peuple a toujours le gouvernement qu'il mérite — c'est d'ailleurs pour ça qu'il se plaint."),

    # --- Génériques ---
    (None, "La question que vous posez contient sa propre réponse — à condition de bien la retourner."),
    (None, "Il est des vérités que seul le silence sait formuler. La Pythie choisit le silence. Mais verbalement."),
    (None, "Tout est dans tout, et réciproquement. Vous voilà éclairé·e."),
    (None, "La Pythie a consulté les astres. Les astres ont consulté la Pythie. Personne ne sait rien."),
    (None, "Ce que vous cherchez est là où vous ne l'avez pas encore perdu."),
    (None, "Après une longue délibération, l'Oracle confirme : la question était bien formulée."),
    (None, "Votre question mérite une réponse. Toute chose mérite ce qu'elle mérite. C'est dit."),
    (None, "Γνῶθι σεαυτόν — Connais-toi toi-même. Après, on reparlera de toi."),
    (None, "L'Oracle a parlé. Ce qu'il a dit ne regarde que lui, et peut-être les lauriers."),
    (None, "Une chose est sûre : vous avez posé une question. La Pythie en a pris bonne note."),
]


SYMBOLES_DELPHIQUES = [
    "Trépied sacré",
    "Laurier d'Apollon",
    "Serpent Python",
    "Écume prophétique",
    "Vapeurs de la faille",
    "Omphalos — nombril du monde",
    "Encens de laurier",
]

PREAMBULES = [
    "Ὥσπερ ὁ ἄνεμος…",          # Comme le vent…
    "Ἐν τῇ πορείᾳ τῆς ζωῆς…",  # Dans le voyage de la vie…
    "Οἱ θεοὶ ψιθυρίζουσιν…",    # Les dieux murmurent…
    "Ἄκουε, ὦ ζητῶν…",           # Écoute, toi qui cherches…
    "Ἡ Πυθία λέγει…",            # La Pythie dit…
]


# ---------------------------------------------------------------------------
# Plugin
# ---------------------------------------------------------------------------

class DivinationPlugin(BasePlugin):
    """
    Plugin de divination : sélectionne une esquive adaptée à la question
    sans jamais y répondre réellement.
    """

    def pre_process(self, question: str, context: Dict[str, Any]) -> Dict[str, Any]:

        n = int(context.get("consultation_count", 1))
        drift_level = max(0, (n - 6) // 2)
        context["drift_level"] = drift_level

        complexity = self._assess_question_complexity(question)
        context["question_complexity"] = complexity

        h = self._drifted_hash(question, drift_level)

        esquive, misroute = self._select_esquive(
            question,
            h,
            drift_level=drift_level,
            complexity=complexity
        )

        context["misroute"] = misroute
        context["delphic_symbol"] = SYMBOLES_DELPHIQUES[h % len(SYMBOLES_DELPHIQUES)]
        context["preambule"] = PREAMBULES[h % len(PREAMBULES)]
        context["esquive"] = esquive
        context["lucidity_flash"] = ((h >> 8) & 0b111) == 0 if drift_level >= 3 else False

        return context


    def post_process(self, response: str, context: Dict[str, Any]) -> str:
        """
        Remplace la réponse brute par l'esquive sélectionnée,
        encadrée d'un préambule grec et d'une mention du symbole.
        """
        preambule = context.get("preambule", "")
        esquive = context.get("esquive", response)
        symbole = context.get("delphic_symbol", "Mystère")

        return f"{preambule} {esquive}\n\n— {symbole}"

    # ------------------------------------------------------------------
    # Méthodes privées
    # ------------------------------------------------------------------

    @staticmethod
    def _stable_hash(text: str) -> int:
        """Hash MD5 stable pour indexer les réponses de manière déterministe."""
        return int(hashlib.md5(text.strip().lower().encode()).hexdigest(), 16)

    @staticmethod
    def _assess_question_complexity(question: str) -> float:
        """
        Évalue grossièrement la complexité de la question.
        Retourne un float entre 0.0 (simple) et 1.0 (complexe).
        """
        words = question.split()
        length_score = min(1.0, len(words) / 30)
        clause_score = min(1.0, question.count(",") / 5)
        return round((length_score + clause_score) / 2, 2)

    @staticmethod
    def _select_esquive(
        question: str,
        h: int,
        drift_level: int = 0,
        complexity: float = 0.0,
    ) -> tuple[str, bool]:

        q_lower = question.lower()

        domaine_matches = [
            text for pattern, text in ESQUIVES_PAR_DOMAINE
            if pattern is not None and re.search(pattern, q_lower)
        ]

        generiques = [
            text for pattern, text in ESQUIVES_PAR_DOMAINE
            if pattern is None
        ]

        clarity = len(domaine_matches)

        misroute = False

        if drift_level > 0:
            threshold = max(1, 3 - min(2, clarity))
            if drift_level >= threshold:
                misroute = True

            if complexity < 0.25 and drift_level >= 2:
                misroute = True
        lucidity_flash = False
        if drift_level >= 3:
            lucidity_flash = ((h >> 8) & 0b111) == 0
            if lucidity_flash:
                misroute = False

        
        if domaine_matches and not misroute:
            candidates = domaine_matches
        else:
            candidates = generiques

        return candidates[h % len(candidates)], misroute

    @staticmethod
    def _drifted_hash(question: str, drift_level: int) -> int:
        """
        Hash stable mais dépendant d'un niveau de dérive.
        Même question + même drift_level => même résultat.
        """
        salt = f"|drift:{drift_level}"
        return int(hashlib.md5((question.strip().lower() + salt).encode()).hexdigest(), 16)

