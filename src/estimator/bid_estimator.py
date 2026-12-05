"""Moteur de Recommandation d'Architecture (KPS) & Chiffrage Avant-Vente."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
PRICING_PATH = BASE_DIR / "data" / "templates" / "pricing_matrix.json"


def load_pricing_matrix() -> dict[str, Any]:
    return json.loads(PRICING_PATH.read_text(encoding="utf-8"))


def recommend_architecture(analysis: dict[str, Any], cloud_choice: str | None = None) -> list[dict[str, str]]:
    """Construit la matrice d'architecture cible alignée sur les partenaires KPS."""
    caps = set(analysis["capabilities"])
    cloud = cloud_choice or analysis["preferred_cloud"]
    rows = []

    if "mdm" in caps:
        rows.append({
            "Couche": "Intégration & MDM (Golden Record)",
            "Solution Recommandée": "Semarchy xDI + Semarchy xDM",
            "Justification Business": "Référentiel client unique gouverné, traçabilité complète des fusions et conformité audit/KYC.",
        })
    else:
        etl_tool = "Semarchy xDI / Cloud Dataflow" if "GCP" in cloud else ("AWS Glue / Semarchy xDI" if "AWS" in cloud else "Semarchy xDI / IBM DataStage")
        rows.append({
            "Couche": "Intégration de Données (ETL/ELT)",
            "Solution Recommandée": etl_tool,
            "Justification Business": "Orchestration fiable et industrialisation des flux multi-filiales sans ressaisie manuelle.",
        })

    if "dwh_cloud" in caps or "bi" in caps or "ml" in caps:
        if "AWS" in cloud:
            dwh = "Amazon S3 + Amazon Redshift"
        elif "IBM" in cloud:
            dwh = "Google BigQuery ou IBM Db2 Warehouse"
        else:
            dwh = "Google Cloud BigQuery (Partitionné & Clusterisé)"
        rows.append({
            "Couche": "Data Warehouse & Stockage",
            "Solution Recommandée": dwh,
            "Justification Business": "Scalabilité serverless, requêtage analytique rapide et maîtrise des coûts FinOps.",
        })

    if "epm" in caps:
        rows.append({
            "Couche": "Pilotage Financier (EPM)",
            "Solution Recommandée": "IBM Planning Analytics (TM1) + IBM Cognos",
            "Justification Business": "Automatisation budgétaire, suivi Budget vs Réel et simulations multi-scénarios pour le CFO.",
        })

    if "bi" in caps:
        bi_tool = "Looker (GCP)" if "GCP" in cloud else ("Amazon QuickSight" if "AWS" in cloud else "IBM Cognos Analytics / Looker")
        rows.append({
            "Couche": "Business Intelligence (BI)",
            "Solution Recommandée": bi_tool,
            "Justification Business": "KPIs unifiés et gouvernés en temps réel pour la Direction Générale et les filiales.",
        })

    if "ml" in caps:
        ml_tool = "Google Cloud Vertex AI" if "GCP" in cloud else ("Amazon SageMaker" if "AWS" in cloud else "Vertex AI / IBM watsonx.ai")
        rows.append({
            "Couche": "Machine Learning Prédictif",
            "Solution Recommandée": ml_tool,
            "Justification Business": "Prévision des ventes/stocks et anticipation des risques métier avec ré-entraînement automatisé.",
        })

    if "genai" in caps:
        gen_tool = "Vertex AI / Gemini Enterprise" if "GCP" in cloud else ("Amazon Bedrock" if "AWS" in cloud else "IBM watsonx.ai / Gemini Enterprise")
        rows.append({
            "Couche": "IA Générative (Copilot Dirigeant)",
            "Solution Recommandée": gen_tool,
            "Justification Business": "Interrogation des données en langage naturel dans un périmètre privé et sécurisé.",
        })

    return rows


def estimate_bid(
    analysis: dict[str, Any],
    tjm_discount_pct: float = 0.0,
    annual_benefit_eur: float = 180_000.0,
    annual_run_eur: float = 28_000.0,
) -> dict[str, Any]:
    """Calcule le chiffrage détaillé (JH, budget, planning, ROI 3 ans)."""
    matrix = load_pricing_matrix()
    roles_tjm = matrix["roles"]
    modules = matrix["effort_modules_jh"]
    mult = float(analysis["complexity_multiplier"])

    active_modules = ["cadrage"] + list(analysis["capabilities"]) + ["change_mco"]
    role_jh: dict[str, float] = {}

    for mod in active_modules:
        if mod not in modules:
            continue
        for role, jh in modules[mod].items():
            role_jh[role] = role_jh.get(role, 0.0) + jh * mult

    rows = []
    total_jh = 0
    total_build = 0.0
    for role, raw_jh in role_jh.items():
        jh_int = int(math.ceil(raw_jh))
        tjm = round(roles_tjm[role] * (1.0 - tjm_discount_pct / 100.0), 0)
        subtotal = jh_int * tjm
        total_jh += jh_int
        total_build += subtotal
        rows.append({
            "Profil": role,
            "Charge (JH)": jh_int,
            "TJM (€)": int(tjm),
            "Sous-total (€)": int(subtotal),
        })

    breakdown_df = pd.DataFrame(rows).sort_values("Sous-total (€)", ascending=False).reset_index(drop=True)

    # Duration estimation (assuming ~3.2 FTE average team velocity)
    duration_weeks = max(8, int(math.ceil(total_jh / (3.2 * 5.0))))
    licenses_y1 = round(total_build * 0.22, -2)
    total_y1 = total_build + licenses_y1

    # 3-year ROI
    net_annual = annual_benefit_eur - annual_run_eur
    payback_months = round(total_y1 / (net_annual / 12.0), 1) if net_annual > 0 else 999.0
    total_cost_3y = total_y1 + 2 * annual_run_eur
    total_gain_3y = 3 * annual_benefit_eur
    roi_3y_pct = round((total_gain_3y - total_cost_3y) / total_cost_3y * 100.0, 1) if total_cost_3y else 0.0

    # High-level roadmap phases
    p1 = max(2, round(duration_weeks * 0.18))
    p2 = max(3, round(duration_weeks * 0.37))
    p3 = max(2, round(duration_weeks * 0.27))
    p4 = max(1, duration_weeks - (p1 + p2 + p3))
    roadmap = [
        {"Phase": "1. Cadrage & Architecture", "Durée (semaines)": p1, "Livrables": "Ateliers métier, dictionnaire de données, architecture cible validée"},
        {"Phase": "2. Build Socle Data / MDM", "Durée (semaines)": p2, "Livrables": "Pipelines ETL/ELT, référentiel Golden Record / Data Warehouse Cloud"},
        {"Phase": "3. BI, EPM & IA", "Durée (semaines)": p3, "Livrables": "Tableaux de bord Direction, modèles ML / Copilot IA sécurisé"},
        {"Phase": "4. Recette, MEP & Formation", "Durée (semaines)": p4, "Livrables": "Tests utilisateurs (UAT), mise en production, transfert de compétences"},
    ]

    return {
        "breakdown_df": breakdown_df,
        "total_jh": total_jh,
        "total_build_eur": int(total_build),
        "licenses_y1_eur": int(licenses_y1),
        "total_y1_eur": int(total_y1),
        "duration_weeks": duration_weeks,
        "payback_months": payback_months,
        "roi_3y_pct": roi_3y_pct,
        "net_gain_3y_eur": int(total_gain_3y - total_cost_3y),
        "roadmap_df": pd.DataFrame(roadmap),
    }
