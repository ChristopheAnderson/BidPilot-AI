# Plan de Développement — Projet 2 : BidPilot AI
**Sous-titre :** Assistant IA d'Avant-Vente, Qualification d'Appels d'Offres (RFP) & Chiffrage pour ESN Data & IA

---

## 1. Contexte Métier & Valeur pour KPS Groupe Bénin
Dans une ESN spécialisée Data & IA (comme KPS), un **E-Ingénieur d'Affaires** doit :
- Analyser rapidement des cahiers des charges clients (RFP) souvent denses.
- Qualifier les enjeux métier, les risques et la stack technologique la plus pertinente (**Semarchy**, **GCP**, **AWS**, **IBM**).
- Produire une première **estimation budgétaire (Jours/Homme)**, un planning et un argumentaire **ROI** pour convaincre un Directeur Technique (CTO) ou un Directeur Financier (CFO).

**BidPilot AI** automatise 70 % de ce travail de préparation avant-vente.

---

## 2. Fonctionnalités Clés de l'Application

1. **Import & Qualification de Cahier des Charges (RFP)**
   - Upload d'un fichier PDF/TXT ou sélection d'un des **3 cas clients pré-chargés** (Banque multi-pays, Groupe Retail, Industriel/Logistique).
   - Extraction structurée : contexte, objectifs métier, volumes/sources de données, contraintes sécurité/conformité, risques projet.
2. **Recommandation d'Architecture Cible (Matrice KPS)**
   - Sélection argumentée de la stack adaptée parmi les partenaires de KPS :
     - **Semarchy xDI / xDM** (si besoin fort en MDM / qualité / gouvernance),
     - **GCP (BigQuery, Dataflow, Vertex AI, Looker)** ou **AWS (S3, Glue, Redshift, Bedrock)**,
     - **IBM (Planning Analytics / Cognos / Watsonx)** (si besoin EPM / pilotage financier).
   - Génération automatique d'un schéma d'architecture clair.
3. **Moteur de Chiffrage & Simulateur ROI**
   - Estimation des charges par phase (Cadrage, Data Engineering/MDM, BI/EPM, IA/ML, Conduite du changement) et par profil (Architecte, Data Engineer, Consultant BI/MDM, Chef de Projet).
   - Paramétrage du TJM, calcul du budget total, du planning (en semaines) et du **ROI estimé sur 3 ans**.
4. **Générateur de Proposition Commerciale**
   - Export en 1 clic d'une **Note de Cadrage / Proposition Commerciale** structurée (Markdown / HTML imprimable en PDF) prête à être envoyée à un prospect.

---

## 3. Arborescence du Projet

```text
02_BidPilot_AI_AvantVente_RFP/
├── data/
│   ├── rfp_samples/         # 3 cahiers des charges réalistes (Banque, Retail, Logistique)
│   └── templates/           # Grilles de chiffrage (profils/TJM) & matrice architectures KPS
├── src/
│   ├── analyzer/            # Lecture PDF/TXT + extraction structurée des besoins/risques
│   ├── estimator/           # Recommandation stack (Semarchy/GCP/AWS/IBM) + chiffrage + ROI
│   └── exporter/            # Génération de la proposition commerciale (Markdown / HTML)
├── app/                     # Interface web Streamlit orientée Ingénieur d'Affaires
├── docs/                    # Guide de démonstration & pitch avant-vente (2 min)
├── requirements.txt
├── README.md
└── PLAN.md
```

---

## 4. Étapes de Développement

### Étape 1 — Jeux de tests & Référentiel Avant-Vente (`data/`)
- Rédiger **3 cahiers des charges (RFP) réalistes** couvrant des cas grands comptes :
  1. *Banque Atlantique* : Référentiel Client Unique (MDM Semarchy) + conformité KYC + BI.
  2. *EuroAfri Distribution* : Migration Data Warehouse vers GCP BigQuery + prévision stocks.
  3. *LogiGroup International* : Pilotage financier EPM (IBM) + Assistant IA pour les directeurs de filiales.
- Créer la matrice de chiffrage (profils, TJM paramétrables, ratios de complexité).

### Étape 2 — Moteur d'Analyse & Recommandation (`src/analyzer/` & `src/estimator/`)
- Parser PDF (`pypdf`) et texte brut.
- Extraction des besoins + recommandation d'architecture argumentée (avec API LLM optionnelle + moteur analytique déterministe de secours pour fonctionner sans clé API).
- Calcul automatique du planning, du budget et du ROI client.

### Étape 3 — Export de Proposition Commerciale (`src/exporter/`)
- Générer un document commercial propre (Synthèse Exécutive, Compréhension du besoin, Architecture, Planning, Budget, ROI) téléchargeable directement depuis l'app.

### Étape 4 — Interface Web Streamlit (`app/main.py`)
- Parcours fluide en 4 étapes : *1. Charger RFP → 2. Analyse & Architecture → 3. Chiffrage & ROI → 4. Export Proposition*.

### Étape 5 — Documentation & Déploiement
- Rédiger `README.md` + `docs/pitch_entretien.md` et déployer sur **Streamlit Community Cloud**.
