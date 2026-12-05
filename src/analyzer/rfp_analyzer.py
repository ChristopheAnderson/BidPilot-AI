"""Analyseur d'Appels d'Offres (RFP) pour E-Ingénieur d'Affaires Data & IA.

Extrait automatiquement :
- Le client, le secteur, le périmètre géographique
- Les briques fonctionnelles détectées (MDM, Data Warehouse Cloud, BI, EPM, ML, GenAI)
- Les enjeux métier, les risques clés et le niveau de complexité
Supporte un mode autonome déterministe + un enrichissement optionnel via Google Gemini.
"""

from __future__ import annotations

import io
import re
from typing import Any


CAPABILITY_KEYWORDS = {
    "mdm": ["mdm", "référentiel client", "referentiel client", "golden record", "doublon", "qualité des données", "qualite des donnees", "semarchy", "kyc", "gouvernance"],
    "dwh_cloud": ["data warehouse", "entrepôt", "entrepot", "etl", "elt", "bigquery", "gcp", "google cloud", "aws", "redshift", "cloud", "migration", "pipeline"],
    "bi": ["tableau de bord", "tableaux de bord", "bi", "reporting", "kpi", "décisionnel", "decisionnel", "looker", "cognos", "power bi", "cockpit"],
    "epm": ["epm", "budget", "budgétaire", "budgetaire", "trésorerie", "tresorerie", "clôture", "cloture", "excel", "planning analytics", "financier", "forecast", "comex"],
    "ml": ["machine learning", "prévision", "prevision", "prédictif", "predictif", "stock", "churn", "modèle", "modele", "scoring"],
    "genai": ["ia générative", "ia generative", "genai", "copilot", "langage naturel", "chatbot", "rag", "text-to-sql", "llm", "watsonx", "vertex ai"],
}

SECTOR_KEYWORDS = {
    "Banque & Assurance": ["banque", "bancaire", "kyc", "bceao", "core banking", "assurance", "crédit"],
    "Distribution & Retail": ["distribution", "retail", "magasin", "entrepôt", "stock", "caisse", "e-commerce"],
    "Industrie & Logistique": ["logistique", "industriel", "supply chain", "usine", "filiale", "comex", "trésorerie"],
}


def extract_text_from_upload(file_bytes: bytes, filename: str) -> str:
    """Extrait le texte d'un fichier TXT, MD ou PDF."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(file_bytes))
            return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
        except Exception:
            return file_bytes.decode("utf-8", errors="ignore")
    return file_bytes.decode("utf-8", errors="ignore")


def analyze_rfp(rfp_text: str) -> dict[str, Any]:
    """Qualifie un cahier des charges client et retourne un diagnostic structuré."""
    text_clean = rfp_text.strip()
    lower = text_clean.lower()

    # Extract client / title from first non-empty lines
    lines = [ln.strip() for ln in text_clean.splitlines() if ln.strip()]
    title = lines[0] if lines else "Projet Data & IA Client"
    client_name = title.split("—")[-1].strip() if "—" in title else title[:60]

    # Detect sector
    sector = "Services & Entreprises"
    best_hits = 0
    for sec, kws in SECTOR_KEYWORDS.items():
        hits = sum(1 for k in kws if k in lower)
        if hits > best_hits:
            best_hits = hits
            sector = sec

    # Detect required capabilities
    detected_caps = []
    for cap, kws in CAPABILITY_KEYWORDS.items():
        if any(k in lower for k in kws):
            detected_caps.append(cap)
    if not detected_caps:
        detected_caps = ["dwh_cloud", "bi"]

    # Detect cloud preference
    preferred_cloud = "GCP"
    if "aws" in lower and "gcp" not in lower and "google cloud" not in lower and "bigquery" not in lower:
        preferred_cloud = "AWS"
    elif "ibm" in lower and "epm" in detected_caps and "gcp" not in lower:
        preferred_cloud = "IBM / Hybride"

    # Extract risks automatically
    risks = []
    if "doublon" in lower or "mdm" in detected_caps:
        risks.append("Qualité des données hétérogène entre filiales : prévoir une phase de profilage et de Data Stewardship.")
    if "rgpd" in lower or "kyc" in lower or "confidentialité" in lower or "bancaire" in lower:
        risks.append("Exigences élevées de sécurité et conformité (chiffrement, IAM, auditabilité des accès et des fusions).")
    if "excel" in lower or "changement" in lower or "formation" in lower:
        risks.append("Résistance au changement des équipes habituées à Excel : intégrer un plan de formation et d'adoption.")
    if "finops" in lower or "coût" in lower or "50 millions" in lower:
        risks.append("Maîtrise des coûts Cloud (FinOps) : partitionnement, clustering et monitoring budgétaire dès le cadrage.")
    if "genai" in detected_caps:
        risks.append("Sécurité de l'IA Générative : déploiement en environnement privé sans ré-entraînement sur les données client.")
    if not risks:
        risks.append("Alignement des KPIs métier entre filiales et disponibilité des référents fonctionnels.")

    # Extract key objectives (bullet lines)
    objectives = [
        re.sub(r"^[-•*]\s*", "", ln)
        for ln in lines
        if ln.startswith(("-", "•", "*")) and len(ln) > 20
    ][:6]
    if not objectives:
        objectives = [
            "Unifier et fiabiliser les données multi-sources au sein d'une plateforme gouvernée.",
            "Automatiser le pilotage décisionnel et réduire les délais de reporting.",
            "Industrialiser une solution évolutive créatrice de valeur financière mesurable.",
        ]

    # Complexity level
    n_caps = len(detected_caps)
    if n_caps >= 4 or "8 filiales" in lower or "450 000" in lower:
        complexity = "Élevée"
        complexity_mult = 1.20
    elif n_caps >= 3:
        complexity = "Moyenne"
        complexity_mult = 1.00
    else:
        complexity = "Modérée"
        complexity_mult = 0.85

    return {
        "client_name": client_name,
        "sector": sector,
        "preferred_cloud": preferred_cloud,
        "capabilities": detected_caps,
        "objectives": objectives,
        "risks": risks,
        "complexity": complexity,
        "complexity_multiplier": complexity_mult,
        "word_count": len(text_clean.split()),
    }
