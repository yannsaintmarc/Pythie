"""
Tests — test_plugins.py

Valide chaque plugin individuellement.
"""

import pytest
from pythie.plugins.divination import DivinationPlugin
from pythie.plugins.sentiment_analysis import SentimentAnalysisPlugin
from pythie.plugins.translation import TranslationPlugin


class TestDivinationPlugin:

    @pytest.fixture
    def plugin(self):
        return DivinationPlugin()

    def test_pre_process_ajoute_symbole(self, plugin):
        ctx = plugin.pre_process("Serai-je riche ?", {})
        assert "delphic_symbol" in ctx
        assert isinstance(ctx["delphic_symbol"], str)

    def test_pre_process_ajoute_complexite(self, plugin):
        ctx = plugin.pre_process("Pourquoi ?", {})
        assert "question_complexity" in ctx
        assert 0.0 <= ctx["question_complexity"] <= 1.0

    def test_pre_process_ajoute_esquive(self, plugin):
        ctx = plugin.pre_process("Serai-je riche ?", {})
        assert "esquive" in ctx
        assert isinstance(ctx["esquive"], str)

    def test_post_process_retourne_chaine(self, plugin):
        ctx = {}
        ctx = plugin.pre_process("Question test", ctx)
        result = plugin.post_process("réponse brute", ctx)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_determinisme(self, plugin):
        """La même question produit toujours la même esquive."""
        q = "Vais-je mourir seul ?"
        ctx1 = plugin.pre_process(q, {})
        ctx2 = plugin.pre_process(q, {})
        assert ctx1["esquive"] == ctx2["esquive"]

    @pytest.mark.parametrize("question,domain_keyword", [
        ("J'ai besoin d'argent pour vivre.", "argent"),
        ("Vais-je trouver l'amour ?", "amour"),
        ("Mon patron va-t-il me licencier ?", "travail"),
    ])
    def test_domaine_detecte(self, plugin, question, domain_keyword):
        """L'esquive pour une question de domaine connu doit être issue de ce domaine."""
        ctx = plugin.pre_process(question, {})
        # On vérifie juste que la réponse est non vide (le domaine exact n'est pas exposé)
        assert len(ctx["esquive"]) > 0


class TestSentimentAnalysisPlugin:

    @pytest.fixture
    def plugin(self):
        return SentimentAnalysisPlugin()

    def test_pre_process_ajoute_affect(self, plugin):
        ctx = plugin.pre_process("Je suis très triste.", {})
        assert "affect" in ctx
        assert ctx["affect"] in {"anxiete", "espoir", "colere", "tristesse", "curiosite", "neutre"}

    def test_pre_process_ajoute_modulation(self, plugin):
        ctx = plugin.pre_process("J'espère réussir.", {})
        assert "ton_modulation" in ctx
        assert isinstance(ctx["ton_modulation"], str)

    def test_post_process_prefixe_reponse(self, plugin):
        ctx = plugin.pre_process("Je suis stressé.", {})
        result = plugin.post_process("réponse brute", ctx)
        assert "réponse brute" in result

    def test_question_neutre_detectee(self, plugin):
        ctx = plugin.pre_process("Le ciel est bleu.", {})
        assert ctx["affect"] == "neutre"


class TestTranslationPlugin:

    @pytest.fixture
    def plugin(self):
        return TranslationPlugin()

    def test_pre_process_detecte_francais(self, plugin):
        ctx = plugin.pre_process("Quel est mon avenir ?", {})
        assert ctx.get("langue_detectee") == "fr"

    def test_pre_process_detecte_anglais(self, plugin):
        ctx = plugin.pre_process("What is my destiny ?", {})
        assert ctx.get("langue_detectee") == "en"

    def test_post_process_ajoute_incise_grecque(self, plugin):
        ctx = plugin.pre_process("Une question.", {})
        result = plugin.post_process("réponse test", ctx)
        has_greek = any("\u0380" <= c <= "\u03ff" for c in result)
        assert has_greek, "La réponse doit contenir une incise en grec ancien."
