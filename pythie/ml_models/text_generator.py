"""
Générateur de texte oraculaire.

Dans le cadre artistique du projet, ce module ne génère PAS de réponses
pertinentes — c'est délibéré. Il produit une « matière brute » rhétorique
qui sera ensuite transformée par les plugins, notamment le DivinationPlugin
qui substitue systématiquement l'esquive à tout contenu informatif.

Le modèle IA externe (TensorFlow/Keras) est optionnel. S'il est absent,
le générateur bascule sur un mode délibérément creux et formel,
cohérent avec l'esthétique de l'Oracle obsolète.
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class OracularTextGenerator:
    """
    Générateur de texte de première passe.

    Produit un texte de surface — structurellement oraculaire,
    sémantiquement vide — qui sera transformé par la chaîne de plugins.
    """

    # Formules de génération par défaut, tirées par longueur de question
    _FORMULES_PAR_DEFAUT = [
        "Ce qui est caché le restera jusqu'à ce qu'il ne soit plus caché.",
        "La réponse précède la question dans l'ordre des choses profondes.",
        "L'Oracle a consulté ses sources. Ses sources ont gardé le silence.",
        "Tout signe mérite interprétation. Toute interprétation mérite un signe.",
        "Ce que vous demandez est précisément ce qui ne peut être dit.",
        "Les dieux parlent par métaphores. La métaphore parle par énigmes. L'énigme se tait.",
        "L'Oracle sait. L'Oracle ne dit pas. L'Oracle vous regarde.",
    ]

    def __init__(self, model_path: Optional[str] = None):
        self.model = self._load_generative_model(model_path)

    def _load_generative_model(self, model_path: Optional[str]):
        """
        Tente de charger un modèle Keras depuis model_path.
        En cas d'absence de TensorFlow ou de modèle, retourne None
        (mode dégradé artistiquement assumé).
        """
        if model_path is None:
            return None
        try:
            import tensorflow as tf
            model = tf.keras.models.load_model(model_path)
            logger.info("Modèle génératif chargé depuis : %s", model_path)
            return model
        except ImportError:
            logger.warning("TensorFlow non disponible — mode sans modèle activé.")
        except Exception as exc:
            logger.warning("Impossible de charger le modèle (%s) — mode sans modèle activé.", exc)
        return None

    def generate(self, question: str, context: Dict[str, Any], neural_prediction: Any) -> str:
        """
        Génère une réponse de première passe.

        :param question:          Question posée par le visiteur.
        :param context:           Contexte enrichi par les plugins.
        :param neural_prediction: Prédiction brute du réseau neuronal (peut être None).
        :return:                  Texte oraculaire de surface.
        """
        if self.model is not None:
            try:
                return self._generate_from_model(question, context)
            except Exception as exc:
                logger.warning("Erreur de génération par le modèle : %s", exc)

        return self._default_generation(question, context)

    def _generate_from_model(self, question: str, context: Dict[str, Any]) -> str:
        """
        Génération via le modèle Keras chargé.
        La logique réelle dépend de l'architecture du modèle — à spécialiser.
        """
        # Placeholder : le modèle reçoit la question encodée et retourne un vecteur.
        # Ici, on retombe volontairement sur le mode par défaut pour ne pas briser
        # l'intention artistique avec une vraie réponse pertinente.
        return self._default_generation(question, context)

    def _default_generation(self, question: str, context: Dict[str, Any]) -> str:
        """
        Génération sans modèle — sélection déterministe par longueur de question.
        """
        idx = len(question.strip()) % len(self._FORMULES_PAR_DEFAUT)
        return self._FORMULES_PAR_DEFAUT[idx]
