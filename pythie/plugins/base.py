"""
Classe de base pour tous les plugins oraculaires.
Définit le contrat que chaque plugin doit respecter.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BasePlugin(ABC):
    """
    Classe abstraite dont héritent tous les plugins Pythie.

    Le cycle de vie d'un plugin est :
        1. pre_process  — enrichit le contexte avant la génération
        2. post_process — transforme la réponse brute avant sa diffusion

    Les plugins ne doivent pas lever d'exceptions non gérées :
    une réponse dégradée est préférable à un silence total.
    """

    @abstractmethod
    def pre_process(self, question: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyse la question et enrichit le contexte avant la génération de réponse.

        :param question: Texte brut posé par le visiteur.
        :param context:  Dictionnaire partagé entre tous les plugins.
        :return:         Contexte enrichi (le même objet, modifié sur place, est acceptable).
        """

    @abstractmethod
    def post_process(self, response: str, context: Dict[str, Any]) -> str:
        """
        Transforme ou décore la réponse après génération.

        :param response: Réponse produite par le générateur.
        :param context:  Contexte enrichi par la phase pre_process.
        :return:         Réponse finale (potentiellement modifiée).
        """

    # ------------------------------------------------------------------
    # Méthodes utilitaires optionnelles
    # ------------------------------------------------------------------

    @property
    def name(self) -> str:
        """Nom lisible du plugin (par défaut : nom de la classe)."""
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"<Plugin:{self.name}>"
