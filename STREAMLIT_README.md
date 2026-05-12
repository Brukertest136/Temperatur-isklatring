# Temperatur Tromsø - Streamlit App

Interaktiv web-app for å visualisere temperaturdata fra Yr med høydeinformasjon.

## Kjøre lokalt

```bash
# Installer avhengigheter
pip install streamlit plotly

# Kjør appen
streamlit run app.py
```

Appen åpnes automatisk på `http://localhost:8501`

## Funksjoner

- **Dynamiske kontroller:** Velg lokasjoner, tidsperiode og høyder
- **Tabell:** Vis alle temperaturdata i tabellformat
- **Grafer:** 
  - Temperatur over tid (per lokasjon)
  - Temperaturfordeling per høyde (boxplot)
  - Sammenligning av lokasjoner (gjennomsnitt, min, max)
- **Last ned:** CSV og Excel med fargegradient

## Deploy på Streamlit Cloud

1. Push koden til GitHub
2. Gå til https://streamlit.io/cloud
3. Logg inn med GitHub-konto
4. Velg repositoriet og filen `app.py`
5. Streamlit Cloud deployer automatisk
6. Del lenken med venner!

## Endringer

For å endre:
- **Lokasjoner:** Rediger `src/locations.py`
- **Tidsintervall:** Slider i sidebarren i appen
- **Høyder:** Checkboxes i sidebarren
- **Utseende:** Rediger styling i toppen av `app.py`

Når du pusher endringer til GitHub deployer Streamlit Cloud automatisk de nye versjonene.
