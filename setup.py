"""
setup.py — Configuration d'installation du paquet pythie-oracle.
"""

from setuptools import setup, find_packages

with open("requirements.txt") as f:
    # Filtre les commentaires et les lignes vides
    requirements = [
        line.strip()
        for line in f
        if line.strip() and not line.startswith("#") and not line.startswith("# ---")
    ]

setup(
    name="pythie-oracle",
    version="0.1.0",
    author="Installation Artistique",
    description=(
        "Oracle interactif — dispositif informatique volontairement obsolète "
        "qui répond à toutes les questions sans jamais y répondre."
    ),
    long_description=open("docs/ΜΑΝΤΕΙΑ.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    packages=find_packages(exclude=["tests*", "scripts*"]),
    python_requires=">=3.10",
    install_requires=[
        "flask>=3.0.0",
        "flask-socketio>=5.3.6",
        "eventlet>=0.35.0",
    ],
    extras_require={
        "ml": [
            "tensorflow>=2.15.0",
            "scikit-learn>=1.4.0",
            "joblib>=1.3.0",
        ],
        "dev": [
            "pytest>=8.0.0",
            "pytest-cov>=4.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "pythie=pythie.web_interface.app:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
        "Topic :: Artistic Software",
    ],
)
