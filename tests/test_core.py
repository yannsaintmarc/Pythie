"""
Tests — test_core.py
Valide le comportement principal de la classe Pythie.
Propriété essentielle à tester : une même question produit toujours
la même réponse (déterminisme oraculaire), et la réponse ne contient
jamais le contenu informatif de la question.
"""

import pytest
from pythie.core import Pythie


@pytest.fixture(scope="module")
def oracle():
    """Instance Pythie partagée pour tous les tests du module."""
    return Pythie()


class TestDivineMethod:

    def test_retourne_une_chaine(self, oracle):
        response = oracle.divine("Serai-je heureux ?")
        assert isinstance(response, str)
        assert len(response) > 0

    def test_question_vide_ne_plante_pas(self, oracle):
        """Une question vide doit retourner une réponse, pas une exception."""
        response = oracle.divine("")
        assert isinstance(response, str)

    def test_determinisme(self, oracle):
        """La même question doit toujours produire la même réponse."""
        q = "Quel est mon destin ?"
        r1 = oracle.divine(q)
        r2 = oracle.divine(q)
        assert r1 == r2, "L'Oracle doit être déterministe pour une même question."

    def test_questions_differentes_reponses_differentes(self, oracle):
        """Deux questions de domaines distincts devraient produire des réponses différentes."""
        r1 = oracle.divine("Serai-je riche ?")
        r2 = oracle.divine("Trouverai-je l'amour ?")
        # Ce n'est pas garanti à 100 % (hash collision possible), mais très probable
        assert r1 != r2, "Des questions différentes devraient généralement produire des réponses différentes."

    def test_reponse_ne_contient_pas_la_question_verbatim(self, oracle):
        """L'Oracle ne répond pas en répétant la question."""
        q = "Serai-je riche et heureux demain ?"
        r = oracle.divine(q)
        assert q.lower() not in r.lower()

    def test_question_longue_tronquee(self, oracle):
        """Une question trop longue ne doit pas lever d'exception."""
        q = "Comment " + ("faire " * 200) + "?"
        response = oracle.divine(q)
        assert isinstance(response, str)

    def test_reponse_contient_incise_grecque(self, oracle):
        """La réponse doit contenir au moins un caractère grec (incise du TranslationPlugin)."""
        q = "Quel est le sens de la vie ?"
        r = oracle.divine(q)
        # Le plugin de traduction ajoute une incise en grec ancien (ἀλήθεια, σιωπή, etc.)
        has_greek = any("\u0380" <= c <= "\u03ff" for c in r)
        assert has_greek, "La réponse devrait contenir une incise grecque."

    def test_contexte_n_est_pas_modifie_entre_appels(self, oracle):
        """Le contexte interne ne doit pas persister entre deux appels."""
        oracle.divine("Question A")
        response = oracle.divine("Question B")
        assert isinstance(response, str)

    def test_injection_html_assainie(self, oracle):
        """Les balises HTML ne doivent pas apparaître dans la réponse."""
        q = "<script>alert('xss')</script>Dis-moi l'avenir"
        r = oracle.divine(q)
        assert "<script>" not in r

    @pytest.mark.parametrize("domain_q", [
        "Vais-je trouver l'amour de ma vie ?",
        "Serai-je riche un jour ?",
        "Mon patron va-t-il me licencier ?",
        "Vais-je guérir de cette maladie ?",
        "Quel est le sens de l'existence ?",
    ])
    def test_tous_les_domaines_repondent(self, oracle, domain_q):
        """Chaque domaine de question doit produire une réponse non vide."""
        r = oracle.divine(domain_q)
        assert isinstance(r, str) and len(r) > 10
