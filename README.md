
# T‑CAPES – Annuaire de compétences (Streamlit)

Application légère pour explorer les compétences de la communauté T‑CAPES à partir d'un fichier Excel.

## Lancer en local
```bash
pip install -r requirements.txt
streamlit run app.py
```

Ensuite ouvrir l'URL affichée par Streamlit (généralement http://localhost:8501).

## Déployer en ligne (Streamlit Community Cloud)
1. Créer un dépôt GitHub et y déposer `app.py`, `requirements.txt` et `TCAPES_competences_resume_intitules.xlsx`.
2. Aller sur https://streamlit.io/cloud et connecter le dépôt.
3. Sélectionner `app.py` comme fichier principal.
4. Déployer. L'app sera accessible par URL que vous pourrez partager.

## Mettre à jour les données
- Remplacer le fichier `TCAPES_competences_resume_intitules.xlsx` dans le dépôt, **ou**
- Utiliser le bouton **Importer une version mise à jour** dans l'application pour charger un nouvel Excel au vol.
