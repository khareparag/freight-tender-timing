"""Download the current Eurostat and INSEE inputs. Standard library only, no API key.

Writes data/raw/*.csv, data/raw/SOURCES.json and data/FR_air_freight_INSEE_010766683.csv.
Run it after a quarterly release, then run analysis_fr.py, analysis_upgrades.py and
check_results.py, and review the diff before committing.
"""
import csv, io, json, urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
EUROSTAT = ("https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/sts_sepp_q/"
            "Q.PRC_PRR.{nace}.NSA.I21.DE+IT+ES+NL+PL+FR?format=SDMX-CSV&compressed=false")
INSEE = "https://api.insee.fr/series/BDM/data/SERIES_BDM/010766683"
QUARTER_END = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read().decode("utf-8-sig")


def eurostat(nace, name):
    url = EUROSTAT.format(nace=nace)
    text = get(url)
    rows = list(csv.DictReader(io.StringIO(text)))
    filled = [r for r in rows if r["OBS_VALUE"]]
    geos = {r["geo"] for r in filled}
    # Air H51 has no French series, INSEE covers it.
    if not {"DE", "IT", "ES", "NL", "PL"} <= geos:
        raise SystemExit(f"{nace}: markets missing from the download, got {sorted(geos)}")
    (RAW / name).write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    return {"file": f"data/raw/{name}", "url": url, "source_last_update": rows[0]["LAST UPDATE"],
            "latest_quarter": {g: max(r["TIME_PERIOD"] for r in filled if r["geo"] == g) for g in sorted(geos)}}


def insee(today):
    root = ET.fromstring(get(INSEE))
    series = next(e for e in root.iter() if e.tag.endswith("Series"))
    obs = sorted((o.get("TIME_PERIOD"), o.get("OBS_VALUE"), o.get("OBS_STATUS"))
                 for o in series.iter() if o.tag.endswith("Obs"))
    if len(obs) < 80:
        raise SystemExit(f"INSEE: only {len(obs)} observations")
    provisional = [q for q, _, status in obs if status == "P"]
    path = ROOT / "data" / "FR_air_freight_INSEE_010766683.csv"
    updated = series.get("LAST_UPDATE")
    lines = [
        "# Source: INSEE BDM series 010766683",
        "# Title: Indices des prix de production des services francais pour l'ensemble des marches (BtoAll) - CPF 51.21 - Transport aerien de fret",
        "# Base: 2021=100 | Frequency: quarterly | Adjustment: donnees brutes (NSA) | Champ: France metropolitaine",
        "# Concept: SPPI producer price index, air FREIGHT (NACE/CPF 51.21)",
        f"# Range: {obs[0][0]} to {obs[-1][0]} | Source last update {updated} | Retrieved {today} from {INSEE}",
        f"# Provisional in source: {', '.join(provisional) or 'none'}. geo=FR, mode=air.",
        "# NOTE: the other 5 countries use Eurostat H51 (air transport division, passenger included). This FR series is 51.21 (freight only).",
        "date,geo,mode,value",
    ]
    lines += [f"{q[:4]}-{QUARTER_END[q[-1]]},FR,air,{float(v)}" for q, v, _ in obs]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return {"file": f"data/{path.name}", "url": INSEE, "source_last_update": updated,
            "latest_quarter": {"FR": obs[-1][0]}, "provisional": provisional}


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    out = {"retrieved": today, "series": [
        eurostat("H51", "eurostat_sts_sepp_q_H51_air.csv"),
        eurostat("H494", "eurostat_sts_sepp_q_H494_road.csv"),
        insee(today)]}
    (RAW / "SOURCES.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=2))
