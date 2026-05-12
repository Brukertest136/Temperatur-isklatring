"""Eksporterer bearbeidede data til CSV og Excel."""

from __future__ import annotations

import datetime
from pathlib import Path

import pandas as pd
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side


OUTPUT_DIR = Path("output")


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    """Konverter RGB til HEX-format."""
    return f"{r:02X}{g:02X}{b:02X}"


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Konverter HEX til RGB."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def _interpolate_color(temp: float, min_temp: float, max_temp: float, 
                      color1_hex: str, color2_hex: str) -> str:
    """Interpoler farge mellom to farger basert på temperaturverdi."""
    if min_temp == max_temp:
        return color1_hex
    
    # Normaliser temperatur til 0-1 (0 = min_temp, 1 = max_temp)
    norm_temp = (temp - min_temp) / (max_temp - min_temp)
    norm_temp = max(0, min(1, norm_temp))  # Klipp til 0-1
    
    # Konverter til RGB
    r1, g1, b1 = _hex_to_rgb(color1_hex)
    r2, g2, b2 = _hex_to_rgb(color2_hex)
    
    # Interpoler RGB-verdier
    r = int(r1 + (r2 - r1) * norm_temp)
    g = int(g1 + (g2 - g1) * norm_temp)
    b = int(b1 + (b2 - b1) * norm_temp)
    
    return _rgb_to_hex(r, g, b)


def _get_temperature_color(temp: float, min_blue: float, max_blue: float, 
                          min_red: float, max_red: float) -> str:
    """Bestem farge basert på temperaturverdi med gradient."""
    if temp < 0:
        # Blå gradient: fra lys blå til mørk blå
        # Lys blå (#ADD8E6) til Mørk blå (#00008B)
        return _interpolate_color(temp, min_blue, 0, '00008B', 'ADD8E6')
    elif temp <= 1:
        # Grønn (konstant)
        return '90EE90'
    else:
        # Rød gradient: fra lys rød til mørk rød
        # Lys rosa (#FFB6C6) til Mørk rød (#8B0000)
        return _interpolate_color(temp, 1, max_red, 'FFB6C6', '8B0000')


def export_to_csv(df: pd.DataFrame, filename_prefix: str = "temperatur") -> Path:
    """Eksporter DataFrame til CSV og returner sti til filen."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_path = OUTPUT_DIR / f"{filename_prefix}_{timestamp}.csv"
    df.to_csv(file_path, index=False)
    return file_path


def export_to_excel(df: pd.DataFrame, filename_prefix: str = "temperatur") -> Path:
    """Eksporter DataFrame til Excel med temperaturbasert fargegradient."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_path = OUTPUT_DIR / f"{filename_prefix}_{timestamp}.xlsx"

    # Lag en Excel-fil med bedre formatering
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Temperaturdata', index=False)

        # Få tilgang til worksheet for å legge til formatering
        workbook = writer.book
        worksheet = writer.sheets['Temperaturdata']

        # Finn min og max temperaturverdier
        temps = pd.to_numeric(df['temperature'], errors='coerce')
        min_temp = temps.min()
        max_temp = temps.max()
        min_blue = min_temp  # Min temperatur for blå gradient
        max_red = max_temp   # Max temperatur for rød gradient

        # Finn index av temperature-kolonnen
        temp_column_index = None
        for col_idx, col_header in enumerate(df.columns, 1):
            if col_header.lower() == 'temperature':
                temp_column_index = col_idx
                break

        # Formatering for header
        header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        header_font = Font(color='FFFFFF', bold=True)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # Anvend header-formatering
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = border

        # Anvend temperatur-fargekoding på data-rader med gradient
        if temp_column_index:
            for row_idx, row in enumerate(worksheet.iter_rows(min_row=2, max_row=len(df) + 1), 2):
                temp_cell = row[temp_column_index - 1]
                try:
                    temp_value = float(temp_cell.value) if temp_cell.value is not None else None
                    if temp_value is not None:
                        # Bestem farge med gradient
                        color_hex = _get_temperature_color(temp_value, min_blue, max_blue=0, 
                                                           min_red=1, max_red=max_red)
                        fill = PatternFill(start_color=color_hex, end_color=color_hex, fill_type='solid')
                        temp_cell.fill = fill
                        temp_cell.alignment = Alignment(horizontal='center')
                except (ValueError, TypeError):
                    pass
                
                # Legg til border på alle celler
                for cell in row:
                    cell.border = border
                    if cell.column_letter != chr(64 + temp_column_index):  # Ikke temp-kolonne
                        cell.alignment = Alignment(horizontal='left', vertical='center')

        # Juster kolonnebredder
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 30)  # Maks 30 tegn bredde
            worksheet.column_dimensions[column_letter].width = adjusted_width

        # Frys header-raden
        worksheet.freeze_panes = 'A2'

    return file_path
