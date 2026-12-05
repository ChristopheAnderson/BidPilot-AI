"""Conseiller Stratégique Avant-Vente Multi-LLM pour BidPilot AI.

Lit automatiquement les clés API depuis .env (Groq, NVIDIA NIM, OpenRouter, Gemini)
et génère un coaching avant-vente sur-mesure pour tout cahier des charges (RFP) :
- Synthèse exécutive pour la proposition commerciale
- 3 arguments de vente différenciants (alignés Semarchy, GCP, AWS, IBM)
- Top 3 objections probables du CFO/CTO et leurs réponses prêtes
"""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[2]


def _load_env_file() -> dict[str, str]:
    env_vals = dict(os.environ)
    try:
        import streamlit as st
        for k, v in st.secrets.items():
            if isinstance(v, str):
                env_vals.setdefault(str(k), v)
    except Exception:
        pass
    env_path = BASE_DIR / ".env"
    if env_path.exists():
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vals.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env_vals


def _call_openai_compat(url: str, api_key: str, model: str, system: str, user: str, max_tokens: int = 900) -> str | None:
    if not api_key:
        return None
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.3,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "BidPilotAI/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=22) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return (body["choices"][0]["message"].get("content") or "").strip() or None


def generate_presales_coaching(
    rfp_text: str,
    analysis: dict[str, Any],
    arch_rows: list[dict[str, str]],
    bid: dict[str, Any],
    cloud_choice: str,
) -> tuple[str, str]:
    """Génère une note stratégique avant-vente via Multi-LLM (avec fallback propre)."""
    env = _load_env_file()
    stack_summary = ", ".join(r["Solution Recommandée"] for r in arch_rows)

    system = (
        "Tu es un Directeur Avant-Vente & Ingénieur d'Affaires Senior dans une ESN Data & IA "
        "(spécialisée Semarchy, Google Cloud Platform, AWS et IBM). "
        "Réponds en français structuré en Markdown, clair, concis et orienté ROI."
    )
    user = f"""Analyse cet appel d'offres client et prépare la stratégie de soutenance :

Client : {analysis['client_name']} ({analysis['sector']})
Cloud cible : {cloud_choice}
Stack recommandée : {stack_summary}
Chiffrage : {bid['total_jh']} JH | Investissement An 1 : {bid['total_y1_eur']} € | ROI 3 ans : +{bid['roi_3y_pct']} % (Payback {bid['payback_months']} mois)

Extrait RFP :
{rfp_text[:1800]}

Produis exactement 3 sections concises en Markdown :
1. **Pitch Exécutif (3 phrases)** pour l'introduction de la soutenance devant le DG/CFO.
2. **3 Arguments Différenciants** (liant technologie {stack_summary} et valeur financière).
3. **Top 3 Objections Probables (CFO / CTO) & Réponses Prêtes**.
"""

    providers = [
        ("Groq (gpt-oss-120b)", "https://api.groq.com/openai/v1/chat/completions", env.get("GROQ_API_KEY", ""), "openai/gpt-oss-120b"),
        ("Groq (gpt-oss-20b)", "https://api.groq.com/openai/v1/chat/completions", env.get("GROQ_API_KEY", ""), "openai/gpt-oss-20b"),
        ("NVIDIA NIM", "https://integrate.api.nvidia.com/v1/chat/completions", env.get("NVIDIA_API_KEY", ""), env.get("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")),
        ("OpenRouter", "https://openrouter.ai/api/v1/chat/completions", env.get("OPENROUTER_API_KEY", ""), "openai/gpt-oss-20b:free"),
    ]

    for label, url, key, model in providers:
        if not key:
            continue
        try:
            txt = _call_openai_compat(url, key, model, system, user, max_tokens=1400)
            if txt:
                return txt, label
        except Exception:
            continue

    fallback = (
        f"### 1. Pitch Exécutif\n"
        f"Pour **{analysis['client_name']}**, nous proposons une architecture pragmatique (**{stack_summary}**) "
        f"déployée en **{bid['duration_weeks']} semaines** pour un investissement Année 1 de **{bid['total_y1_eur']:,} €**, "
        f"autofinancée en **{bid['payback_months']} mois** (ROI 3 ans : **+{bid['roi_3y_pct']} %**).\n\n"
        f"### 2. Arguments Différenciants\n"
        f"- **Approche valeur métier & ROI** : chaque lot technique est relié à un KPI financier mesurable.\n"
        f"- **Architecture éprouvée et gouvernée** : alignée sur les standards grands comptes ({cloud_choice}).\n"
        f"- **Maîtrise des risques** : déploiement progressif par lots avec transfert de compétences.\n\n"
        f"### 3. Objections & Réponses\n"
        f"- *« Le budget semble élevé »* → Démontrer le Payback de {bid['payback_months']} mois et proposer un lot 1 POC.\n"
        f"- *« Nos équipes utilisent Excel »* → Intégrer des ateliers d'adoption et un accompagnement au changement.\n"
        f"- *« Quid de la sécurité des données ? »* → Environnement Cloud isolé, chiffrement et gouvernance IAM."
    ).replace(",", " ")
    return fallback, "Mode Autonome"
