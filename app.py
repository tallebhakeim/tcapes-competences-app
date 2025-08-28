
import io
import pandas as pd
import streamlit as st

st.set_page_config(page_title="T‑CAPES | Annuaire de compétences", layout="wide")

@st.cache_data
def load_excel(file):
    return {
        "net": pd.read_excel(file, sheet_name="Données_nettoyees"),
        "resume": pd.read_excel(file, sheet_name="Résumé_par_competence"),
    }

st.title("T‑CAPES – Annuaire de compétences")
st.caption("Recherche multi‑critères des profils et domaines de compétences (version démo).")

# Source de données : fichier par défaut + option d'upload
default_file = "TCAPES_competences_resume_intitules.xlsx"
uploaded = st.file_uploader("Importer une version mise à jour (Excel .xlsx)", type=["xlsx"], help="Optionnel : sinon le fichier par défaut est utilisé.")

if uploaded:
    data = load_excel(uploaded)
else:
    data = load_excel(default_file)

df = data["net"].copy()
df_resume = data["resume"].copy()

# Normalisation basique
for col in ["Nom", "Prénom", "Email", "Site", "Rôle", "Utilisation_capteurs", "Axes_recherche"]:
    if col in df.columns:
        df[col] = df[col].astype(str).fillna("")

# Détection automatique des colonnes de catégories de compétences
competence_cols = [c for c in df.columns if c in [
    "Domaines_competences",
    "Conception_capteurs",
    "Electronique_conditionnement",
    "Acquisition_transmission",
    "Traitement_signal",
    "Exploitation_donnees",
    "Aspects_reglementaires"
] or c.lower().startswith("compétence")]

with st.sidebar:
    st.header("Filtres")
    # Filtres de base
    site = st.multiselect("Site", sorted([s for s in df["Site"].dropna().unique() if s and s != 'nan']))
    role = st.multiselect("Rôle/Profil", sorted([s for s in df["Rôle"].dropna().unique() if s and s != 'nan']))
    axes = st.multiselect("Axe(s) de recherche", sorted([s for s in df["Axes_recherche"].dropna().unique() if s and s != 'nan']))
    categories = st.multiselect("Catégories de compétences", competence_cols, default=competence_cols)
    query = st.text_input("Recherche mots‑clés (compétences, axes, rôle, nom, etc.)", "")

# Application des filtres
mask = pd.Series([True] * len(df))

if site:
    mask &= df["Site"].isin(site)
if role:
    mask &= df["Rôle"].isin(role)
if axes:
    mask &= df["Axes_recherche"].isin(axes)

def contains_any(row_texts, q):
    t = " ".join([str(x) for x in row_texts]).lower()
    return all(part in t for part in q.lower().split())

if query.strip():
    mask &= df.apply(lambda r: contains_any(
        [r.get("Nom",""), r.get("Prénom",""), r.get("Email",""), r.get("Site",""),
         r.get("Rôle",""), r.get("Axes_recherche",""), r.get("Utilisation_capteurs","")] +
        [r.get(c, "") for c in competence_cols], query), axis=1)

df_filtered = df.loc[mask].copy()

# Colonnes d'affichage
display_cols = ["Nom", "Prénom", "Email", "Site", "Rôle", "Axes_recherche"] + competence_cols

st.subheader("Résultats")
st.write(f"Profils correspondants : **{len(df_filtered)}**")
st.dataframe(df_filtered[display_cols], use_container_width=True)

# Export des résultats filtrés
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df_filtered.to_excel(writer, index=False, sheet_name="Profils_filtrés")
st.download_button("Télécharger les résultats filtrés (Excel)", data=buffer.getvalue(),
                   file_name="TCAPES_profils_filtres.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

st.divider()

# Onglet résumé par compétence
st.subheader("Résumé par compétence")
st.caption("Chaque ligne regroupe une compétence et les contacts associés.")
st.dataframe(df_resume, use_container_width=True)

# Petite aide
with st.expander("Aide / Mode d'emploi"):
    st.markdown(
        "- Utilisez les filtres à gauche pour restreindre par site, rôle, axes, ou catégories de compétences.\n"
        "- Tapez des mots‑clés (ex. *\"traitement du signal python\"*) pour rechercher dans les compétences et les champs principaux.\n"
        "- Exportez le sous‑ensemble filtré via le bouton **Télécharger les résultats filtrés**.\n"
        "- Pour mettre à jour les données, importez un nouvel Excel via **Importer une version mise à jour**."
    )
