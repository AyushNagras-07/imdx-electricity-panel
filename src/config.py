from pathlib import Path
import os

root_dir = Path(__file__).resolve().parent.parent
raw_dir = Path(os.getenv("RAW_DATA_DIR", str(root_dir / "data" / "raw")))
outputs_dir = root_dir / "outputs"
docs_dir = root_dir / "docs"
panel_path = root_dir / "panel.csv"

fuels = ["coal", "gas", "hydro", "nuclear", "wind", "solar", "other"]
years = list(range(2010, 2025))

# 20 countries spanning all World Bank income tiers + required 6 + known data-problem cases
countries = [
    {"iso3": "IND", "m49": 356, "name": "India", "income_group": "Lower-middle", "reason": "Required; CEA reports Apr-Mar fiscal year + ~200 TWh industrial captive thermal"},
    {"iso3": "USA", "m49": 840, "name": "United States", "income_group": "High", "reason": "Required; EIA net vs UNSD gross (~200 TWh gap) + negative net pumped hydro"},
    {"iso3": "DEU", "m49": 276, "name": "Germany", "income_group": "High", "reason": "Required; nuclear exit by 2023 + gross/net CHP and legacy DDR/DEUW aliases"},
    {"iso3": "CHN", "m49": 156, "name": "China", "income_group": "Upper-middle", "reason": "Required; UNSD reports zero plant own-use (0927=0) + HKG/MAC/TWN split"},
    {"iso3": "BRA", "m49": 76, "name": "Brazil", "income_group": "Upper-middle", "reason": "Required; binational Itaipu hydro accounting + sugar bagasse subset 01BS"},
    {"iso3": "ZAF", "m49": 710, "name": "South Africa", "income_group": "Upper-middle", "reason": "Required; load shedding + unmetered rooftop solar missed by UNSD estimates"},
    {"iso3": "JPN", "m49": 392, "name": "Japan", "income_group": "High", "reason": "Post-Fukushima crude-oil burn (01CR) + Apr-Mar FY + 01MG coal-gas classification"},
    {"iso3": "GBR", "m49": 826, "name": "United Kingdom", "income_group": "High", "reason": "Rapid coal phase-out + large biomass/wind transition + gross/net divergence"},
    {"iso3": "AUS", "m49": 36, "name": "Australia", "income_group": "High", "reason": "National reporting uses Jul-Jun fiscal year + fast rooftop solar expansion"},
    {"iso3": "POL", "m49": 616, "name": "Poland", "income_group": "High", "reason": "High thermal plant own-use (~9.5% gross/net) + recent solar growth"},
    {"iso3": "MEX", "m49": 484, "name": "Mexico", "income_group": "Upper-middle", "reason": "Expected data problem: SENER/CFE vs private IPP & fuel-oil vs gas splits"},
    {"iso3": "TUR", "m49": 792, "name": "Turkiye", "income_group": "Upper-middle", "reason": "Country-name diacritic alias (Türkiye/Turkiye) + hydro/coal swings"},
    {"iso3": "PRY", "m49": 600, "name": "Paraguay", "income_group": "Upper-middle", "reason": "Expected data problem: 50% Itaipu hydro share exported to Brazil"},
    {"iso3": "NGA", "m49": 566, "name": "Nigeria", "income_group": "Lower-middle", "reason": "Expected data problem: massive off-grid/autoproducer diesel & gas vs grid-only"},
    {"iso3": "UKR", "m49": 804, "name": "Ukraine", "income_group": "Lower-middle", "reason": "Expected data problem: war/ZNPP outages, missing Ember 2023-2024"},
    {"iso3": "VNM", "m49": 704, "name": "Viet Nam", "income_group": "Lower-middle", "reason": "Expected data problem: 2019 UNSD estimated thermal/hydro split + solar FiT boom"},
    {"iso3": "EGY", "m49": 818, "name": "Egypt", "income_group": "Lower-middle", "reason": "Gas-heavy grid with early-2010s net vs gross reporting gaps"},
    {"iso3": "ETH", "m49": 231, "name": "Ethiopia", "income_group": "Low", "reason": "Expected data problem: >90% hydro + GERD commissioning gaps & source copying"},
    {"iso3": "COD", "m49": 180, "name": "Congo (DRC)", "income_group": "Low", "reason": "Expected data problem: naming aliases (Congo-Kinshasa) + echoed estimates"},
    {"iso3": "VEN", "m49": 862, "name": "Venezuela", "income_group": "Unclassified", "reason": "Expected data problem: institutional data collapse + divergent hydro estimates"},
]

country_map = {c["iso3"]: c for c in countries}
m49_to_iso = {c["m49"]: c["iso3"] for c in countries}

unsd_areas = "+".join(f"{c['m49']:03d}" for c in countries)
unsd_comms = "7000+7000T+7000H+7000N+7000S+7000W+7000O"
unsd_txs = (
    "01+018+019+015C+016C+015HY+016HY+015N+016N+015S+016S+015W+016W+015G+016G+"
    "015O+016O+015PH+016PH+01CL+01LB+01CP+01PT+01NG+01MG+01DL+01RF+01PP+01CR+"
    "01OS+01BI+01RW+01SBF+01LBF+01NRW+0927"
)

sources = {
    "ember_yearly_electricity.csv": {
        "name": "Ember Yearly Electricity Data",
        "url": "https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv",
        "accept": "text/csv",
        "licence": "CC BY 4.0",
    },
    "eia_intl.zip": {
        "name": "U.S. EIA International Energy Statistics (Bulk)",
        "url": "https://www.eia.gov/opendata/bulk/INTL.zip",
        "accept": "*/*",
        "licence": "U.S. Government Public Domain (17 U.S.C. 105)",
    },
    "unsd_energy.csv": {
        "name": "UNSD Energy Statistics Database (DF_UNDATA_ENERGY)",
        "url": f"https://data.un.org/ws/rest/data/UNSD,DF_UNDATA_ENERGY/A.{unsd_areas}.{unsd_comms}.{unsd_txs}?startPeriod=2010&endPeriod=2024",
        "accept": "application/vnd.sdmx.data+csv;version=1.0.0",
        "licence": "UNdata Free Reuse with Citation",
    },
    "owid_energy_audit.csv": {
        "name": "Our World in Data Energy Dataset (audit only)",
        "url": "https://nyc3.digitaloceanspaces.com/owid-public/data/energy/owid-energy-data.csv",
        "accept": "text/csv",
        "licence": "CC BY 4.0 (contains third-party EI series)",
    },
    "owid_codebook.csv": {
        "name": "Our World in Data Energy Codebook (audit only)",
        "url": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-codebook.csv",
        "accept": "text/csv",
        "licence": "CC BY 4.0",
    },
    "worldbank_population.zip": {
        "name": "World Bank Population Total (SP.POP.TOTL, bonus check)",
        "url": "https://api.worldbank.org/v2/en/indicator/SP.POP.TOTL?downloadformat=csv",
        "accept": "*/*",
        "licence": "CC BY 4.0",
    },
}
