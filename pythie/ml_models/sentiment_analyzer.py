"""
Analyseur de sentiment — couche ml_models.

Ce module expose un analyseur de sentiment réutilisable par plusieurs
composants du projet. Il délègue l'analyse lexicale au plugin
SentimentAnalysisPlugin mais peut être étendu pour intégrer un vrai
modèle de classification (scikit-learn, transformers, etc.).

Dans l'installation artistique, le sentiment détecté influence le *ton*
de la réponse, jamais son contenu informatif.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Mapping affect → score numérique pour un usage programmatique éventuel
AFFECT_TO_SCORE = {
    "espoir": 0.8,
    "curiosite": 0.5,
    "neutre": 0.0,
    "tristesse": -0.5,
    "anxiete": -0.6,
    "colere": -0.8,
}


class SentimentAnalyzer:
    """
    Analyseur de sentiment autonome.

    Peut fonctionner en mode purement lexical (défaut) ou déléguer
    à un modèle externe si sklearn est disponible et qu'un modèle
    entraîné est fourni.
    """

    def __init__(self, model_path: Optional[str] = None):
        self._model = self._load_model(model_path)

    def _load_model(self, model_path: Optional[str]):
        """Tente de charger un classifier sklearn sérialisé (joblib)."""
        if model_path is None:
            return None
        try:
            import joblib
            model = joblib.load(model_path)
            logger.info("Modèle de sentiment chargé : %s", model_path)
            return model
        except ImportError:
            logger.warning("joblib non disponible — mode lexical activé.")
        except Exception as exc:
            logger.warning("Chargement du modèle de sentiment échoué : %s", exc)
        return None

    def analyze(self, text: str) -> dict:
        """
        Analyse le sentiment du texte.

        :param text: Texte à analyser.
        :return:     Dictionnaire {'label': str, 'score': float}
        """
        if self._model is not None:
            return self._analyze_with_model(text)
        return self._analyze_lexical(text)

    def _analyze_with_model(self, text: str) -> dict:
        """Analyse via le modèle sklearn chargé."""
        try:
            prediction = self._model.predict([text])[0]
            score = AFFECT_TO_SCORE.get(prediction, 0.0)
            return {"label": prediction, "score": score}
        except Exception as exc:
            logger.warning("Erreur d'inférence sentiment : %s", exc)
            return self._analyze_lexical(text)

    @staticmethod
    def _analyze_lexical(text: str) -> dict:
        """
        Analyse lexicale légère — réutilise la logique du plugin SentimentAnalysisPlugin
        sans instancier le plugin complet (évite la dépendance circulaire).
        """
        import re
        from pythie.plugins.sentiment_analysis import LEXIQUE

        q_lower = text.lower()
        scores = {affect: 0 for affect in LEXIQUE}

        for affect, mots in LEXIQUE.items():
            for mot in mots:
                if re.search(r"\b" + re.escape(mot) + r"\b", q_lower):
                    scores[affect] += 1

        max_score = max(scores.values())
        if max_score == 0:
            return {"label": "neutre", "score": 0.0}

        dominant = max(scores, key=lambda k: scores[k])
        return {"label": dominant, "score": AFFECT_TO_SCORE.get(dominant, 0.0)}
