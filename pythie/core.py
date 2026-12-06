"""
Pythie — cœur du système oraculaire (core.py)

Point d'entrée principal de l'installation artistique.
La méthode centrale est `divine(question)` : elle reçoit une question,
la fait traverser la chaîne de plugins, et retourne une réponse qui
varie selon la question sans jamais y répondre réellement.

Corrections par rapport au prototype :
  - Import `random` ajouté
  - `OracularTextGenerator` importé depuis `ml_models`, pas redéfini ici
  - `BasePlugin` importé depuis `plugins.base`
  - La méthode `_metaphorize_response` est conservée comme décoration finale
    mais ne constitue plus le mécanisme principal (remplacé par DivinationPlugin)
"""

import logging
import random
from typing import Dict, Any, List

from pythie.ml_models.text_generator import OracularTextGenerator
from pythie.neural_networks.oracular_network import OracularNeuralNetwork
from pythie.plugins.base import BasePlugin
from pythie.security import PythieSecurity

logger = logging.getLogger(__name__)


class Pythie:
    """
    Ἡ Πυθία — La Pythie : Oracle Interactif pour Installation Artistique.

    Principe de fonctionnement :
      1. La question est validée et assainie par `PythieSecurity`.
      2. Chaque plugin enrichit le contexte (pre_process).
      3. Le réseau neuronal produit une valeur de prédiction (formelle).
      4. Le générateur de texte produit une matière rhétorique de surface.
      5. Chaque plugin transforme la réponse (post_process).
      6. Une métaphore delphique encadre le tout.

    La réponse finale ne répond jamais réellement à la question.
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or self._load_default_config()
        self.security = PythieSecurity(self.config)
        self.text_generator = OracularTextGenerator()
        self.neural_network = OracularNeuralNetwork()
        self.plugins: List[BasePlugin] = self._load_plugins()
        logger.info("Pythie initialisée. L'Oracle est prêt.")

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    @staticmethod
    def _load_default_config() -> Dict[str, Any]:
        """Configuration par défaut inspirée des traditions delphiques."""
        return {
            "language": {
                "primary": "el",   # Grec ancien comme langue de référence
                "fallback": "fr",
            },
            "divination_mode": {
                "method": "neural_prediction",
                "confidence_threshold": 0.7,
            },
            "ethical_constraints": {
                "avoid_direct_predictions": True,
                "metaphorical_response_ratio": 0.6,
            },
            "max_question_length": 500,
        }

    # ------------------------------------------------------------------
    # Chargement des plugins
    # ------------------------------------------------------------------

    @staticmethod
    def _load_plugins() -> List[BasePlugin]:
        """
        Chargement de la chaîne de plugins oraculaires.

        Ordre important :
          1. SentimentAnalysisPlugin — détecte l'affect (pre_process)
          2. DivinationPlugin        — sélectionne l'esquive (pre + post)
          3. TranslationPlugin       — ajoute l'incise grecque (post)
        """
        from pythie.plugins import (
            SentimentAnalysisPlugin,
            DivinationPlugin,
            TranslationPlugin,
        )
        return [
            SentimentAnalysisPlugin(),
            DivinationPlugin(),
            TranslationPlugin(),
        ]

    # ------------------------------------------------------------------
    # Interface publique
    # ------------------------------------------------------------------

    def divine(self, question: str, context: Dict[str, Any] = None) -> str:
        """
        Méthode principale de consultation oraculaire.

        :param question: La question posée par le visiteur.
        :param context:  Contexte optionnel (session, métadonnées).
        :return:         Réponse oraculaire — pertinente en surface, vide en fond.
        """
        context = context or {}
        context["consultation_count"] = context.get("consultation_count", 0) + 1
        n = context["consultation_count"]
        logger.info("Consultation — Q: %s | Context: %s", question, context)
        context["consultation_count"] = context.get("consultation_count", 0) + 1

        # 0.0 au début, puis monte progressivement jusqu’à 1.0
        drift = min(1.0, max(0.0, (n - 5) / 15))
        context["drift"] = drift
        drift_level = int(round(drift * 10))




        # --- Validation et assainissement ---
        try:
            question = self.security.validate_and_sanitize(question)
        except ValueError as exc:
            logger.error("Question invalide : %s", exc)
            return "L'Oracle n'a pas entendu votre question. Reformulez-la, ou pas."

        # --- Pré-traitement par les plugins ---
        for plugin in self.plugins:
            try:
                context = plugin.pre_process(question, context)
            except Exception as exc:
                logger.warning("Plugin %s — erreur pre_process : %s", plugin.name, exc)

        # --- Génération de réponse multi-niveaux ---
        response = self._generate_multilevel_response(question, context)
        import time
        time.sleep(random.uniform(0.8, 1.8))

        # --- Post-traitement par les plugins ---
        for plugin in self.plugins:
            try:
                response = plugin.post_process(response, context)
            except Exception as exc:
                logger.warning("Plugin %s — erreur post_process : %s", plugin.name, exc)

        return response

    # ------------------------------------------------------------------
    # Génération interne
    # ------------------------------------------------------------------

    def _generate_multilevel_response(self, question: str, context: Dict[str, Any]) -> str:
        """
        Pipeline de génération :
          1. Analyse neuronale (produit une valeur formelle)
          2. Génération de texte de surface
          3. Application des contraintes éthiques (métaphorisation)
        """
        # 1. Prédiction neuronale — valeur entre 0 et 1, usage indexatoire
        try:
            neural_prediction = self.neural_network.predict(question)
        except Exception as exc:
            logger.warning("Réseau neuronal — erreur de prédiction : %s", exc)
            neural_prediction = 0.5

        # 2. Génération textuelle
        try:
            text_generation = self.text_generator.generate(
                question, context, neural_prediction
            )
        except Exception as exc:
            logger.warning("Générateur de texte — erreur : %s", exc)
            text_generation = "Ἀπόκριση ἀόριστος"  # Réponse indéterminée

        # 3. Application des contraintes éthiques

        import time
        time.sleep(random.uniform(0.3, 0.9) + context.get("drift", 0.0) * random.uniform(0.8, 2.2))

        return self._apply_ethical_constraints(text_generation)

    def _apply_ethical_constraints(self, response: str) -> str:
        """
        Applique les contraintes éthiques définies dans la configuration.
        Actuellement : métaphorisation systématique.
        """
        constraints = self.config.get("ethical_constraints", {})
        if constraints.get("avoid_direct_predictions", True):
            response = self._metaphorize_response(response)
        return response

    def _metaphorize_response(self, response: str) -> str:
        """
        Encadre la réponse dans une formule délibérément vague.
        Le préambule grec est une ornementation rhétorique,
        pas une traduction du contenu.
        """
        metaphors = [
            "Ὥσπερ ὁ ἄνεμος…",          # Comme le vent…
            "Ἐν τῇ πορείᾳ τῆς ζωῆς…",  # Dans le voyage de la vie…
            "Οἱ θεοὶ ψιθυρίζουσιν…",    # Les dieux murmurent…
            "Ἄκουε, ὦ ζητῶν…",           # Écoute, toi qui cherches…
        ]
        return f"{random.choice(metaphors)} {response}"
