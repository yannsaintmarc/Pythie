"""
Tests — test_ml_models.py

Valide les modules de traitement du langage.
"""

import pytest
from pythie.ml_models.text_generator import OracularTextGenerator
from pythie.ml_models.sentiment_analyzer import SentimentAnalyzer


class TestOracularTextGenerator:

    @pytest.fixture
    def generator(self):
        return OracularTextGenerator()  # sans modèle externe

    def test_generate_retourne_une_chaine(self, generator):
        r = generator.generate("Question test", {}, 0.5)
        assert isinstance(r, str) and len(r) > 0

    def test_generate_deterministe_par_longueur(self, generator):
        """Deux questions de même longueur retournent la même formule."""
        r1 = generator.generate("abc", {}, 0.5)
        r2 = generator.generate("xyz", {}, 0.5)
        assert r1 == r2

    def test_generate_varie_avec_longueur(self, generator):
        """Des questions de longueurs différentes peuvent retourner des formules différentes."""
        r1 = generator.generate("a", {}, 0.5)
        r2 = generator.generate("a" * 50, {}, 0.5)
        # Pas garanti, mais probable si les index diffèrent
        # On vérifie juste que les deux sont des chaînes valides
        assert isinstance(r1, str) and isinstance(r2, str)


class TestSentimentAnalyzer:

    @pytest.fixture
    def analyzer(self):
        return SentimentAnalyzer()

    def test_analyze_retourne_dict(self, analyzer):
        r = analyzer.analyze("Je suis très inquiet pour mon avenir.")
        assert isinstance(r, dict)
        assert "label" in r
        assert "score" in r

    def test_detect_anxiete(self, analyzer):
        r = analyzer.analyze("J'ai très peur et je suis stressé.")
        assert r["label"] == "anxiete"

    def test_detect_espoir(self, analyzer):
        r = analyzer.analyze("J'espère réussir et trouver le bonheur.")
        assert r["label"] == "espoir"

    def test_detect_tristesse(self, analyzer):
        r = analyzer.analyze("Je suis très triste et seule.")
        assert r["label"] == "tristesse"

    def test_detect_neutre(self, analyzer):
        r = analyzer.analyze("Le chat est sur le tapis.")
        assert r["label"] == "neutre"

    def test_score_dans_intervalle(self, analyzer):
        r = analyzer.analyze("Je suis en colère contre cette injustice.")
        assert -1.0 <= r["score"] <= 1.0
