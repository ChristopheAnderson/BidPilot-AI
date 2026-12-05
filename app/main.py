"""BidPilot AI — Assistant Avant-Vente & Réponse aux Appels d'Offres Data & IA.

Conçu pour démontrer la posture d'E-Ingénieur d'Affaires Data & IA :
1. Charger / coller un Cahier des Charges (RFP) ou choisir un cas client grand compte.
2. Qualifier les enjeux métier, risques et recommander l'architecture cible (Semarchy, GCP, AWS, IBM).
3. Simuler le chiffrage (Jours/Homme, TJM, remise), le planning et le ROI 3 ans.
4. Exporter en 1 clic la Proposition Commerciale prête à présenter au client.
"""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.analyzer.rfp_analyzer import analyze_rfp, extract_text_from_upload
from src.estimator.bid_estimator import estimate_bid, recommend_architecture
from src.exporter.proposal_exporter import build_proposal_html, build_proposal_markdown
from src.ai.llm_advisor import generate_presales_coaching

RFP_DIR = BASE_DIR / "data" / "rfp_samples"

st.set_page_config(
    page_title="BidPilot AI | Assistant Avant-Vente Data & IA",
    page_icon="💼",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .hero-bid {
        background: linear-gradient(135deg, #111827 0%, #1e3a8a 60%, #7c5228 100%);
        color: white;
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        margin-bottom: 1.2rem;
    }
    .hero-bid h1 { margin: 0; font-size: 1.75rem; color: white; }
    .hero-bid p { margin: 0.35rem 0 0 0; opacity: 0.92; font-size: 0.96rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-bid">
      <h1>BidPilot AI — Copilot Avant-Vente & Réponse aux Appels d'Offres (RFP)</h1>
      <p>Qualification automatique de cahiers des charges, architecture cible (Semarchy • GCP • AWS • IBM), chiffrage Jours/Homme & ROI</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def fmt_eur(val: float | int) -> str:
    return f"{int(val):,} €".replace(",", " ")


SAMPLE_LABELS = {
    "Banque Atlantique — MDM Semarchy & Conformité KYC": RFP_DIR / "01_banque_atlantique_mdm_kyc.txt",
    "EuroAfri Distribution — Migration GCP BigQuery & ML Stocks": RFP_DIR / "02_euroafri_distribution_gcp_ml.txt",
    "LogiGroup International — EPM IBM & Copilot IA Dirigeant": RFP_DIR / "03_logigroup_epm_ibm_genai.txt",
}

with st.sidebar:
    st.markdown("### BidPilot AI")
    st.caption("Outil d'aide à la vente pour E-Ingénieur d'Affaires Data & IA")
    st.divider()

    input_mode = st.radio("Source du Cahier des Charges (RFP)", ["Cas client pré-chargé", "Importer un fichier (PDF / TXT)", "Coller un texte libre"])

    rfp_text = ""
    if input_mode == "Cas client pré-chargé":
        sample_choice = st.selectbox("Sélectionner un RFP grand compte", list(SAMPLE_LABELS.keys()))
        rfp_text = SAMPLE_LABELS[sample_choice].read_text(encoding="utf-8")
    elif input_mode == "Importer un fichier (PDF / TXT)":
        uploaded = st.file_uploader("Déposer le cahier des charges", type=["txt", "md", "pdf"])
        if uploaded is not None:
            rfp_text = extract_text_from_upload(uploaded.read(), uploaded.name)
    else:
        rfp_text = st.text_area("Coller le cahier des charges client :", height=220, placeholder="Décrivez le besoin client Data / MDM / Cloud / IA...")

    st.divider()
    st.markdown("### Paramètres Commerciaux")
    cloud_override = st.selectbox("Plateforme Cloud Cible", ["Auto (détecté)", "GCP", "AWS", "IBM / Hybride"])
    discount_pct = st.slider("Remise commerciale TJM (%)", 0, 20, 0, step=1)
    annual_benefit = st.slider("Gains / Économies estimés pour le client (€/an)", 60_000, 600_000, 220_000, step=10_000)
    annual_run = st.slider("Coût Run & Cloud annuel estimé (€/an)", 10_000, 100_000, 30_000, step=2_000)

if not rfp_text.strip():
    st.info("Veuillez sélectionner un cas client ou importer un cahier des charges dans le panneau latéral pour lancer l'analyse.")
    st.stop()

analysis = analyze_rfp(rfp_text)
chosen_cloud = analysis["preferred_cloud"] if cloud_override == "Auto (détecté)" else cloud_override
arch_rows = recommend_architecture(analysis, cloud_choice=chosen_cloud)
bid = estimate_bid(
    analysis,
    tjm_discount_pct=float(discount_pct),
    annual_benefit_eur=float(annual_benefit),
    annual_run_eur=float(annual_run),
)

t1, t2, t3, t4 = st.tabs([
    "1. Qualification RFP",
    "2. Architecture Cible (KPS)",
    "3. Chiffrage & ROI",
    "4. Export Proposition Commerciale",
])

with t1:
    st.subheader(f"Diagnostic Avant-Vente — {analysis['client_name']}")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Secteur détecté", analysis["sector"])
    k2.metric("Complexité", analysis["complexity"])
    k3.metric("Cloud recommandé", chosen_cloud)
    k4.metric("Briques identifiées", str(len(analysis["capabilities"])))

    col_o, col_r = st.columns(2)
    with col_o:
        st.markdown("#### Objectifs Métier Extraits")
        for obj in analysis["objectives"]:
            st.markdown(f"- {obj}")
    with col_r:
        st.markdown("#### Risques & Points de Vigilance Avant-Vente")
        for risk in analysis["risks"]:
            st.warning(risk)

    with st.expander("Consulter le texte intégral du Cahier des Charges (RFP)"):
        st.text(rfp_text)

    st.divider()
    st.markdown("#### Coaching Stratégique & Pitch de Soutenance IA (Multi-LLM)")
    if st.button("Générer le Pitch Exécutif, Arguments & Objections Client (IA)", type="primary"):
        with st.spinner("Analyse stratégique par le moteur Multi-LLM (Groq / NVIDIA / OpenRouter)..."):
            coaching_md, engine_used = generate_presales_coaching(rfp_text, analysis, arch_rows, bid, chosen_cloud)
        st.success(f"Analyse générée via **{engine_used}**")
        st.markdown(coaching_md)

with t2:
    st.subheader("Architecture Cible Recommandée (Partenaires Semarchy • GCP • AWS • IBM)")
    st.table(arch_rows)

    st.markdown("#### Feuille de Route de Déploiement")
    st.dataframe(bid["roadmap_df"], use_container_width=True, hide_index=True)

with t3:
    st.subheader("Macro-Chiffrage, Charge Jours/Homme & Rentabilité (ROI)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Charge Totale", f"{bid['total_jh']} JH", f"{bid['duration_weeks']} semaines")
    m2.metric("Budget Build", fmt_eur(bid["total_build_eur"]))
    m3.metric("Investissement An 1", fmt_eur(bid["total_y1_eur"]), f"dont {fmt_eur(bid['licenses_y1_eur'])} Cloud/Licences")
    m4.metric("ROI sur 3 ans", f"+{bid['roi_3y_pct']} %", f"Payback : {bid['payback_months']} mois")

    c_tbl, c_bar = st.columns([1.15, 1])
    with c_tbl:
        st.dataframe(bid["breakdown_df"], use_container_width=True, hide_index=True)
    with c_bar:
        fig = px.bar(
            bid["breakdown_df"],
            x="Sous-total (€)",
            y="Profil",
            orientation="h",
            title="Répartition du Budget Build par Profil",
            color_discrete_sequence=["#1d4ed8"],
        )
        st.plotly_chart(fig, use_container_width=True)

with t4:
    st.subheader("Génération Automatique de la Proposition Commerciale")
    md_proposal = build_proposal_markdown(analysis, arch_rows, bid, chosen_cloud)
    html_proposal = build_proposal_html(md_proposal, analysis["client_name"])

    dl1, dl2 = st.columns(2)
    dl1.download_button(
        "Télécharger la Proposition (Markdown .md)",
        data=md_proposal.encode("utf-8"),
        file_name="Proposition_Commerciale_BidPilot.md",
        mime="text/markdown",
        use_container_width=True,
    )
    dl2.download_button(
        "Télécharger la Proposition (HTML imprimable PDF)",
        data=html_proposal.encode("utf-8"),
        file_name="Proposition_Commerciale_BidPilot.html",
        mime="text/html",
        use_container_width=True,
    )

    st.divider()
    st.markdown(md_proposal)
