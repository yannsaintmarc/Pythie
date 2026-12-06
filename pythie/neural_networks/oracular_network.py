"""
Réseau neuronal oraculaire — neural_networks/oracular_network.py

Dans le projet Pythie, ce module incarne la tension centrale de l'installation :
un dispositif qui *a l'air* de faire quelque chose de computationnellement
sérieux, mais dont la sortie est délibérément indifférente à l'entrée.

Le réseau « prédit » — mais sa prédiction n'est pas la réponse.
C'est une couche de légitimité formelle, comme le trépied de la Pythie :
l'appareil rituel qui justifie la parole, sans en déterminer le contenu.

Architecture : sans modèle externe, le réseau produit une valeur pseudo-aléatoire
déterministe (hash de la question) qui influence l'indexation des réponses,
non leur sens.
"""

import hashlib
import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)


class OracularNeuralNetwork:
    """
    Réseau neuronal oraculaire.

    En l'absence de modèle chargé, retourne une "prédiction" déterministe
    basée sur un hash de la question. Avec un modèle, délègue l'inférence.

    La valeur retournée est toujours un float dans [0, 1].
    """

    def __init__(self, model_path: Optional[str] = None):
        self._model = self._load_model(model_path)

    def _load_model(self, model_path: Optional[str]):
        """
        Tente de charger un modèle Keras/TensorFlow.
        Retourne None si TF est absent ou si le chemin est invalide.
        """
        if model_path is None:
            return None
        try:
            import tensorflow as tf
            model = tf.keras.models.load_model(model_path)
            logger.info("Réseau neuronal chargé depuis : %s", model_path)
            return model
        except ImportError:
            logger.warning(
                "TensorFlow non disponible — réseau neuronal en mode symbolique."
            )
        except Exception as exc:
            logger.warning(
                "Chargement du réseau neuronal échoué (%s) — mode symbolique.", exc
            )
        return None

    def predict(self, question: str) -> float:
        """
        Produit une valeur de prédiction pour la question donnée.

        :param question: Texte de la question.
        :return:         Float dans [0.0, 1.0] — score pseudo-oracle.
        """
        if self._model is not None:
            return self._predict_with_model(question)
        return self._symbolic_prediction(question)

    def _predict_with_model(self, question: str) -> float:
        """Inférence via le modèle chargé."""
        try:
            result = self._model.predict([question])
            # On suppose un output scalaire — à adapter selon l'architecture réelle
            value = float(result[0]) if hasattr(result, "__iter__") else float(result)
            return max(0.0, min(1.0, value))  # clamp [0, 1]
        except Exception as exc:
            logger.warning("Erreur d'inférence du réseau : %s", exc)
            return self._symbolic_prediction(question)

    @staticmethod
    def _symbolic_prediction(question: str) -> float:
        """
        Prédiction symbolique — hash déterministe normalisé dans [0, 1].
        La même question produit toujours la même valeur.
        Artistiquement : l'Oracle est cohérent, même dans son silence.
        """
        digest = int(hashlib.sha256(question.strip().encode()).hexdigest(), 16)
        # Normalisation sur 64 bits pour un float stable
        return (digest % 10_000) / 10_000.0
