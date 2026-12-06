"""
Utilitaires d'entraînement — neural_networks/training_utils.py

Ces utilitaires permettent, si souhaité, d'entraîner un vrai modèle
de classification sur un corpus de questions labellisées.

Dans le cadre de l'installation artistique, un tel modèle ne sert pas
à produire des réponses pertinentes, mais pourrait par exemple :

  - Classifier le domaine de la question (amour, argent, existentiel…)
    pour alimenter le DivinationPlugin avec plus de précision.
  - Calculer un score de "profondeur" perçue pour adapter le registre.

L'entraînement reste optionnel. Le système fonctionne entièrement
sans modèle ML externe.
"""

import logging
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)


def build_simple_classifier(
    corpus: List[Tuple[str, str]],
    output_path: Optional[str] = None,
):
    """
    Construit et entraîne un classifier de domaine naïf (TF-IDF + LogisticRegression).

    :param corpus:      Liste de (question, label_domaine).
                        Ex : [("Serai-je riche ?", "argent"), ...]
    :param output_path: Si fourni, sauvegarde le modèle via joblib.
    :return:            Le modèle entraîné, ou None si sklearn est absent.
    """
    try:
        from sklearn.pipeline import Pipeline
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        import joblib
    except ImportError:
        logger.error(
            "scikit-learn ou joblib non disponible. "
            "Installez-les avec : pip install scikit-learn joblib"
        )
        return None

    if not corpus:
        logger.error("Corpus vide — impossible d'entraîner un modèle.")
        return None

    texts, labels = zip(*corpus)

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True,
        )),
        ("clf", LogisticRegression(
            max_iter=500,
            C=1.0,
            solver="lbfgs",
            multi_class="auto",
        )),
    ])

    pipeline.fit(texts, labels)
    logger.info("Modèle entraîné sur %d exemples.", len(corpus))

    if output_path:
        joblib.dump(pipeline, output_path)
        logger.info("Modèle sauvegardé : %s", output_path)

    return pipeline


def evaluate_classifier(model, test_corpus: List[Tuple[str, str]]) -> dict:
    """
    Évalue un modèle sur un corpus de test.

    :param model:       Modèle sklearn avec méthode .predict().
    :param test_corpus: Liste de (question, label_attendu).
    :return:            Dictionnaire {'accuracy': float, 'details': dict}.
    """
    if not test_corpus:
        return {"accuracy": 0.0, "details": {}}

    texts, true_labels = zip(*test_corpus)
    predicted = model.predict(texts)

    correct = sum(p == t for p, t in zip(predicted, true_labels))
    accuracy = correct / len(true_labels)

    # Comptage par classe
    details: dict = {}
    for true, pred in zip(true_labels, predicted):
        details.setdefault(true, {"correct": 0, "total": 0})
        details[true]["total"] += 1
        if true == pred:
            details[true]["correct"] += 1

    logger.info("Accuracy : %.2f%%", accuracy * 100)
    return {"accuracy": accuracy, "details": details}
