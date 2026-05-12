# Yr Temperaturdata Samler

Dette prosjektet henter modellert temperaturdata fra Yr Location Forecast API for 6 spesifikke lokasjoner i Tromsø-området og eksporterer resultatet til både CSV og Excel-filer.

## Lokasjoner som dekkes

1. **Tromsdalen** (69.63°N, 19.02°E)
2. **Pollfjellisen** (69.48°N, 20.17°E)
3. **Signaldalen** (69.16°N, 20.04°E)
4. **Grøtfjord** (69.74°N, 18.48°E)
5. **Sørdalen** (68.76°N, 18.55°E)
6. **Spansdalen** (68.71°N, 17.92°E)

## Hva dataene inneholder

- **Temperatur**: Lufttemperatur i °C hver 3. time
- **Tidsperiode**: 3 dager tilbake i tid + 3 dager fremover (totalt 7 dager)
- **Koordinater**: Presise breddegrad/lengdegrad for hver lokasjon
- **Høyde**: Temperatur for 11 forskjellige høyder (0m, 100m, 200m, ..., 1000m over havet)
- **Tidspunkt**: UTC-tid med tidssoneinformasjon

## Visualisering i Excel

Excel-filen har automatisk **fargegradient basert på temperatur**:

- ❄️ **BLÅ GRADIENT** = Under 0°C (frysepunkt)
  - Mørk blå (#00008B) = Meget kaldt
  - Lys blå (#ADD8E6) = Nær frysepunkt
  
- ✅ **GRØNN** = 0-1°C (kjølig)
  - Konstant grønn farge (#90EE90)
  
- ❌ **RØD GRADIENT** = Over 1°C (varmere)
  - Lys rosa (#FFB6C6) = Nær 1°C
  - Mørk rød (#8B0000) = Meget varmt

Hver temperaturcelle er farget med en gradient-farge som visualiserer hvor varmt eller kaldt det er. Jo mørkere blå, jo kaldere. Jo mørkere rød, jo varmere.

**Ekstra visualiseringsdetaljer:**
- Mørk blå header med hvit tekst for tydelig kolonnestruktur
- Grenser rundt alle celler for bedre lesbarhet
- Header-raden er frosset (fryst) når du scroller, så du alltid kan se kolonnnavnene

## Utganger

Scriptet lager to filer i `output/`-mappen:

1. **CSV-fil**: Maskinlesbar format for videre analyse
2. **Excel-fil**: Bruker-vennlig format med automatisk kolonnejustering

### Eksempel på dataformat

```
time,location_name,latitude,longitude,altitude,temperature
2026-05-04 00:00:00+00:00,Grøtfjord,69.74,18.48,0,1.1
2026-05-04 00:00:00+00:00,Grøtfjord,69.74,18.48,100,0.8
2026-05-04 00:00:00+00:00,Grøtfjord,69.74,18.48,200,0.5
2026-05-04 00:00:00+00:00,Grøtfjord,69.74,18.48,300,0.2
...
```

## Krav

- Python 3.10 eller nyere
- Installer avhengigheter:

```bash
python -m pip install -r requirements.txt
```

## Bruk

Kjør scriptet fra prosjektrot:

```bash
python main.py
```

### Eksempel på kjøring

```
Henter temperaturdata for 6 lokasjoner med flere høyder...
Tidsperiode: 3 dager tilbake til 3 dager fremover
Intervall: Hver 3. time
Høyder: 0m, 100m, 200m, ..., 1000m over havet
--------------------------------------------------
Henter data for Tromsdalen...
  ✅ Fant data for 11/11 høyder for Tromsdalen
...
✅ Data eksportert til:
  📄 CSV:  output/temperatur_2026-05-04_14-30-15.csv
  📊 Excel: output/temperatur_2026-05-04_14-30-15.xlsx
  📈 Totalt 528 rader med temperaturdata
  🗂️  Lokasjoner: 6
  🏔️  Høyder per lokasjon: 11 (0m, 100m, 200m, ..., 1000m)
  📅 Periode: 3 dager tilbake - 3 dager fremover
```

## Teknisk informasjon

- **API**: Yr Location Forecast 2.0 (gratis, ingen autentisering nødvendig)
- **Data**: Modellert værdata (ikke målestasjoner)
- **Frekvens**: Hver 3. time for å balansere datamengde og nøyaktighet
- **Høyder**: 11 nivåer (0m, 100m, 200m, ..., 1000m over havet) per lokasjon
- **Tidsperiode**: Kan justeres i `main.py` ved å endre `PAST_DAYS` og `FUTURE_DAYS`

## Feilhåndtering

Scriptet håndterer:
- Nettverksfeil og API-timeouts
- Manglende data for enkelte lokasjoner
- Ugyldige koordinater

Hvis en lokasjon feiler, fortsetter scriptet med de andre.

## Utvidelser

Du kan enkelt legge til flere lokasjoner ved å redigere `src/locations.py`:

```python
LOCATIONS = [
    {
        "name": "Ny lokasjon",
        "latitude": 69.123,
        "longitude": 18.456,
    },
    # ... flere lokasjoner
]
```

## Datakilde

Data hentes fra Meteorologisk institutt via [Yr Location Forecast API](https://api.met.no/weatherapi/locationforecast/2.0/documentation). Dette er offisielle værmodeller, ikke måledata fra værstasjoner.