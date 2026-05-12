# Temperatur Tromsø på GitHub

Komplett guide for å dele Streamlit-appen med venner via GitHub og Streamlit Cloud.

## Steg 1: Forbered koden lokalt

Din prosjektmappe ser slik ut:
```
vscodetest/
├── app.py                 # Streamlit-appen
├── main.py               # Original skript
├── src/
│   ├── locations.py
│   ├── yr_client.py
│   ├── data_processor.py
│   └── csv_exporter.py
├── requirements.txt       # (skal opprettes)
├── .gitignore            # (skal opprettes)
└── README.md
```

## Steg 2: Opprett requirements.txt

Lag en fil `requirements.txt` i rotmappen:

```
streamlit>=1.28.0
pandas>=2.0.0
plotly>=5.0.0
requests>=2.31.0
openpyxl>=3.1.0
```

Dette forteller GitHub/Streamlit Cloud hvilke pakker som trengs.

## Steg 3: Opprett .gitignore

Lag en fil `.gitignore`:

```
__pycache__/
*.pyc
.DS_Store
output/
*.xlsx
*.csv
.streamlit/secrets.toml
```

## Steg 4: Opprett GitHub repository

1. Gå til https://github.com/new
2. Navn: `temperatur-tromso` (eller hva du vil)
3. Beskrivelse: "Interaktiv temperaturvisualisering fra Yr"
4. Public (så venner kan se det)
5. Opprett repository

## Steg 5: Push koden til GitHub

```bash
cd c:\Users\syver.mosling\vscodetest

# Initialisere git
git init
git config user.email "din.epost@example.com"
git config user.name "Ditt Navn"

# Legg til filer
git add .

# Commit
git commit -m "Initial commit: Streamlit app for temperaturdata"

# Legg til remote (ERSTATT USERNAME og REPO med dine verdier)
git remote add origin https://github.com/USERNAME/REPO.git

# Push til GitHub
git branch -M main
git push -u origin main
```

## Steg 6: Deploy på Streamlit Cloud

1. Gå til https://streamlit.io/cloud
2. Logg inn med GitHub-konto
3. Klikk "New app"
4. Velg:
   - Repository: `USERNAME/temperatur-tromso`
   - Branch: `main`
   - File: `app.py`
5. Klikk "Deploy"
6. Streamlit Cloud bygger og deployer appen (tar ~2 min)
7. Du får en offentlig lenke! 🎉

## Steg 7: Del med venner

Send venner denne lenken:
```
https://temperatur-tromso.streamlit.app/
```

De trenger ikke:
- Python
- Git
- Noe som helst - bare en nettleser!

## Gjøre endringer i etterkant

Lokalt:
```bash
# Gjør endringer i koden
# Commit
git add .
git commit -m "Beskrivelse av endringer"

# Push til GitHub
git push
```

Streamlit Cloud deployer automatisk innen ~1 minutt. Venner trenger bare å refreshe siden.

## Eksempler på endringer du kan gjøre

### Legge til flere lokasjoner
Rediger `src/locations.py`:
```python
LOCATIONS = [
    {
        "name": "Ny Lokasjon",
        "latitude": 69.5,
        "longitude": 18.5,
        "altitudes": list(range(0, 1001, 100))
    },
    # ... flere
]
```

### Endre standard innstillinger
I `app.py`, endre default-verdier:
```python
default=["Tromsø By"]  # kun en lokasjon default
default=5  # 5 dager tilbake default
```

### Legge til nye grafer
Legg til i `with tab2:` i `app.py`

## Feilsøking

**Appen viser feil på Streamlit Cloud**
- Sjekk "Manage app" → "View logs"
- Sørg for at alle pakker er i `requirements.txt`

**Git push funker ikke**
- Sørg for at du har generert SSH-nøkkel eller bruker personal access token

**Data hentas ikke**
- Yr API kan være ustabil - Streamlit Cloud viser mer detaljer i logs

---

**Lykke til med delingen!** 🚀
