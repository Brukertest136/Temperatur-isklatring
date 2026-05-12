"""Hovedskript for å hente og lagre temperaturdata fra Yr med høydeinformasjon."""

from __future__ import annotations

import datetime
import sys

from src.locations import LOCATIONS
from src.yr_client import fetch_location_forecast, filter_timeseries, parse_temperature_timeseries
from src.data_processor import build_dataframe, prepare_for_excel
from src.csv_exporter import export_to_csv, export_to_excel


PAST_DAYS = 3
FUTURE_DAYS = 3
HOUR_STEP = 3


def main() -> int:
    now = datetime.datetime.now(datetime.timezone.utc)
    start_time = now - datetime.timedelta(days=PAST_DAYS)
    end_time = now + datetime.timedelta(days=FUTURE_DAYS)

    rows: list[dict[str, object]] = []

    print(f"Henter temperaturdata for {len(LOCATIONS)} lokasjoner med flere høyder...")
    print(f"Tidsperiode: {PAST_DAYS} dager tilbake til {FUTURE_DAYS} dager fremover")
    print(f"Intervall: Hver {HOUR_STEP}. time")
    print("Høyder: 0m, 100m, 200m, 300m, 400m, 500m, 600m, 700m, 800m, 900m, 1000m over havet")
    print("-" * 50)

    for location in LOCATIONS:
        name = location["name"]
        latitude = location["latitude"]
        longitude = location["longitude"]
        altitudes = location["altitudes"]

        print(f"Henter data for {name} ({latitude}, {longitude})...")

        for altitude in altitudes:
            try:
                raw_data = fetch_location_forecast(latitude, longitude, altitude)
                timeseries = parse_temperature_timeseries(raw_data)
                filtered = filter_timeseries(timeseries, start_time, end_time, HOUR_STEP)

                for entry in filtered:
                    rows.append(
                        {
                            "location_name": name,
                            "latitude": latitude,
                            "longitude": longitude,
                            "altitude": altitude,
                            "time": entry["time"],
                            "temperature": entry["temperature"],
                        }
                    )
            except Exception as exc:
                print(f"  ❌ Feil for {name} ({altitude}m): {exc}")
                continue

        successful_altitudes = len(set(row["altitude"] for row in rows if row["location_name"] == name))
        print(f"  ✅ Fant data for {successful_altitudes}/{len(altitudes)} høyder for {name}")

    if not rows:
        print("\n❌ Ingen data ble hentet. Sjekk internettforbindelsen eller prøv igjen senere.")
        return 1

    print(f"\n📊 Bearbeider {len(rows)} rader med data...")

    df = build_dataframe(rows)

    # Eksporter til både CSV og Excel
    csv_path = export_to_csv(df)
    excel_df = prepare_for_excel(df)
    excel_path = export_to_excel(excel_df)

    print("\n✅ Data eksportert til:")
    print(f"  📄 CSV:  {csv_path}")
    print(f"  📊 Excel: {excel_path}")
    print(f"  📈 Totalt {len(df)} rader med temperaturdata")
    print(f"  🗂️  Lokasjoner: {len(LOCATIONS)}")
    print(f"  🏔️  Høyder per lokasjon: {len(LOCATIONS[0]['altitudes'])} (0m–1000m i 100m intervaller)")
    print(f"  📅 Periode: {PAST_DAYS} dager tilbake - {FUTURE_DAYS} dager fremover")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())