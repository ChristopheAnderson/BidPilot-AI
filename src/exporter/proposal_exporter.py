"""Exportateur de Proposition Commerciale (Markdown & HTML imprimable PDF)."""

from __future__ import annotations

from datetime import date
from typing import Any


def _fmt_eur(val: float | int) -> str:
    return f"{int(val):,} €".replace(",", " ")


def build_proposal_markdown(
    analysis: dict[str, Any],
    arch_rows: list[dict[str, str]],
    bid: dict[str, Any],
    cloud_choice: str,
) -> str:
    today = date.today().strftime("%d/%m/%Y")
    obj_md = "\n".join(f"- {o}" for o in analysis["objectives"])
    risk_md = "\n".join(f"- {r}" for r in analysis["risks"])

    arch_md = "| Couche | Solution Recommandée | Justification Business |\n| :--- | :--- | :--- |\n"
    for r in arch_rows:
        arch_md += f"| {r['Couche']} | **{r['Solution Recommandée']}** | {r['Justification Business']} |\n"

    cost_md = "| Profil | Charge (JH) | TJM (€) | Sous-total (€) |\n| :--- | :---: | :---: | :---: |\n"
    for _, r in bid["breakdown_df"].iterrows():
        cost_md += f"| {r['Profil']} | {r['Charge (JH)']} | {_fmt_eur(r['TJM (€)'])} | {_fmt_eur(r['Sous-total (€)'])} |\n"

    road_md = "| Phase | Durée | Livrables Clés |\n| :--- | :---: | :--- |\n"
    for _, r in bid["roadmap_df"].iterrows():
        road_md += f"| {r['Phase']} | {r['Durée (semaines)']} sem. | {r['Livrables']} |\n"

    return f"""# PROPOSITION COMMERCIALE & ARCHITECTURE CIBLE
**Client :** {analysis['client_name']}  
**Secteur :** {analysis['sector']}  
**Date :** {today}  
**Plateforme Cloud Cible :** {cloud_choice}  
**Complexité évaluée :** {analysis['complexity']}

---

## 1. Synthèse Exécutive & Compréhension du Besoin
Suite à l'analyse de votre cahier des charges, nous proposons une approche pragmatique et orientée valeur métier afin de répondre à vos objectifs prioritaires :

{obj_md}

---

## 2. Architecture Cible Recommandée

{arch_md}

---

## 3. Gestion des Risques & Facteurs Clés de Succès

{risk_md}

---

## 4. Planning de Déploiement ({bid['duration_weeks']} Semaines)

{road_md}

---

## 5. Estimation Budgétaire & Retour sur Investissement (ROI)

{cost_md}

- **Charge totale estimée :** {bid['total_jh']} Jours/Homme
- **Prestation Build :** {_fmt_eur(bid['total_build_eur'])}
- **Licences & Cloud (Année 1 estimé) :** {_fmt_eur(bid['licenses_y1_eur'])}
- **Investissement Global Année 1 :** **{_fmt_eur(bid['total_y1_eur'])}**
- **Délai de retour sur investissement (Payback) :** **{bid['payback_months']} mois**
- **ROI Net estimé sur 3 ans :** **+{bid['roi_3y_pct']} %** ({_fmt_eur(bid['net_gain_3y_eur'])} de gain net)

---
*Proposition générée par BidPilot AI — Assistant Avant-Vente Data & IA.*
"""


def build_proposal_html(md_text: str, client_name: str) -> str:
    """Enveloppe HTML propre et imprimable en PDF depuis le navigateur."""
    escaped = (
        md_text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Proposition Commerciale - {client_name}</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1.5rem; color: #1e293b; line-height: 1.6; }}
  .header {{ background: #0f172a; color: white; padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 1.5rem; }}
  pre {{ white-space: pre-wrap; font-family: 'Segoe UI', Arial, sans-serif; font-size: 0.98rem; }}
</style>
</head>
<body>
  <div class="header">
    <h2>Proposition Commerciale — {client_name}</h2>
    <p>Document prêt à imprimer en PDF (Ctrl+P)</p>
  </div>
  <pre>{escaped}</pre>
</body>
</html>"""
