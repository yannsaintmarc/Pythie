"""
Module de sécurité — pythie/security.py

Dans une installation artistique en accès libre, la sécurité sert à
protéger le dispositif contre :
  - Les entrées vides ou malveillantes (injection, flooding)
  - Les questions excessivement longues (déni de service)
  - Le contenu manifestement inapproprié

Ce module ne censure pas les questions : il les assainit et les normalise
pour que l'Oracle puisse répondre dans tous les cas.
L'Oracle ne refuse jamais de répondre — il esquive.
"""

import logging
import re
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Longueur maximale acceptée pour une question (en caractères)
MAX_QUESTION_LENGTH = 500

# Longueur minimale — une question d'un seul caractère reçoit quand même une réponse
MIN_QUESTION_LENGTH = 1

# Expression régulière pour détecter les séquences de contrôle HTML/script basiques
_RE_SCRIPT = re.compile(r"<[^>]+>", re.IGNORECASE)
_RE_SQL = re.compile(
    r"\b(select|insert|update|delete|drop|union|exec|cast|convert)\b",
    re.IGNORECASE,
)


class PythieSecurity:
    """
    Couche de sécurité et de validation des entrées.

    Responsabilités :
    - Valider la question (longueur, type)
    - Assainir l'entrée (supprimer les balises HTML, limiter la longueur)
    - Logger les tentatives suspectes
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self._max_length = self.config.get("max_question_length", MAX_QUESTION_LENGTH)

    def validate_and_sanitize(self, question: str) -> str:
        """
        Valide et assainit la question.

        :param question: Texte brut soumis par le visiteur.
        :return:         Question normalisée, prête pour l'Oracle.
        :raises ValueError: Si l'entrée est irrecupérable (None, non-string).
        """
        if not isinstance(question, str):
            raise ValueError(f"La question doit être une chaîne, reçu : {type(question)}")

        question = question.strip()

        # Vérification longueur minimale — une question vide reçoit une réponse générique
        if len(question) < MIN_QUESTION_LENGTH:
            logger.debug("Question vide reçue — substitution par la question du silence.")
            return "…"

        # Troncature si trop longue
        if len(question) > self._max_length:
            logger.warning(
                "Question tronquée : %d caractères → %d.", len(question), self._max_length
            )
            question = question[:self._max_length] + "…"

        # Suppression des balises HTML
        question = _RE_SCRIPT.sub("", question)

        # Détection SQL — on ne bloque pas, on normalise
        if _RE_SQL.search(question):
            logger.warning("Séquence SQL détectée dans la question — assainissement.")
            question = _RE_SQL.sub("[?]", question)

        return question

    def check_rate_limit(self, client_id: str, timestamp: float) -> bool:
        """
        Vérifie si le client peut poser une nouvelle question.

        Implémentation simplifiée (pas de stockage persistant) :
        retourne toujours True. À remplacer par une vraie fenêtre glissante
        si l'installation est exposée à un grand flux.

        :param client_id:  Identifiant du client (IP, session ID…).
        :param timestamp:  Timestamp de la requête.
        :return:           True si la requête est autorisée.
        """
        # Placeholder — pour une installation physique, le débit est naturellement limité
        return True
