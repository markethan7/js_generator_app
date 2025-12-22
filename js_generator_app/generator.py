import pandas as pd
from datetime import datetime
from pathlib import Path

# -------------------------------------------------
# CONFIGURAZIONE
# -------------------------------------------------

COUNTRY_CONFIGS = {
    "DE": {
        "marca_fields": ["City", "Country", "State/Province", "federal state", "ZIP code"],
        "brands": [
            ("DEUTZ-FAHR", "SAP Deutz-Fahr", "Deutz-Fahr Dealer Name", "Deutz-Fahr Salesman"),
            ("SAME", "SAP SLH", "SLH Dealer Name", "SLH Salesman"),
            ("LAMBORGHINI", "SAP SLH", "SLH Dealer Name", "SLH Salesman"),
        ]
    },
    "ES": {
        "marca_fields": ["Region", "County/Province", "Municipio/City", "ZIP CODE"],
        "brands": [
            ("DEUTZ-FAHR", "SAP CODE DEUTZ-FAHR", "DEALER DEUTZ-FAHR", "Salesman DEUTZ"),
            ("SAME", "SAP CODE SAME", "DEALER SAME", "Salesman SAME"),
            ("LAMBORGHINI", "SAP CODE LAMBORGHINI", "DEALER LAMBORGHINI", "Salesman LAMBORGHINI"),
        ]
    },
    "IT": {
        "marca_fields": ["County", "City", "ZIP"],
        "brands": [
            ("DEUTZ-FAHR", "Sap DEUTZ", "Dealer DEUTZ", None),
            ("SAME", "Sap SAME", "Dealer SAME", None),
            ("LAMBORGHINI", "Sap LAMBORGH.", "Dealer LAMBORGH.", None),
        ]
    },
    "FR": {
        "marca_fields": ["Zip", "Territorial Units", "City"],
        "brands": [
            ("DEUTZ-FAHR", "Sap DEUTZ", "Dealer DEUTZ", "Salesman DEUTZ"),
            ("SAME", "Sap SAME", "Dealer SAME", "Salesman SAME"),
            ("LAMBORGHINI", "Sap LAMBORGH.", "Dealer LAMBORGH.", "Salesman LAMBORGH."),
        ]
    },
    "PL": {
        "marca_fields": ["Country", "City", "ZIP"],
        "brands": [
            ("DEUTZ-FAHR", None, "Dealer DEUTZ", None),
            ("SAME", None, "Dealer SAME", None),
            ("LAMBORGHINI", None, "Dealer LAMBORGH.", None),
        ]
    },
    "UK": {
        "marca_fields": ["Country", "State/Province", "County", "City"],
        "brands": [
            ("DEUTZ-FAHR", None, "Dealer Deutz-Fahr", None),
            ("SAME", None, "Dealer Same", None),
            ("LAMBORGHINI", None, "Dealer Lamborghini", None),
        ]
    },
    "BX": {
        "marca_fields": ["Country", "State/Province", "County", "City", "ZIP code"],
        "brands": [
            ("DEUTZ-FAHR", None, "Dealer Deutz-Fahr", None),
            ("SAME", None, "Dealer SAME", None),
            ("LAMBORGHINI", None, "Dealer Lamborghini", None),
        ]
    }
}

# -------------------------------------------------
# FUNZIONE PRINCIPALE (LOGICA IDENTICA)
# -------------------------------------------------

def genera_js(INPUT_FILE: str, COUNTRY: str) -> Path:

    if COUNTRY not in COUNTRY_CONFIGS:
        raise ValueError(f"Paese non valido: {COUNTRY}")

    config = COUNTRY_CONFIGS[COUNTRY]

    df_raw = pd.read_excel(
        INPUT_FILE,
        sheet_name="geomarketing",
        engine="openpyxl",
        dtype=str
    )

    df = df_raw.dropna(axis=1, how="all")

    update_str = f"_update_{datetime.now().strftime('%d_%m_%Y')}"

    records = [
        ["9999", update_str, "99991", "_FINE"],
        ["99999", "non trovato", "99991", "dealer non trovato"]
    ]

    global_id = 1

    for brand, sap_col, dealer_col, salesman_col in config["brands"]:
        brand_id = 1

        for _, row in df.iterrows():
            if sap_col and sap_col not in df.columns:
                continue
            if sap_col and pd.isna(row[sap_col]):
                continue

            marca_values = [
                str(row[f])
                for f in config["marca_fields"]
                if f in df.columns and pd.notna(row[f])
            ]

            marca = " - ".join(marca_values)

            modello_parts = [brand]

            if sap_col and sap_col in df.columns:
                modello_parts.append(str(row[sap_col]))
            if dealer_col and dealer_col in df.columns:
                modello_parts.append(str(row[dealer_col]))
            if salesman_col and salesman_col in df.columns:
                modello_parts.append(str(row[salesman_col]))

            modello = " - ".join(modello_parts)

            records.append([str(global_id), marca, str(brand_id), modello])

            global_id += 1
            brand_id += 1

    js_content = (
        'Hierarchy.databases["pdd_marca_modello"]=\n'
        '{"levels":[{"id":"RIPMARCA","name":"MARCA","liveValues":["RIPMARCA","MARCA"]},'
        '{"id":"RIPMARCAMODELLO","name":"MODELLO"}],'
        '"header":{"RIPMARCA":0,"MARCA":1,"RIPMARCAMODELLO":2,"MODELLO":3},'
        '"records":[\n'
    )

    for i, r in enumerate(records):
        line = "[" + ",".join(f'"{x}"' for x in r) + "]"
        if i < len(records) - 1:
            line += ","
        js_content += line + "\n"

    js_content += "]};"

    output_dir = Path("generated")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / f"pdd_marca_modello_{COUNTRY}_{datetime.now().strftime('%d_%m_%Y')}.js"

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(js_content)

    return output_file

