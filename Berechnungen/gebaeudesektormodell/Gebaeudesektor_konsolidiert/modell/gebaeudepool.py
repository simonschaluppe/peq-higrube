"""Gebäudepool-Analyse: Wetter- und PV-Zeitreihen des Nachweistools und Kennwerte der Simulationstabelle.

Unabhängig von den Gebäudesektorszenarien (Notebooks 00–04). Das Modul liest nur und rechnet keine
Simulation. Schreibzugriffe erfolgen ausschließlich über `exportiere(...)`, das vom Notebook nur bei
`EXPORTIEREN=True` aufgerufen wird.

Quellen:
- `data/simulation/ka_PEQ_Nachweistool_DEV.xlsb`, Blätter `Wetter` und `PV-Import` (benötigt `pyxlsb`).
- `data/simulation/scenarios_v4.parquet` (benötigt `pyarrow`).
- `data/referenz/heizwaermebedarf_referenz.csv`: Referenz-Heizwärmebedarf unsanierter Bestandsgebäude
  (NGRP-Entwurf Mai 2025, Tabelle 53; TABULA/EPISCOPE-Typologie AEA 2014, Modellgebäude und Bandbreiten).
  NGRP: https://www.zvhausundeigentum.at/wp-content/uploads/2025/10/NGRP_Entwurf_Mai_2025.pdf
  TABULA: https://episcope.eu/fileadmin/tabula/public/docs/brochure/AT_TABULA_TypologyBrochure_AEA.pdf
- `data/referenz/oib_rl6_hwb_anforderungen.csv`: HWB-Anforderungen nach OIB-RL 6 je Geometrie (Sanierung 14er/20er
  Linie, Neubau 8er/9er/13er Linie) nach OIB-RL 6 Ausgabe September 2025, Punkt 4.4, mit lc je Geometrie vom Autor
  berechnet (12.12.2026); Bezugsfläche BGF konditioniert.

Ergebnisse für Kapitel 3.1 des Papers (Notebook `analysen/Gebaeudepool_Ergebnisse.ipynb`): Kennwerte je Hülle,
Versorgung und PV-Belegung, Haupteffekte der Faktoren sowie HWB-Vergleich einschließlich der Hüllen WD1–WD3.

Vergleich zweier Simulationstabellen (Abschnitt „Vergleich zweier Simulationstabellen“): paart die Gebäudetypen
zweier Parquet-Dateien über `scenario_name`, prüft identische Variationsfaktoren und beschreibt Unterschiede in
Presets, Solltemperaturen und Kennwerten. Exportnamen der Vergleichsdateien tragen das Suffix `_<A>_<B>`
(z. B. `_v5_v7`), abgeleitet aus den Dateinamen `scenarios_<A>.parquet` und `scenarios_<B>.parquet`.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

STUNDEN = 8760
# Blatt "Wetter": Zeile mit Slot-Namen, erste Datenzeile (0-basiert), 7 Spalten je Slot
WETTER_ZEILE_NAME = 20
WETTER_ZEILE_DATEN = 24
WETTER_GROESSEN = ['G_hor', 'G_ost', 'G_sued', 'G_west', 'G_nord', 'T_aussen', 'rF']
WETTER_EINHEITEN = {'G_hor': 'W/m²', 'G_ost': 'W/m²', 'G_sued': 'W/m²', 'G_west': 'W/m²',
                    'G_nord': 'W/m²', 'T_aussen': '°C', 'rF': '%'}
# Blatt "PV-Import": Kopfzeile mit Profilnamen, erste Datenzeile (0-basiert), Werte in kWh/h je kWp
PV_ZEILE_KOPF = 23
PV_ZEILE_DATEN = 24

STANDORTE = ('Innsbruck 2020', 'Wien 2020')
PV_PROFIL = 'Dach Ost-West 15° (Wien, 1130 kWh/kWp)'
PV_M2_JE_KWP = 5.0
MONATE = pd.date_range('2001-01-01', periods=STUNDEN, freq='h').month   # Nichtschaltjahr

SENTINEL = -2146826281          # Excel-Fehlerwert (#WERT!/#NV) im Parquet, als fehlend behandeln


# ---------------------------------------------------------------- Einlesen Nachweistool
def _blatt_zeilen(xlsb, blatt, bis_zeile):
    try:
        from pyxlsb import open_workbook
    except ImportError as err:
        raise ImportError('pyxlsb fehlt: pip install pyxlsb') from err
    zeilen = []
    with open_workbook(str(xlsb)) as wb:
        if blatt not in wb.sheets:
            raise KeyError(f'Blatt {blatt!r} nicht in {Path(xlsb).name}')
        with wb.get_sheet(blatt) as sh:
            for i, row in enumerate(sh.rows()):
                if i >= bis_zeile:
                    break
                zeilen.append({c.c: c.v for c in row if c.v is not None})
    return zeilen


def _matrix(zeilen, start, spalten):
    daten = np.full((STUNDEN, len(spalten)), np.nan)
    for k, z in enumerate(zeilen[start:start + STUNDEN]):
        for j, s in enumerate(spalten):
            v = z.get(s)
            if isinstance(v, (int, float)):
                daten[k, j] = v
    return daten


def lade_wetter(xlsb, standorte=STANDORTE):
    """Stündliche Wetterdaten (8760 h) je Standort-Slot aus Blatt 'Wetter'; Spalten (Standort, Größe)."""
    zeilen = _blatt_zeilen(xlsb, 'Wetter', WETTER_ZEILE_DATEN + STUNDEN)
    namen = {str(v).strip(): c for c, v in zeilen[WETTER_ZEILE_NAME].items() if isinstance(v, str)}
    teile = []
    for st in standorte:
        if st not in namen:
            raise KeyError(f'Wetter-Slot {st!r} nicht gefunden; vorhanden: {sorted(namen)}')
        c0 = namen[st]
        d = _matrix(zeilen, WETTER_ZEILE_DATEN, range(c0, c0 + 7))
        teile.append(pd.DataFrame(d, columns=pd.MultiIndex.from_product([[st], WETTER_GROESSEN])))
    df = pd.concat(teile, axis=1)
    df.index = pd.RangeIndex(1, STUNDEN + 1, name='Stunde')
    pruefe_zeitreihe(df, 'Wetter')
    return df


def lade_pv_profile(xlsb):
    """Alle PV-Profile aus Blatt 'PV-Import' (kWh/h je kWp, 8760 h), Spaltennamen = Profilnamen."""
    zeilen = _blatt_zeilen(xlsb, 'PV-Import', PV_ZEILE_DATEN + STUNDEN)
    kopf = {c: str(v).strip() for c, v in zeilen[PV_ZEILE_KOPF].items()
            if isinstance(v, str) and 'kWh/kWp' in v}
    d = _matrix(zeilen, PV_ZEILE_DATEN, list(kopf))
    df = pd.DataFrame(d, columns=list(kopf.values()))
    df.index = pd.RangeIndex(1, STUNDEN + 1, name='Stunde')
    pruefe_zeitreihe(df, 'PV-Import')
    return df


def pruefe_zeitreihe(df, name):
    if len(df) != STUNDEN:
        raise ValueError(f'{name}: {len(df)} statt {STUNDEN} Stunden')
    if df.isna().any().any():
        fehl = df.columns[df.isna().any()].tolist()
        raise ValueError(f'{name}: fehlende Werte in {fehl}')


# ---------------------------------------------------------------- Kennwerte Wetter und PV
def kennwerte_wetter(wetter):
    """Jahreskennwerte je Standort: Strahlungssummen kWh/m²a, Temperatur und Feuchte."""
    zeilen = []
    for st in wetter.columns.get_level_values(0).unique():
        w = wetter[st]
        z = {'Standort': st}
        for g in WETTER_GROESSEN[:5]:
            z[f'{g}_kWh_m2a'] = w[g].sum() / 1000
        z['T_mittel_C'] = w['T_aussen'].mean()
        z['T_min_C'] = w['T_aussen'].min()
        z['T_max_C'] = w['T_aussen'].max()
        z['Heizgradstunden_20_12_kKh'] = _hgs(w['T_aussen'])
        z['rF_mittel_pct'] = w['rF'].mean()
        zeilen.append(z)
    return pd.DataFrame(zeilen).set_index('Standort')


def _hgs(t, ti=20.0, tg=12.0):
    """Heizgradstunden 20/12 auf Stundenbasis (kKh), nur als Orientierungswert."""
    t = np.asarray(t, float)
    return float(np.where(t < tg, ti - t, 0).sum() / 1000)


def kennwerte_pv(profile, profil=PV_PROFIL, m2_je_kwp=PV_M2_JE_KWP):
    p = profile[profil]
    return pd.Series({
        'Profil': profil,
        'Ertrag_kWh_kWp_a': p.sum(),
        'Spitze_kWh_h_kWp': p.max(),
        'Stunden_mit_Ertrag': int((p > 0).sum()),
        'Flaeche_m2_kWp': m2_je_kwp,
        'Ertrag_kWh_m2_a': p.sum() / m2_je_kwp,
    })


def monatswerte(wetter, profile, profil=PV_PROFIL):
    """Monatswerte: Mitteltemperatur °C, horizontale Globalstrahlung kWh/m², PV-Ertrag kWh/kWp."""
    teile = {}
    for st in wetter.columns.get_level_values(0).unique():
        teile[(st, 'T_mittel_C')] = wetter[(st, 'T_aussen')].groupby(MONATE).mean().values
        teile[(st, 'G_hor_kWh_m2')] = (wetter[(st, 'G_hor')].groupby(MONATE).sum() / 1000).values
    teile[('PV', 'Ertrag_kWh_kWp')] = profile[profil].groupby(MONATE).sum().values
    df = pd.DataFrame(teile, index=pd.RangeIndex(1, 13, name='Monat'))
    return df


def zusammenfassung(kennw, pv):
    """Exporttabelle: Jahreskennwerte Wetter je Standort und Kennwerte des PV-Profils (lange Form)."""
    zeilen = [{'Gruppe': 'Wetter', 'Bezug': st, 'Kennwert': k, 'Wert': v}
              for st, r in kennw.iterrows() for k, v in r.items()]
    zeilen += [{'Gruppe': 'PV', 'Bezug': pv['Profil'], 'Kennwert': k, 'Wert': v}
               for k, v in pv.items() if k != 'Profil']
    return pd.DataFrame(zeilen).set_index(['Gruppe', 'Bezug', 'Kennwert'])


# ---------------------------------------------------------------- Abbildung
def abbildung_wetter_pv(monat, kennw, pv, standorte=STANDORTE):
    """Kompakte Abbildung (3 Felder): Monatsmitteltemperatur, horizontale Globalstrahlung, PV-Ertrag."""
    import matplotlib.pyplot as plt
    farben = {standorte[0]: '#405d77', standorte[1]: '#c36532'}
    lab = {s: s.replace(' 2020', '').replace('Wien', 'Vienna') for s in standorte}
    m = np.arange(1, 13)
    mk = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), constrained_layout=True)
    for s in standorte:
        ax[0].plot(m, monat[(s, 'T_mittel_C')], marker='o', ms=3, lw=1.4, color=farben[s],
                   label=f"{lab[s]} ({kennw.loc[s, 'T_mittel_C']:.1f} °C)")
    ax[0].axhline(0, color='#999999', lw=0.6)
    ax[0].set_ylabel('Outdoor temperature (°C)')
    ax[0].set_title('(a) Monthly mean temperature', fontsize=8.5, loc='left')
    b = 0.38
    for k, s in enumerate(standorte):
        ax[1].bar(m + (k - 0.5) * b, monat[(s, 'G_hor_kWh_m2')], width=b, color=farben[s],
                  label=f"{lab[s]} ({kennw.loc[s, 'G_hor_kWh_m2a']:,.0f} kWh/m²a)")
    ax[1].set_ylabel('Global horizontal (kWh/m²)')
    ax[1].set_title('(b) Global horizontal irradiation', fontsize=8.5, loc='left')
    ax[2].bar(m, monat[('PV', 'Ertrag_kWh_kWp')], width=0.7, color='#e9be4e',
              label=f"E-W 15° ({pv['Ertrag_kWh_kWp_a']:,.0f} kWh/kWp·a)")
    ax[2].set_ylabel('PV yield (kWh/kWp)')
    ax[2].set_title('(c) Roof PV profile', fontsize=8.5, loc='left')
    for a in ax:
        a.set_xticks(m)
        a.set_xticklabels(mk, fontsize=7)
        a.tick_params(axis='y', labelsize=7)
        a.yaxis.label.set_size(7.5)
        a.legend(fontsize=6.5, frameon=False, loc='upper left')
        a.spines[['top', 'right']].set_visible(False)
    ax[0].set_ylim(-5, 28)
    ax[1].set_ylim(0, max(monat[(s, 'G_hor_kWh_m2')].max() for s in standorte) * 1.3)
    ax[2].set_ylim(0, monat[('PV', 'Ertrag_kWh_kWp')].max() * 1.3)
    return fig


# ---------------------------------------------------------------- Simulationstabelle (Parquet)
FAKTOREN = ['preset_recorded_geometry', 'preset_recorded_hulls', 'preset_recorded_heating_system',
            'preset_recorded_cooling_system', 'preset_recorded_dhw_system', 'PV_roof_share',
            'preset_recorded_flexibility_system', 'weather_name', 'preset_recorded_building_mass',
            'preset_recorded_ventilation_system', 'preset_recorded_heating_period',
            'preset_recorded_cooling_period', 'preset_recorded_air_tightness',
            'preset_recorded_mobile_shading', 'preset_recorded_battery_system']
KENNWERTE = ['QH', 'QC', 'UED_dhw', 'UED_plugloads', 'UED_lighting', 'UED_auxiliary',
             'UED_ventilation', 'EUI_el_total', 'PV_kWp', 'PV_total', 'PV_own_consumption',
             'PV_to_Egrid', 'EUI_self_sufficiency', 'heat_cop_1el', 'cool_cop_1el']


def parquet_spalten(pfad):
    import pyarrow.parquet as pq
    return pq.ParquetFile(str(pfad)).schema_arrow.names


def lade_parquet(pfad, spalten):
    """Liest nur die vorhandenen der gewünschten Spalten; Excel-Fehlerwerte werden zu NaN."""
    vorhanden = set(parquet_spalten(pfad))
    sp = [c for c in dict.fromkeys(spalten) if c in vorhanden]
    df = pd.read_parquet(str(pfad), columns=sp)
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            df[c] = df[c].mask(df[c] == SENTINEL)
    return df


def faktorabdeckung(df):
    """Anzahl Ausprägungen und Häufigkeiten je Variationsfaktor."""
    zeilen = []
    for c in [c for c in FAKTOREN if c in df]:
        vc = df[c].value_counts(dropna=False)
        zeilen.append({'Faktor': c, 'Auspraegungen': int(df[c].nunique(dropna=True)),
                       'Haeufigkeiten': '; '.join(f'{k} ({v})' for k, v in vc.items())})
    return pd.DataFrame(zeilen)


def versorgungsvarianten(df):
    """Heizungs-Preset × Kühl-Preset: zeigt, ob gleiche Heizungsbezeichnungen mehrere Versorgungs-Presets bilden."""
    h, k = 'preset_recorded_heating_system', 'preset_recorded_cooling_system'
    if h not in df or k not in df:
        return pd.DataFrame()
    t = df.groupby([h, k], dropna=False).size().rename('Varianten').reset_index()
    return t.sort_values([h, k]).reset_index(drop=True)


def kennwerte_verteilung(df, gruppe=None, spalten=KENNWERTE):
    """Median, 5. und 95. Perzentil, Minimum und Maximum je Kennwert (optional je Gruppe)."""
    sp = [c for c in spalten if c in df]
    if gruppe is None:
        d = df[sp].apply(pd.to_numeric, errors='coerce')
        return d.describe(percentiles=[.05, .5, .95]).T[['count', 'min', '5%', '50%', '95%', 'max']]
    d = df[[gruppe] + sp].copy()
    d[sp] = d[sp].apply(pd.to_numeric, errors='coerce')
    return d.groupby(gruppe)[sp].median()


# ---------------------------------------------------------------- Heizwärmebedarf: Plausibilität
# Unsanierte Hüllen-Presets je Gebäudekategorie und Baualtersklasse (TABULA-Klassen I–VI)
HWB_KLASSEN = {'bis1919': 'I', '1919 - 44': 'II', '1945 - 59': 'III', '1960 - 79': 'IV',
               '1980 - 89': 'V', '1990 - 99': 'VI'}
HWB_PERIODEN = {'I': '–1918', 'II': '1919–44', 'III': '1945–59', 'IV': '1960–79',
                'V': '1980–89', 'VI': '1990–99'}
# Zuordnung Modellkategorie (Präfix der Geometrie) → Kategorie der Referenzquelle
HWB_ZUORDNUNG = {
    'NGRP':   {'EFH': 'EFH', 'RH': 'EFH', 'MFH': 'MFH', 'GWB': 'GWB', 'NiWo': 'DLG'},
    'TABULA': {'EFH': 'EFH', 'RH': 'RH', 'MFH': 'MFH', 'GWB': 'MWB'},
}
HWB_SPALTEN = ['preset_recorded_geometry', 'preset_recorded_hulls', 'weather_name',
               'UED_heating', 'NFA_to_GFA_ratio']


def lade_hwb_referenz(pfad):
    """Referenztabelle (Semikolon, UTF-8): quelle, kategorie, klasse, periode_quelle, hwb_kwh_m2a, hwb_min, hwb_max."""
    ref = pd.read_csv(pfad, sep=';', encoding='utf-8')
    fehlt = {'quelle', 'kategorie', 'klasse', 'hwb_kwh_m2a', 'hwb_min', 'hwb_max'} - set(ref.columns)
    if fehlt:
        raise KeyError(f'Referenztabelle ohne Spalten {sorted(fehlt)}')
    return ref


def hwb_modell(df):
    """Heizwärmebedarf unsanierter Hüllen je Gebäudetyp in kWh/m² BGF·a (UED_heating je NFA × NFA/BGF)."""
    fehlt = [c for c in HWB_SPALTEN if c not in df]
    if fehlt:
        raise KeyError(f'Spalten fehlen: {fehlt}')
    d = df[df['preset_recorded_hulls'].astype(str).str.contains('_')].copy()
    d['kategorie'] = d['preset_recorded_hulls'].str.split('_').str[0]
    d['klasse'] = d['preset_recorded_hulls'].str.split('_', n=1).str[1].map(HWB_KLASSEN)
    if d['klasse'].isna().any():
        raise ValueError(f"unbekannte Hüllen-Presets: {sorted(d.loc[d['klasse'].isna(), 'preset_recorded_hulls'].unique())}")
    d['modellkategorie'] = d['preset_recorded_geometry'].str.split('_').str[0]
    d['hwb_bgf'] = pd.to_numeric(d['UED_heating'], errors='coerce') * pd.to_numeric(d['NFA_to_GFA_ratio'], errors='coerce')
    return d[['preset_recorded_geometry', 'modellkategorie', 'kategorie', 'klasse', 'weather_name', 'hwb_bgf']]


def hwb_vergleich(modell, ref):
    """Je Geometrie und Baualtersklasse: Modell-Median, 5./95. Perzentil, Median je Wetter sowie Referenzwerte.

    NGRP-Klasse IV (1960–79) ist der Mittelwert der NGRP-Perioden 1961–70 und 1971–80; RH wird mit NGRP-EFH,
    NiWo mit NGRP-DLG verglichen; für NiWo gibt es keinen TABULA-Wert.
    """
    g = modell.groupby(['preset_recorded_geometry', 'modellkategorie', 'klasse'])['hwb_bgf']
    t = pd.DataFrame({'n': g.size(), 'modell_median': g.median(),
                      'modell_p05': g.quantile(0.05), 'modell_p95': g.quantile(0.95)})
    w = modell.groupby(['preset_recorded_geometry', 'modellkategorie', 'klasse', 'weather_name'])['hwb_bgf'].median().unstack()
    w.columns = [f"modell_median_{str(c).split()[0].lower()}" for c in w.columns]
    t = t.join(w).reset_index()
    r = ref.groupby(['quelle', 'kategorie', 'klasse']).agg(
        hwb=('hwb_kwh_m2a', 'mean'), hwb_min=('hwb_min', 'min'), hwb_max=('hwb_max', 'max')).reset_index()
    for quelle, zuord in HWB_ZUORDNUNG.items():
        rq = r[r['quelle'] == quelle].set_index(['kategorie', 'klasse'])
        schl = list(zip(t['modellkategorie'].map(zuord), t['klasse']))
        k = quelle.lower()
        t[f'{k}_kategorie'] = t['modellkategorie'].map(zuord)
        t[k] = [rq['hwb'].get(s, np.nan) for s in schl]
        if quelle == 'TABULA':
            t['tabula_min'] = [rq['hwb_min'].get(s, np.nan) for s in schl]
            t['tabula_max'] = [rq['hwb_max'].get(s, np.nan) for s in schl]
        t[f'verhaeltnis_{k}'] = t['modell_median'] / t[k]
    t.insert(3, 'periode', t['klasse'].map(HWB_PERIODEN))
    ordnung = {k: i for i, k in enumerate(HWB_PERIODEN)}
    t = t.sort_values(['preset_recorded_geometry', 'klasse'], key=lambda s: s.map(ordnung) if s.name == 'klasse' else s)
    return t.set_index(['preset_recorded_geometry', 'klasse'])


def abbildung_hwb_vergleich(vergleich):
    """Ein Feld je Modellkategorie: Modell-Median je Geometrie (Linie, Band 5.–95. Perzentil), NGRP und TABULA."""
    import matplotlib.pyplot as plt
    v = vergleich.reset_index()
    kat = [k for k in ['EFH', 'RH', 'MFH', 'GWB', 'NiWo'] if k in set(v['modellkategorie'])]
    kl = list(HWB_PERIODEN)
    x = np.arange(len(kl))
    farben = ['#405d77', '#c36532', '#6b8e5a']
    fig, ax = plt.subplots(1, len(kat), figsize=(7.2, 2.6), sharey=True, constrained_layout=True)
    ax = np.atleast_1d(ax)
    for a, k in zip(ax, kat):
        vk = v[v['modellkategorie'] == k]
        for j, (geo, vg) in enumerate(vk.groupby('preset_recorded_geometry')):
            vg = vg.set_index('klasse').reindex(kl)
            a.fill_between(x, vg['modell_p05'], vg['modell_p95'], color=farben[j % 3], alpha=0.15, lw=0)
            a.plot(x, vg['modell_median'], marker='o', ms=2.5, lw=1.2, color=farben[j % 3], label=geo)
        ref = vk.drop_duplicates('klasse').set_index('klasse').reindex(kl)
        a.plot(x, ref['ngrp'], ls='none', marker='D', ms=3.5, mfc='white', mec='black', label='NGRP')
        if ref['tabula'].notna().any():
            # Bandbreite als Linie, Modellgebäude als Punkt (einzelne Modellgebäude liegen außerhalb der Bandbreite)
            a.vlines(x + 0.15, ref['tabula_min'], ref['tabula_max'], color='#7a7a7a', lw=0.8)
            a.plot(x + 0.15, ref['tabula'], ls='none', marker='s', ms=3, color='#7a7a7a', label='TABULA')
        a.set_title(k, fontsize=8.5, loc='left')
        a.set_xticks(x)
        a.set_xticklabels([HWB_PERIODEN[c] for c in kl], rotation=90, fontsize=6.5)
        a.tick_params(axis='y', labelsize=7)
        a.spines[['top', 'right']].set_visible(False)
        a.legend(fontsize=5.5, frameon=False, loc='upper right')
    ax[0].set_ylabel('Heating demand (kWh/m² GFA·a)', fontsize=7.5)
    ax[0].set_ylim(bottom=0)
    return fig


# ---------------------------------------------------------------- Kapitel 3.1: Kennwerte der Gebäudetypen
# Hüllengruppen: unsanierte Presets (Baualtersklassen I–VI) und Dämmstandards WD1–WD3
HUELLEN_GRUPPEN = ['unsaniert', '10 cm', '20 cm', '30 cm']
HUELLEN_WD = {'WD1 (1/3, 10cm)': ('WD1', '10 cm'), 'WD2 (2/3, 20cm)': ('WD2', '20 cm'),
              'WD3 (3/3, 30cm)': ('WD3', '30 cm')}
GEOMETRIEN = ['EFH_1G', 'EFH_2G', 'RH_2G', 'MFH_2G', 'MFH_4G', 'GWB_5G', 'GWB_7G', 'NiWo_1G', 'NiWo_2G', 'NiWo_3G']
# Versorgungs-Preset aus Heizungsbezeichnung und Kühlsystem (Freecooling nur bei Erdwärme-WP)
VERSORGUNG_KURZ = {
    'Wärmepumpe (Erdwärme)': 'WP_Sole', 'Wärmepumpe (Grundwasser)': 'WP_Wasser',
    'Wärmepumpe (Luft-Wasser)': 'WP_Luft', 'Fernwärme Wien': 'FW_Wien',
    'Fernwärme (Heizwerk erneuerbar)': 'FW_erneuerbar', 'Biomasse': 'Biomasse', 'Erdgasheizung': 'Erdgas',
    'Ölheizung': 'Oel', 'Elektroheizung': 'Elektro'}
VERSORGUNG_EN = {'WP_Sole': 'GSHP', 'WP_Sole_fc': 'GSHP + free cooling', 'WP_Wasser': 'Groundwater HP',
                 'WP_Luft': 'Air-to-water HP', 'FW_Wien': 'DH Vienna mix', 'FW_erneuerbar': 'DH renewable',
                 'Biomasse': 'Biomass', 'Erdgas': 'Natural gas', 'Oel': 'Oil', 'Elektro': 'Direct electric'}
# Strombedarf wie in Abschnitt 2.4 des Papers: EUI_el_total − EUIev_el (ohne E-Mobilität, vor PV-Eigenverbrauch)
ERGEBNIS_KENNWERTE = {'UED_heating': 'Heizwärmebedarf', 'el_demand': 'Strombedarf ohne E-Mobilität',
                      'PV_total': 'PV-Ertrag'}
ERGEBNIS_SPALTEN = ['scenario_name', 'preset_recorded_geometry', 'preset_recorded_hulls',
                    'preset_recorded_heating_system', 'preset_recorded_cooling_system', 'PV_roof_share',
                    'preset_recorded_flexibility_system', 'weather_name', 'preset_recorded_building_mass',
                    'NFA_to_GFA_ratio', 'UED_heating', 'EUI_el_total', 'EUIev_el', 'PV_total']
ERGEBNIS_FAKTOREN = {'preset_recorded_geometry': 'Geometrie', 'huelle': 'Hülle', 'versorgung': 'Versorgung',
                     'PV_roof_share': 'PV-Belegung', 'preset_recorded_flexibility_system': 'Flexibilität',
                     'weather_name': 'Wetter', 'preset_recorded_building_mass': 'Speichermasse'}


def huellengruppe(hulls):
    """Hüllen-Preset → Gruppe 'unsaniert', '10 cm', '20 cm' oder '30 cm'."""
    h = pd.Series(hulls, dtype='object').astype(str)
    g = h.map({k: v[1] for k, v in HUELLEN_WD.items()})
    g = g.where(g.notna(), np.where(h.str.contains('_'), 'unsaniert', None))
    if g.isna().any():
        raise ValueError(f'unbekannte Hüllen-Presets: {sorted(h[g.isna()].unique())}')
    return pd.Categorical(g, categories=HUELLEN_GRUPPEN, ordered=True)


def versorgung_preset(heizung, kuehlung):
    """Versorgungs-Preset (zehn Ausprägungen): Heizungsbezeichnung, Erdwärme-WP mit Freecooling getrennt."""
    h = pd.Series(heizung, dtype='object').map(VERSORGUNG_KURZ)
    if h.isna().any():
        raise ValueError(f'unbekannte Heizungs-Presets: {sorted(pd.Series(heizung)[h.isna()].unique())}')
    fc = pd.Series(kuehlung, dtype='object').astype(str).str.contains('Free Cooling', case=False).values
    return h.where(~((h == 'WP_Sole').values & fc), 'WP_Sole_fc')


def ergebnisdaten(df):
    """Ergänzt Hüllengruppe und Versorgungs-Preset; Kennwerte bleiben in kWh/m² NFA·a."""
    fehlt = [c for c in ERGEBNIS_SPALTEN if c not in df]
    if fehlt:
        raise KeyError(f'Spalten fehlen: {fehlt}')
    d = df.copy()
    d['huelle'] = huellengruppe(d['preset_recorded_hulls'])
    d['versorgung'] = versorgung_preset(d['preset_recorded_heating_system'], d['preset_recorded_cooling_system']).values
    for c in ['UED_heating', 'EUI_el_total', 'EUIev_el', 'PV_total']:
        d[c] = pd.to_numeric(d[c], errors='coerce')
    d['el_demand'] = d['EUI_el_total'] - d['EUIev_el']
    return d


def kennwerte_gruppen(d, gruppen=('huelle', 'versorgung', 'PV_roof_share', 'preset_recorded_geometry')):
    """Lange Tabelle: Kennwert × Gruppierung × Ausprägung mit n, Median, 5./95. Perzentil, Min, Max (kWh/m² NFA·a)."""
    zeilen = []
    for k in ERGEBNIS_KENNWERTE:
        teile = [('gesamt', pd.Series('alle', index=d.index))] + [(g, d[g].astype(str)) for g in gruppen]
        for gname, schl in teile:
            for aus, x in d[k].groupby(schl, sort=False):
                x = x.dropna()
                zeilen.append({'kennwert': k, 'gruppierung': gname, 'auspraegung': aus, 'n': len(x),
                               'median': x.median(), 'p05': x.quantile(.05), 'p95': x.quantile(.95),
                               'min': x.min(), 'max': x.max()})
    t = pd.DataFrame(zeilen)
    t.insert(1, 'einheit', 'kWh/m² NFA·a')
    return t


def haupteffekte(d, kennwerte=tuple(ERGEBNIS_KENNWERTE), faktoren=tuple(ERGEBNIS_FAKTOREN)):
    """Anteil der Varianz, den jeder Faktor allein erklärt (eta², Haupteffekt im vollfaktoriellen Raster).

    Im balancierten Raster sind die Haupteffekte orthogonal; die Summe < 1 entspricht dem Anteil der Wechselwirkungen.
    """
    zeilen = []
    for k in kennwerte:
        y = d[k]
        sst = ((y - y.mean()) ** 2).sum()
        for f in faktoren:
            m = y.groupby(d[f].astype(str)).transform('mean')
            zeilen.append({'kennwert': k, 'faktor': f, 'eta2': ((m - y.mean()) ** 2).sum() / sst if sst > 0 else np.nan})
    t = pd.DataFrame(zeilen).pivot(index='faktor', columns='kennwert', values='eta2')
    t = t.reindex(list(faktoren))[list(kennwerte)]
    t.loc['Summe Haupteffekte'] = t.sum()
    return t


def abbildung_kennwerte(d):
    """Drei Felder in kWh/m² NFA·a: (a) Heizwärmebedarf je Geometrie und Hülle, (b) Strombedarf je Versorgung,
    (c) PV-Ertrag je Geometrie und PV-Belegung. Punkte = Median, Linien = 5.–95. Perzentil über alle übrigen Faktoren."""
    import matplotlib.pyplot as plt
    farben = {'unsaniert': '#7a7a7a', '10 cm': '#c36532', '20 cm': '#e9be4e', '30 cm': '#405d77',
              0.3: '#e9be4e', 0.7: '#c36532', 0.9: '#7a2e1a'}
    geo = [g for g in GEOMETRIEN if g in set(d['preset_recorded_geometry'])]
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 3.0), constrained_layout=True,
                           gridspec_kw={'width_ratios': [1.25, 1.0, 1.25]})

    def strich(a, x, s, farbe, label):
        a.vlines(x, s.quantile(.05), s.quantile(.95), color=farbe, lw=0.9, alpha=0.8)
        a.plot(x, s.median(), 'o', ms=3, color=farbe, label=label)

    x = np.arange(len(geo))
    for j, h in enumerate(HUELLEN_GRUPPEN):
        dh = d[d['huelle'] == h]
        for i, g in enumerate(geo):
            strich(ax[0], x[i] + (j - 1.5) * 0.18, dh.loc[dh['preset_recorded_geometry'] == g, 'UED_heating'],
                   farben[h], {'unsaniert': 'Unrefurbished'}.get(h, h) if i == 0 else None)
    ax[0].set_ylabel('Space heating demand (kWh/m² NFA·a)')
    ax[0].set_title('(a) Heating demand by envelope', fontsize=8.5, loc='left')
    ax[0].legend(fontsize=6, frameon=False)

    vs = d.groupby('versorgung')['el_demand'].median().sort_values().index.tolist()
    for i, v in enumerate(vs):
        strich(ax[1], i, d.loc[d['versorgung'] == v, 'el_demand'], '#405d77', None)
    ax[1].set_xticks(range(len(vs)))
    ax[1].set_xticklabels([VERSORGUNG_EN.get(v, v) for v in vs], rotation=90, fontsize=6.5)
    ax[1].set_ylabel('Electricity demand (kWh/m² NFA·a)')
    ax[1].set_title('(b) Electricity by heat supply', fontsize=8.5, loc='left')

    for j, s in enumerate([0.3, 0.7, 0.9]):
        ds = d[d['PV_roof_share'] == s]
        for i, g in enumerate(geo):
            strich(ax[2], x[i] + (j - 1) * 0.22, ds.loc[ds['preset_recorded_geometry'] == g, 'PV_total'],
                   farben[s], f'{s:.0%} roof' if i == 0 else None)
    ax[2].set_ylabel('PV generation (kWh/m² NFA·a)')
    ax[2].set_title('(c) PV generation by roof coverage', fontsize=8.5, loc='left')
    ax[2].legend(fontsize=6, frameon=False)
    for a in (ax[0], ax[2]):
        a.set_xticks(x)
        a.set_xticklabels(geo, rotation=90, fontsize=6.5)
    for a in ax:
        a.tick_params(axis='y', labelsize=7)
        a.yaxis.label.set_size(7.5)
        a.set_ylim(bottom=0)
        a.spines[['top', 'right']].set_visible(False)
    return fig


# ---------------------------------------------------------------- Kapitel 3.1: HWB mit WD1–WD3 und OIB-RL 6
OIB_LINIEN = ['Sanierung 20er Linie', 'Sanierung 14er Linie', 'Neubau 13er Linie', 'Neubau 9er Linie',
              'Neubau 8er Linie']
OIB_SPALTEN = {'Sanierung 20er Linie': 'oib_san20', 'Sanierung 14er Linie': 'oib_san14',
               'Neubau 13er Linie': 'oib_neu13', 'Neubau 9er Linie': 'oib_neu9', 'Neubau 8er Linie': 'oib_neu8'}


def lade_oib_anforderungen(pfad):
    """OIB-RL 6 HWB-Anforderungen (Semikolon, UTF-8): anforderung, massnahme, nachweisweg, geometrie, hwb_kwh_m2a,
    formel, bezugsflaeche, fundstelle. Rückgabe breit: Zeile je Geometrie, Spalten oib_san20 … oib_neu8;
    die Bezugsfläche steht in `attrs['bezugsflaeche']`."""
    ref = pd.read_csv(pfad, sep=';', encoding='utf-8')
    fehlt = {'anforderung', 'geometrie', 'hwb_kwh_m2a'} - set(ref.columns)
    if fehlt:
        raise KeyError(f'OIB-Tabelle ohne Spalten {sorted(fehlt)}')
    unbekannt = set(ref['anforderung']) - set(OIB_LINIEN)
    if unbekannt:
        raise ValueError(f'unbekannte Anforderungen: {sorted(unbekannt)}')
    if ref.duplicated(['anforderung', 'geometrie']).any():
        raise ValueError('doppelte Einträge Anforderung × Geometrie')
    t = ref.pivot(index='geometrie', columns='anforderung', values='hwb_kwh_m2a')
    t = t.reindex(columns=OIB_LINIEN).rename(columns=OIB_SPALTEN)
    t.index.name = 'preset_recorded_geometry'
    if 'bezugsflaeche' in ref:
        b = ref['bezugsflaeche'].dropna().unique()
        if len(b) != 1:
            raise ValueError(f'uneinheitliche Bezugsfläche: {list(b)}')
        t.attrs['bezugsflaeche'] = str(b[0])
    return t


def oib_lc_abgeleitet(oib):
    """Charakteristische Länge lc in m je Geometrie, aus jeder OIB-Linie zurückgerechnet
    (Faktor × (1 + k / lc), OIB-RL 6 2025, Punkt 4.4). Dient als Konsistenzprüfung der Tabelle."""
    k = {'oib_san14': (14, 2.8), 'oib_san20': (20, 2.5), 'oib_neu13': (13, 3.0), 'oib_neu9': (9, 3.0),
         'oib_neu8': (8, 3.0)}
    return pd.DataFrame({c: kk / (oib[c] / a - 1) for c, (a, kk) in k.items()})


def hwb_modell_saniert(df):
    """Heizwärmebedarf der Hüllen WD1–WD3 je Gebäudetyp in kWh/m² BGF·a (UED_heating je NFA × NFA/BGF)."""
    fehlt = [c for c in HWB_SPALTEN if c not in df]
    if fehlt:
        raise KeyError(f'Spalten fehlen: {fehlt}')
    d = df[df['preset_recorded_hulls'].isin(list(HUELLEN_WD))].copy()
    d['klasse'] = d['preset_recorded_hulls'].map({k: v[0] for k, v in HUELLEN_WD.items()})
    d['kategorie'] = 'WD'
    d['modellkategorie'] = d['preset_recorded_geometry'].str.split('_').str[0]
    d['hwb_bgf'] = pd.to_numeric(d['UED_heating'], errors='coerce') * pd.to_numeric(d['NFA_to_GFA_ratio'], errors='coerce')
    return d[['preset_recorded_geometry', 'modellkategorie', 'kategorie', 'klasse', 'weather_name', 'hwb_bgf']]


def hwb_vergleich_gesamt(vgl_unsaniert, modell_saniert, oib):
    """Vergleich unsanierter Hüllen (aus `hwb_vergleich`) ergänzt um WD1–WD3 und OIB-Anforderungen je Geometrie.

    Für WD-Zeilen gibt es keine NGRP/TABULA-Werte. OIB-Spalten gelten je Geometrie für alle Zeilen;
    `oib_bezugsflaeche` nennt die Bezugsfläche der OIB-Werte (BGF konditioniert, wie `modell_median`).
    """
    g = modell_saniert.groupby(['preset_recorded_geometry', 'modellkategorie', 'klasse'])['hwb_bgf']
    t = pd.DataFrame({'n': g.size(), 'modell_median': g.median(),
                      'modell_p05': g.quantile(0.05), 'modell_p95': g.quantile(0.95)})
    w = modell_saniert.groupby(['preset_recorded_geometry', 'modellkategorie', 'klasse', 'weather_name'])['hwb_bgf'].median().unstack()
    w.columns = [f"modell_median_{str(c).split()[0].lower()}" for c in w.columns]
    t = t.join(w).reset_index()
    t.insert(3, 'periode', t['klasse'].map({v[0]: v[1] for v in HUELLEN_WD.values()}))
    u = vgl_unsaniert.reset_index()
    v = pd.concat([u, t], ignore_index=True)
    bezug = oib.attrs.get('bezugsflaeche', 'BGF konditioniert')
    v = v.merge(oib.reset_index(), on='preset_recorded_geometry', how='left')
    v['oib_bezugsflaeche'] = bezug
    for c in OIB_SPALTEN.values():
        v[f'verhaeltnis_{c}'] = v['modell_median'] / v[c]
    reihe = {k: i for i, k in enumerate(list(HWB_PERIODEN) + [x[0] for x in HUELLEN_WD.values()])}
    v['_g'] = v['preset_recorded_geometry'].map({g: i for i, g in enumerate(GEOMETRIEN)})
    v['_k'] = v['klasse'].map(reihe)
    v = v.sort_values(['_g', '_k']).drop(columns=['_g', '_k'])
    return v.set_index(['preset_recorded_geometry', 'klasse'])


def oib_einordnung(vergleich):
    """WD1–WD3 je Geometrie: Modell-Median (BGF) und Einordnung gegenüber den OIB-Linien."""
    v = vergleich.reset_index()
    v = v[v['klasse'].isin([x[0] for x in HUELLEN_WD.values()])].copy()

    def lage(r):
        m = r['modell_median']
        if m <= r['oib_neu8']:
            return '≤ Neubau 8er'
        if m <= r['oib_neu9']:
            return 'Neubau 8er–9er'
        if m <= r['oib_neu13']:
            return 'Neubau 9er–13er'
        if m <= r['oib_san14']:
            return 'Neubau 13er–Sanierung 14er'
        if m <= r['oib_san20']:
            return 'Sanierung 14er–20er'
        return '> Sanierung 20er'
    v['einordnung'] = v.apply(lage, axis=1)
    return v.pivot(index='preset_recorded_geometry', columns='periode', values='einordnung').reindex(
        [g for g in GEOMETRIEN if g in set(v['preset_recorded_geometry'])])[[x[1] for x in HUELLEN_WD.values()]]


def lade_hwb_gesamt(pfad):
    """Liest die exportierte Tabelle `heating_demand_plausibility_summary.csv` (Ergebnis von `hwb_vergleich_gesamt`)
    als Vergleichstabelle mit Index (Geometrie, Klasse) – Grundlage für Abbildungen ohne Neuberechnung."""
    pfad = Path(pfad)
    if not pfad.is_file():
        raise FileNotFoundError(f'Tabelle fehlt: {pfad}')
    v = pd.read_csv(pfad, encoding='utf-8', dtype={'preset_recorded_geometry': str, 'klasse': str})
    pflicht = {'preset_recorded_geometry', 'klasse', 'modell_median', 'modell_p05', 'modell_p95'}
    if not pflicht <= set(v.columns):
        raise ValueError(f'Spalten fehlen in {pfad.name}: {sorted(pflicht - set(v.columns))}')
    return v.set_index(['preset_recorded_geometry', 'klasse'])


# ---------------------------------------------------------------- Kubatur-Icons (OBJ)
KUBATUR_FARBEN = {'roof': '#8d6e63', 'wall': '#eceff1', 'window': '#90caf9'}
def lade_kubaturen(pfad):
    """Liest eine OBJ-Datei mit einem Objekt je Geometrie (`o EFH_2G`, Fenster als `o EFH_2G_Fenster`).
    Ergebnis: {Geometrie: [(Eckpunkte n×3, Material), ...]} in m. Nur Lesen, keine Berechnung."""
    pfad = Path(pfad)
    if not pfad.is_file():
        raise FileNotFoundError(f'Kubaturdatei fehlt: {pfad}')
    v, aus, obj, mat = [], {}, None, 'wall'
    for zeile in pfad.read_text(encoding='utf-8').splitlines():
        t = zeile.split()
        if not t:
            continue
        if t[0] == 'v':
            v.append([float(c) for c in t[1:4]])
        elif t[0] == 'o':
            obj = t[1].removesuffix('_Fenster')
        elif t[0] == 'usemtl':
            mat = t[1]
        elif t[0] == 'f':
            if obj is None:
                raise ValueError(f'{pfad.name}: Fläche ohne Objektname')
            idx = [int(c.split('/')[0]) for c in t[1:]]
            aus.setdefault(obj, []).append((np.array([v[i - 1 if i > 0 else i] for i in idx]), mat))
    return aus
def zeichne_kubatur(ax, flaechen, azimut=-55, elevation=28, massstab=None, anker='NE'):
    """Isometrische Ansicht einer Kubatur in `ax` (Achsen ausgeblendet). Malerverfahren nach Tiefe;
    Fenster liegen auf der Wand und werden direkt danach gezeichnet. `massstab` in m je Achseneinheit."""
    from matplotlib.collections import PolyCollection
    a, e = np.radians(azimut), np.radians(elevation)
    def proj(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        xr = x * np.cos(a) - y * np.sin(a); yr = x * np.sin(a) + y * np.cos(a)
        return np.c_[xr, z * np.cos(e) + yr * np.sin(e)], yr * np.cos(e) - z * np.sin(e)
    alle = np.vstack([p for p, _ in flaechen]); mitte = alle.mean(axis=0)
    blick = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])   # Richtung in die Tiefe
    teile = []
    for p, m in flaechen:
        n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / (np.linalg.norm(n) or 1)
        if np.dot(n, p.mean(axis=0) - mitte) < 0:   # Normale nach außen (Kubaturen sind Quader)
            n = -n
        if np.dot(n, blick) >= -1e-9:               # abgewandte Flächen weglassen
            continue
        uv, tiefe = proj(p - [mitte[0], mitte[1], 0])
        teile.append((m == 'window', -tiefe.mean(), uv, m))
    teile.sort(key=lambda t: (t[0], t[1]))         # erst Hülle, dann Fenster
    ax.add_collection(PolyCollection([t[2] for t in teile], facecolors=[KUBATUR_FARBEN.get(t[3], '#cfd8dc') for t in teile],
                                     edgecolors='#455a64', linewidths=0.25))
    uv = np.vstack([t[2] for t in teile])
    breite = massstab if massstab is not None else None
    x0, y0 = uv.min(axis=0)
    x1, y1 = (uv.max(axis=0) if breite is None else (x0 + breite, y0 + breite))
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    ax.set_aspect('equal', adjustable='box', anchor=anker); ax.set_axis_off()


# Icon-Bereich je Feld (x, y, Breite, Höhe als Anteil des Feldes); flache, breite Kubaturen erhalten mehr Breite
ICON_FELD = (0.55, 0.60, 0.43, 0.38)
ICON_FELD_GEOMETRIE = {'NiWo_1G': (0.24, 0.58, 0.74, 0.40), 'NiWo_2G': (0.40, 0.58, 0.58, 0.40)}


def abbildung_hwb_gesamt(vergleich, skala='log', y_max=None, kubaturen=None, icon_feld=None,
                         zusatz=None, label='Model median', zusatz_label='Comparison median'):
    """Ein Feld je Geometrie: Modell-Median mit 5.–95. Perzentil für Baualtersklassen I–VI
    und WD1–WD3, NGRP- und TABULA-Werte für I–VI, OIB-RL-6-Bänder (Sanierung 14er–20er, Neubau 8er–13er) über WD1–WD3.

    skala='log' (Standard): logarithmische Achse 1–700 kWh/m²a. skala='linear': lineare Achse ab 0, Obergrenze
    `y_max` oder das auf 50 aufgerundete Maximum aus 95. Perzentil, NGRP und TABULA-Obergrenze.

    kubaturen: optional das Ergebnis von `lade_kubaturen`; dann steht in jedem Feld ein kleines
    isometrisches Icon der Geometrie, standardmäßig oben rechts (`icon_feld`: ein Tupel x, y, Breite, Höhe als Anteil
    des Feldes für alle Geometrien oder ein Wörterbuch je Geometrie; Standard ICON_FELD mit ICON_FELD_GEOMETRIE; je Icon eigener
    Maßstab, nicht maßstäblich zueinander). Fehlt eine Geometrie in der OBJ-Datei, bricht die Funktion ab.
    Das Icon darf keine Datenpunkte verdecken; sonst bricht die Funktion ab.

    zusatz: optional eine zweite Vergleichstabelle derselben Form (z. B. anderer Datensatz); ihr Median wird
    gestrichelt mit offenen Markern eingezeichnet (ohne Perzentilband). label und zusatz_label benennen beide
    Mediane in der Legende. Ohne zusatz bleibt die Abbildung unverändert."""
    if icon_feld is None:
        icon_feld = {**{g: ICON_FELD for g in GEOMETRIEN}, **ICON_FELD_GEOMETRIE}
    elif not isinstance(icon_feld, dict):
        icon_feld = {g: tuple(icon_feld) for g in GEOMETRIEN}
    if kubaturen is not None:
        fehlend = sorted(set(vergleich.reset_index()['preset_recorded_geometry']) - set(kubaturen))
        if fehlend:
            raise KeyError(f'Kubaturen fehlen für: {fehlend}')
    if skala not in ('log', 'linear'):
        raise ValueError("skala muss 'log' oder 'linear' sein.")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    v = vergleich.reset_index()
    kl = list(HWB_PERIODEN) + [x[0] for x in HUELLEN_WD.values()]
    lab = [HWB_PERIODEN[k] for k in HWB_PERIODEN] + [x[1] for x in HUELLEN_WD.values()]
    x = np.arange(len(kl))
    geo = [g for g in GEOMETRIEN if g in set(v['preset_recorded_geometry'])]
    nz = int(np.ceil(len(geo) / 5))
    fig, axs = plt.subplots(nz, 5, figsize=(7.2, 2.35 * nz + 0.5), sharey=True, sharex=True, constrained_layout=True)
    axs = np.atleast_1d(axs).ravel()
    x_wd = (len(HWB_PERIODEN) - 0.4, len(kl) - 0.6)
    for a, g in zip(axs, geo):
        vg = v[v['preset_recorded_geometry'] == g].set_index('klasse').reindex(kl)
        r = vg.dropna(subset=['oib_san20']).iloc[0] if vg['oib_san20'].notna().any() else None
        if r is not None:
            a.fill_between(x_wd, r['oib_san14'], r['oib_san20'], color='#c36532', alpha=0.18, lw=0)
            a.fill_between(x_wd, r['oib_neu8'], r['oib_neu13'], color='#6b8e5a', alpha=0.25, lw=0)
            a.hlines(r['oib_neu9'], *x_wd, color='#6b8e5a', lw=0.7, ls='--')
        a.axvline(len(HWB_PERIODEN) - 0.5, color='#bbbbbb', lw=0.6)
        a.fill_between(x, vg['modell_p05'], vg['modell_p95'], color='#405d77', alpha=0.15, lw=0)
        a.plot(x, vg['modell_median'], marker='o', ms=2.5, lw=1.1, color='#405d77')
        if zusatz is not None:
            zg = zusatz.reset_index()
            zg = zg[zg['preset_recorded_geometry'] == g].set_index('klasse').reindex(kl)
            a.plot(x, zg['modell_median'], marker='o', ms=2.5, lw=0.9, ls='--', mfc='white', color=VERGLEICH_FARBE)
        if 'ngrp' in vg and vg['ngrp'].notna().any():
            a.plot(x, vg['ngrp'], ls='none', marker='D', ms=3, mfc='white', mec='black')
        if 'tabula' in vg and vg['tabula'].notna().any():
            a.vlines(x + 0.2, vg['tabula_min'], vg['tabula_max'], color='#7a7a7a', lw=0.8)
            a.plot(x + 0.2, vg['tabula'], ls='none', marker='s', ms=2.5, color='#7a7a7a')
        if skala == 'log':
            a.set_yscale('log')
        a.set_title(g, fontsize=8, loc='left')
        if kubaturen is not None:
            ia = a.inset_axes(icon_feld[g], zorder=3)
            zeichne_kubatur(ia, kubaturen[g])
        a.set_xticks(x)
        a.set_xticklabels(lab, rotation=90, fontsize=6)
        a.tick_params(axis='y', labelsize=6.5)
        a.spines[['top', 'right']].set_visible(False)
    for a in axs[len(geo):]:
        a.set_visible(False)
    for a in axs[::5]:
        a.set_ylabel('Heating demand (kWh/m² GFA·a)', fontsize=7)
    if skala == 'log':
        axs[0].set_ylim(1, 700)
    else:
        if y_max is None:
            werte = pd.concat([pd.to_numeric(v[c], errors='coerce') for c in ('modell_p95', 'ngrp', 'tabula_max') if c in v]
                              + ([pd.to_numeric(zusatz.reset_index()['modell_median'], errors='coerce')] if zusatz is not None else []))
            y_max = 50 * np.ceil(1.02 * float(werte.max()) / 50)
        axs[0].set_ylim(0, y_max)
    griff = [Line2D([], [], color='#405d77', marker='o', ms=3, lw=1.1, label=f'{label} (5th–95th pct.)')]
    if zusatz is not None:
        griff.append(Line2D([], [], color=VERGLEICH_FARBE, marker='o', ms=3, lw=0.9, ls='--', mfc='white', label=zusatz_label))
    griff += [
             Line2D([], [], ls='none', marker='D', ms=3.5, mfc='white', mec='black', label='NGRP default'),
             Line2D([], [], color='#7a7a7a', marker='s', ms=3, lw=0.8, label='TABULA (range)'),
             Patch(color='#c36532', alpha=0.3, label='OIB RL 6 renovation (14–20 line)'),
             Patch(color='#6b8e5a', alpha=0.4, label='OIB RL 6 new build (8–13 line)'),
             Line2D([], [], color='#6b8e5a', ls='--', lw=0.7, label='OIB RL 6 new build 9 line')]
    fig.legend(handles=griff, loc='outside lower center', ncol=3, fontsize=6.5, frameon=False)
    if kubaturen is not None:
        _pruefe_icon_frei(fig, axs[:len(geo)], v, geo, kl, icon_feld)
        if zusatz is not None:
            _pruefe_icon_frei(fig, axs[:len(geo)], zusatz.reset_index()[['preset_recorded_geometry', 'klasse', 'modell_median']],
                              geo, kl, icon_feld)
    return fig


def _pruefe_icon_frei(fig, axs, v, geo, kl, icon_feld):
    """Bricht ab, wenn ein Datenwert (Median, Perzentile, NGRP, TABULA) im Icon-Bereich eines Feldes liegt."""
    fig.canvas.draw()
    spalten = [c for c in ('modell_median', 'modell_p05', 'modell_p95', 'ngrp', 'tabula', 'tabula_min', 'tabula_max') if c in v]
    for a, g in zip(axs, geo):
        x0, y0, b, h = icon_feld[g]
        vg = v[v['preset_recorded_geometry'] == g].set_index('klasse').reindex(kl)
        for c in spalten:
            dx = 0.2 if c.startswith('tabula') else 0.0
            for i, w in enumerate(pd.to_numeric(vg[c], errors='coerce')):
                if np.isnan(w):
                    continue
                fx, fy = a.transAxes.inverted().transform(a.transData.transform((i + dx, w)))
                if x0 <= fx <= x0 + b and y0 <= fy <= y0 + h:
                    raise ValueError(f'Icon verdeckt Daten in {g}: {c} bei Klasse {kl[i]} ({w:.1f})')


# ---------------------------------------------------------------- Kapitel 3.2: Jahresbilanzen und Zielerreichung
BILANZ_SPALTEN = ERGEBNIS_SPALTEN + ['PEI_saldo_project']
BILANZ_KATEGORIEN = ['beide', 'nur Strom', 'nur Primärenergie', 'keines']
BILANZ_KATEGORIEN_EN = {'beide': 'Both criteria', 'nur Strom': 'Electricity only',
                        'nur Primärenergie': 'Primary energy only', 'keines': 'Neither'}
BILANZ_FARBEN = {'beide': '#405d77', 'nur Strom': '#e9be4e', 'nur Primärenergie': '#c36532', 'keines': '#bdbdbd'}
# Faktoren, die einen Gebäudetyp eindeutig festlegen (Hülle als Preset, nicht als Gruppe)
TYP_FAKTOREN = ['preset_recorded_geometry', 'preset_recorded_hulls', 'versorgung', 'PV_roof_share',
                'preset_recorded_flexibility_system', 'weather_name', 'preset_recorded_building_mass']


def bilanzdaten(df):
    """Ergänzt `ergebnisdaten` um die beiden Jahressalden (Abschnitt 2.4 des Papers) und die Zielkategorie.

    `strom_saldo` = PV_total − (EUI_el_total − EUIev_el) in kWh/m² NFA·a, `pe_saldo` = PEI_saldo_project in
    kWh Primärenergie/m² NFA·a. Ein Kriterium gilt als erfüllt, wenn der ungerundete Saldo strikt größer null ist.
    """
    if 'PEI_saldo_project' not in df:
        raise KeyError('Spalte PEI_saldo_project fehlt')
    d = ergebnisdaten(df)
    d['strom_saldo'] = d['PV_total'] - d['el_demand']
    d['pe_saldo'] = pd.to_numeric(d['PEI_saldo_project'], errors='coerce')
    if d[['strom_saldo', 'pe_saldo']].isna().any().any():
        raise ValueError('fehlende Salden')
    d['strom_positiv'] = d['strom_saldo'] > 0
    d['pe_positiv'] = d['pe_saldo'] > 0
    k = np.select([d['strom_positiv'] & d['pe_positiv'], d['strom_positiv'], d['pe_positiv']],
                  BILANZ_KATEGORIEN[:3], BILANZ_KATEGORIEN[3])
    d['bilanz'] = pd.Categorical(k, categories=BILANZ_KATEGORIEN, ordered=True)
    return d


def bilanz_kategorien(d, gruppen=('huelle', 'versorgung', 'PV_roof_share', 'preset_recorded_geometry',
                                  'preset_recorded_flexibility_system', 'weather_name',
                                  'preset_recorded_building_mass')):
    """Lange Tabelle je Gruppierung × Ausprägung: Anzahl und Anteil der vier Zielkategorien, Anteil je Kriterium
    und Median beider Salden. Gleichgewichtung aller Gebäudetypen (keine Bestandsgewichtung)."""
    zeilen = []
    teile = [('gesamt', pd.Series('alle', index=d.index))] + [(g, d[g].astype(str)) for g in gruppen]
    for gname, schl in teile:
        for aus, x in d.groupby(schl, sort=False):
            z = {'gruppierung': gname, 'auspraegung': aus, 'n': len(x)}
            n = x['bilanz'].value_counts().reindex(BILANZ_KATEGORIEN, fill_value=0)
            for k in BILANZ_KATEGORIEN:
                z[f'n_{k}'] = int(n[k])
            for k in BILANZ_KATEGORIEN:
                z[f'anteil_{k}'] = n[k] / len(x)
            z['anteil_strom_positiv'] = x['strom_positiv'].mean()
            z['anteil_pe_positiv'] = x['pe_positiv'].mean()
            for s in ('strom_saldo', 'pe_saldo'):
                z[f'{s}_median'] = x[s].median()
                z[f'{s}_p05'] = x[s].quantile(.05)
                z[f'{s}_p95'] = x[s].quantile(.95)
            zeilen.append(z)
    return pd.DataFrame(zeilen).set_index(['gruppierung', 'auspraegung'])


def abbildung_bilanzen(d, x_grenze=(-300, 225), y_grenze=(-700, 350)):
    """Streudiagramm Stromsaldo gegen Primärenergiesaldo je Gebäudetyp, ein Feld je PV-Belegung, Farbe nach
    Zielkategorie; Nulllinien trennen die vier Kategorien. Werte außerhalb der Grenzen werden am Rand gezeigt."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    stufen = sorted(d['PV_roof_share'].unique())
    fig, axs = plt.subplots(1, len(stufen), figsize=(7.2, 2.6), sharex=True, sharey=True, constrained_layout=True)
    axs = np.atleast_1d(axs)
    for a, s in zip(axs, stufen):
        ds = d[d['PV_roof_share'] == s]
        for k in BILANZ_KATEGORIEN:
            dk = ds[ds['bilanz'] == k]
            a.scatter(dk['strom_saldo'].clip(*x_grenze), dk['pe_saldo'].clip(*y_grenze), s=1.5, lw=0, alpha=0.5,
                      color=BILANZ_FARBEN[k], rasterized=True)
        a.axhline(0, color='black', lw=0.6)
        a.axvline(0, color='black', lw=0.6)
        a.set_title(f'PV {s:.0%} roof (n = {len(ds):,})', fontsize=8, loc='left')
        a.set_xlabel('Electricity balance\n(kWh/m² NFA·a)', fontsize=7)
        a.tick_params(labelsize=6.5)
        a.spines[['top', 'right']].set_visible(False)
    axs[0].set_ylabel('Primary energy balance\n(kWh PE/m² NFA·a)', fontsize=7)
    axs[0].set_xlim(*x_grenze)
    axs[0].set_ylim(*y_grenze)
    griff = [Line2D([], [], ls='none', marker='o', ms=4, color=BILANZ_FARBEN[k], label=BILANZ_KATEGORIEN_EN[k])
             for k in BILANZ_KATEGORIEN]
    fig.legend(handles=griff, loc='outside lower center', ncol=4, fontsize=6.5, frameon=False)
    return fig


# ---------------------------------------------------------------- Kapitel 3.3: Einflussgrößen (gepaarte Vergleiche)
def _wechsel(d, faktor, von, nach):
    """Paart Gebäudetypen, die sich nur in `faktor` (von → nach) unterscheiden; alle übrigen TYP_FAKTOREN gleich."""
    rest = [f for f in TYP_FAKTOREN if f != faktor]
    sp = rest + ['strom_saldo', 'pe_saldo', 'strom_positiv', 'pe_positiv']
    a = d.loc[d[faktor].isin(np.atleast_1d(von)), sp + [faktor]]
    b = d.loc[d[faktor] == nach, sp]
    p = a.merge(b, on=rest, suffixes=('_a', '_b'), validate='many_to_one')
    return p


VERGLEICHE = [
    # (Gruppe, Bezeichnung, Faktor, von, nach)
    ('Envelope', 'Unrefurbished → 10 cm', 'preset_recorded_hulls', 'unsaniert', 'WD1 (1/3, 10cm)'),
    ('Envelope', '10 cm → 20 cm', 'preset_recorded_hulls', 'WD1 (1/3, 10cm)', 'WD2 (2/3, 20cm)'),
    ('Envelope', '20 cm → 30 cm', 'preset_recorded_hulls', 'WD2 (2/3, 20cm)', 'WD3 (3/3, 30cm)'),
    ('Heat supply', 'Natural gas → air-to-water HP', 'versorgung', 'Erdgas', 'WP_Luft'),
    ('Heat supply', 'Natural gas → GSHP', 'versorgung', 'Erdgas', 'WP_Sole'),
    ('Heat supply', 'Natural gas → groundwater HP', 'versorgung', 'Erdgas', 'WP_Wasser'),
    ('Heat supply', 'Natural gas → DH renewable', 'versorgung', 'Erdgas', 'FW_erneuerbar'),
    ('Heat supply', 'Natural gas → DH Vienna mix', 'versorgung', 'Erdgas', 'FW_Wien'),
    ('Heat supply', 'Natural gas → biomass', 'versorgung', 'Erdgas', 'Biomasse'),
    ('Heat supply', 'Air-to-water HP → GSHP', 'versorgung', 'WP_Luft', 'WP_Sole'),
    ('PV', 'PV 0 → 30 %', 'PV_roof_share', 0.0, 0.3),
    ('PV', 'PV 30 → 70 %', 'PV_roof_share', 0.3, 0.7),
    ('PV', 'PV 70 → 90 %', 'PV_roof_share', 0.7, 0.9),
    ('Operation', 'Reference → flexible operation', 'preset_recorded_flexibility_system', 'Keine Flexibilität',
     'PV + Signal'),
    ('Thermal mass', 'Light → heavy', 'preset_recorded_building_mass', 'leicht (60 Wh/m²K)', 'schwer (204 Wh/m²K)'),
    ('Climate', 'Innsbruck → Vienna', 'weather_name', 'Innsbruck 2020', 'Wien 2020'),
]


def gepaarte_effekte(d, vergleiche=VERGLEICHE):
    """Je Parameterwechsel: Anzahl Paare, Median und 5.–95. Perzentil der Saldoänderung (nach − von) und Anteil der
    Paare, die ein Kriterium neu erreichen oder verlieren. 'unsaniert' steht für alle sechs unsanierten Hüllen."""
    unsaniert = sorted(d.loc[d['huelle'] == 'unsaniert', 'preset_recorded_hulls'].unique())
    zeilen = []
    for gruppe, name, f, von, nach in vergleiche:
        p = _wechsel(d, f, unsaniert if von == 'unsaniert' else von, nach)
        if p.empty:
            raise ValueError(f'keine Paare für {name}')
        z = {'gruppe': gruppe, 'wechsel': name, 'faktor': f, 'n_paare': len(p)}
        for s, kr in (('strom_saldo', 'strom_positiv'), ('pe_saldo', 'pe_positiv')):
            dx = p[f'{s}_b'] - p[f'{s}_a']
            z[f'delta_{s}_median'] = dx.median()
            z[f'delta_{s}_p05'] = dx.quantile(.05)
            z[f'delta_{s}_p95'] = dx.quantile(.95)
            z[f'anteil_{kr}_gewonnen'] = (~p[f'{kr}_a'] & p[f'{kr}_b']).mean()
            z[f'anteil_{kr}_verloren'] = (p[f'{kr}_a'] & ~p[f'{kr}_b']).mean()
        zeilen.append(z)
    return pd.DataFrame(zeilen).set_index(['gruppe', 'wechsel'])


def pv_mindestbelegung(d):
    """Je Gebäudetyp ohne PV-Faktor (alle übrigen TYP_FAKTOREN): kleinste PV-Belegung, ab der das Kriterium
    erfüllt ist, getrennt für Strom und Primärenergie; NaN = auch mit der höchsten Belegung nicht erreicht.
    Zusätzlich `monoton`: das Kriterium bleibt ab der Mindestbelegung bei allen höheren Belegungen erfüllt."""
    rest = [f for f in TYP_FAKTOREN if f != 'PV_roof_share']
    out = {}
    for kr in ('strom_positiv', 'pe_positiv'):
        w = d.pivot_table(index=rest, columns='PV_roof_share', values=kr, aggfunc='first', observed=True)
        w = w.astype(bool)
        stufen = list(w.columns)
        erste = w.idxmax(axis=1).where(w.any(axis=1))
        # monoton: ab erster erfüllter Stufe alle höheren erfüllt
        mono = pd.Series(True, index=w.index)
        for i, s in enumerate(stufen):
            ab = erste <= s
            mono &= ~(ab & ~w[s])
        out[f'pv_min_{kr}'] = erste
        out[f'monoton_{kr}'] = mono
    m = pd.DataFrame(out).reset_index()
    m.insert(2, 'huelle', huellengruppe(m['preset_recorded_hulls']))
    return m


def pv_mindestbelegung_tabelle(m, gruppe):
    """Anteil der Gebäudetypen (ohne PV-Faktor) je Mindestbelegung und Kriterium, gruppiert nach `gruppe`."""
    zeilen = []
    for kr, lab in (('strom_positiv', 'Strom'), ('pe_positiv', 'Primärenergie')):
        s = m[f'pv_min_{kr}'].map(lambda v: 'nicht erreicht' if pd.isna(v) else f'{v:.0%}')
        t = pd.crosstab(m[gruppe].astype(str), s, normalize='index')
        t.insert(0, 'kriterium', lab)
        zeilen.append(t)
    t = pd.concat(zeilen).reset_index().set_index(['kriterium', gruppe])
    spalten = [c for c in ['0%', '30%', '70%', '90%', 'nicht erreicht'] if c in t]
    return t.reindex(columns=spalten).fillna(0.0)


def anteil_matrix(d, zeilen, spalten, kriterium='beide'):
    """Anteil der Gebäudetypen, die das Kriterium erfüllen ('beide', 'strom_positiv' oder 'pe_positiv'),
    als Matrix zeilen × spalten."""
    y = (d['bilanz'] == 'beide') if kriterium == 'beide' else d[kriterium]
    return y.groupby([d[zeilen].astype(str), d[spalten].astype(str)], observed=True).mean().unstack()


def anteil_matrizen(d):
    """Lange Tabelle der Heatmap-Werte von `abbildung_einflussgroessen`: Anteil der Gebäudetypen mit positivem
    Strom- bzw. Primärenergiesaldo (und beiden) je Geometrie × PV-Belegung und je Versorgung × Hülle."""
    teile = []
    for zeilen, spalten in (('preset_recorded_geometry', 'PV_roof_share'), ('versorgung', 'huelle')):
        for kr in ('strom_positiv', 'pe_positiv', 'beide'):
            m = anteil_matrix(d, zeilen, spalten, kr).stack().rename('anteil').reset_index()
            m.columns = ['zeile', 'spalte', 'anteil']
            m.insert(0, 'kriterium', kr)
            m.insert(0, 'matrix', f'{zeilen} × {spalten}')
            teile.append(m)
    return pd.concat(teile, ignore_index=True).set_index(['matrix', 'kriterium', 'zeile', 'spalte'])


def abbildung_einflussgroessen(d):
    """Gepaarte Heatmaps (Strom- und Primärenergiekriterium): Anteil der Gebäudetypen mit positivem Jahressaldo
    (a/b) je Geometrie × PV-Belegung, (c/d) je Versorgung × Hülle."""
    import matplotlib.pyplot as plt
    geo = [g for g in GEOMETRIEN if g in set(d['preset_recorded_geometry'])]
    pv = [str(s) for s in sorted(d['PV_roof_share'].unique())]
    vs = d.groupby('versorgung')['strom_saldo'].median().sort_values(ascending=False).index.tolist()
    hu = [h for h in HUELLEN_GRUPPEN if h in set(d['huelle'].astype(str))]
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 6.4), constrained_layout=True,
                            gridspec_kw={'width_ratios': [1, 1]})
    felder = [(0, 'strom_positiv', 'Electricity balance > 0'), (1, 'pe_positiv', 'Primary energy balance > 0')]
    for j, kr, titel in felder:
        m1 = anteil_matrix(d, 'preset_recorded_geometry', 'PV_roof_share', kr).reindex(index=geo, columns=pv)
        m2 = anteil_matrix(d, 'versorgung', 'huelle', kr).reindex(index=vs, columns=hu)
        for i, (m, xl, yl) in enumerate([(m1, [f'{float(s):.0%}' for s in pv], geo),
                                         (m2, [{'unsaniert': 'Unrefurb.'}.get(h, h) for h in hu],
                                          [VERSORGUNG_EN.get(v, v) for v in vs])]):
            a = axs[i, j]
            im = a.imshow(m.values * 100, cmap='Blues', vmin=0, vmax=100, aspect='auto')
            for (r, c), v in np.ndenumerate(m.values * 100):
                a.text(c, r, f'{v:.0f}', ha='center', va='center', fontsize=6,
                       color='white' if v > 60 else 'black')
            a.set_xticks(range(len(xl)))
            a.set_xticklabels(xl, fontsize=6.5)
            a.set_yticks(range(len(yl)))
            a.set_yticklabels(yl, fontsize=6.5)
            a.set_xlabel('PV roof coverage' if i == 0 else 'Envelope', fontsize=7)
            a.set_title(f'({"abcd"[2 * i + j]}) {titel}', fontsize=8, loc='left')
    cb = fig.colorbar(im, ax=axs, shrink=0.5, location='right')
    cb.set_label('Configurations meeting the criterion (%)', fontsize=7)
    cb.ax.tick_params(labelsize=6.5)
    return fig


# ---------------------------------------------------------------- Vergleich zweier Simulationstabellen
# Paarung über scenario_name. Die Variationsfaktoren müssen in beiden Tabellen je Gebäudetyp identisch sein;
# Unterschiede sind nur in Presets und Parametern erlaubt, die nicht zu den Faktoren gehören (z. B. Solltemperaturen,
# Nutzerstrom, Warmwasser). Farbe des Vergleichsdatensatzes in allen Abbildungen:
VERGLEICH_FARBE = '#8a5a9e'
VERGLEICH_SCHLUESSEL = ['preset_recorded_geometry', 'preset_recorded_hulls', 'preset_recorded_heating_system',
                        'PV_roof_share', 'preset_recorded_flexibility_system', 'weather_name',
                        'preset_recorded_building_mass']
VERGLEICH_PARAMETER = ['Tsetheat_min', 'Tsetcool_max', 'NFA_to_GFA_ratio']   # zusätzlich alle preset_recorded_*
VERGLEICH_KENNWERTE = {'UED_heating': 'Heizwärmebedarf', 'UED_cooling': 'Kühlbedarf', 'UED_dhw': 'Warmwasserwärmebedarf',
                       'UED_plugloads': 'Nutzerstrom (Geräte)', 'UED_lighting': 'Beleuchtung',
                       'UED_auxiliary': 'Hilfsenergie', 'el_demand': 'Strombedarf ohne E-Mobilität',
                       'PV_total': 'PV-Ertrag', 'PEI_saldo_project': 'Primärenergiesaldo'}
VERGLEICH_GRUPPEN = ('huelle', 'versorgung', 'preset_recorded_geometry', 'preset_recorded_flexibility_system',
                     'weather_name')


def _als_text(s):
    """Vergleichbare Textform: fehlende Werte einheitlich '–', Zahlen auf 6 Nachkommastellen gerundet."""
    if pd.api.types.is_numeric_dtype(s):
        s = s.round(6)
    return s.astype(object).where(s.notna(), '–').astype(str)


def datensatz_kennung(pfad):
    """Kurzname aus dem Dateinamen: `scenarios_v7.parquet` → 'v7'."""
    stamm = Path(pfad).stem
    return stamm.split('scenarios_', 1)[1] if stamm.startswith('scenarios_') else stamm


def name_vergleich(basis, a, b):
    """Exportname einer Vergleichsdatei: `<basis>_<A>_<B>`, z. B. `heating_demand_plausibility_v5_v7`."""
    return f'{basis}_{a}_{b}'


VERGLEICH_ERWARTET = ['Tsetheat_min', 'Tsetcool_max', 'preset_recorded_plugloads', 'preset_recorded_renovation']


def unerwartete_unterschiede(vgl_param, erwartet=VERGLEICH_ERWARTET):
    """Parameter, die abweichen, aber nicht in `erwartet` stehen (Hinweis, kein sperrender Fehler).

    Standard: Unterschiede V5 → V7 nur in Solltemperaturen und Nutzerprofil (Nutzerstrom, Warmwasser);
    `preset_recorded_renovation` trägt in V5 das Nutzerprofil-Preset `Neubau` und gehört daher dazu."""
    t = vgl_param[(vgl_param['abweichend'] > 0) & ~vgl_param['parameter'].isin(list(erwartet))]
    return t[['parameter', 'abweichend', 'wechsel']].reset_index(drop=True)


def lade_vergleichsdaten(pfad):
    """Liest Faktoren, Parameter und Kennwerte einer Simulationstabelle für den Vergleich (nur lesen)."""
    vorhanden = parquet_spalten(pfad)
    presets = [c for c in vorhanden if c.startswith('preset_recorded_')]
    spalten = ERGEBNIS_SPALTEN + presets + VERGLEICH_PARAMETER + list(VERGLEICH_KENNWERTE)
    return lade_parquet(pfad, [c for c in spalten if c != 'el_demand'])


def vergleich_paaren(da, db, a='A', b='B'):
    """Paart zwei Simulationstabellen über scenario_name.

    Rückgabe: DataFrame mit Spalten-MultiIndex (datensatz, spalte), Index scenario_name, Reihenfolge wie `da`.
    Sperrende Fehler: doppelte oder ungleiche Szenarionamen; abweichende Variationsfaktoren (VERGLEICH_SCHLUESSEL).
    """
    for n, d in ((a, da), (b, db)):
        if d['scenario_name'].duplicated().any():
            raise ValueError(f'{n}: doppelte scenario_name')
    na, nb = set(da['scenario_name']), set(db['scenario_name'])
    if na != nb:
        raise ValueError(f'Szenarionamen ungleich: nur {a} {len(na - nb)}, nur {b} {len(nb - na)}')
    xa = ergebnisdaten(da).set_index('scenario_name')
    xb = ergebnisdaten(db).set_index('scenario_name').reindex(xa.index)
    abw = {c: int((_als_text(xa[c]) != _als_text(xb[c])).sum()) for c in VERGLEICH_SCHLUESSEL}
    abw = {c: n for c, n in abw.items() if n}
    if abw:
        raise ValueError(f'Variationsfaktoren weichen ab (Gebäudetypen je Faktor): {abw}')
    p = pd.concat({a: xa, b: xb}, axis=1)
    p.attrs['datensaetze'] = (a, b)
    return p


def _vergleich_namen(p):
    """Namen (A, B) eines Ergebnisses von `vergleich_paaren`."""
    if 'datensaetze' not in p.attrs:
        raise ValueError('Kein Ergebnis von vergleich_paaren (attrs[\'datensaetze\'] fehlt)')
    return p.attrs['datensaetze']


def vergleich_parameter(p, max_wechsel=4):
    """Gemeinsamkeiten und Unterschiede der Presets und Parameter: je Spalte Anzahl abweichender Gebäudetypen,
    Ausprägungen in A und B und die häufigsten Wechsel A → B."""
    a, b = _vergleich_namen(p)
    spalten = [c for c in p[a].columns if c in p[b].columns
               and (c.startswith('preset_recorded_') or c in VERGLEICH_PARAMETER)]
    zeilen = []
    for c in spalten:
        sa, sb = _als_text(p[(a, c)]), _als_text(p[(b, c)])
        diff = sa != sb
        w = (sa[diff] + ' → ' + sb[diff]).value_counts()
        zeilen.append({'parameter': c, 'faktor': c in VERGLEICH_SCHLUESSEL, 'abweichend': int(diff.sum()),
                       'anteil_abweichend': float(diff.mean()),
                       f'auspraegungen_{a}': '; '.join(f'{k} ({v})' for k, v in sa.value_counts().head(6).items()),
                       f'auspraegungen_{b}': '; '.join(f'{k} ({v})' for k, v in sb.value_counts().head(6).items()),
                       'wechsel': '; '.join(f'{k} ({v})' for k, v in w.head(max_wechsel).items())})
    t = pd.DataFrame(zeilen).sort_values(['abweichend', 'parameter'], ascending=[False, True])
    t.insert(0, 'datensatz', f'{a}_{b}')
    return t.reset_index(drop=True)


def vergleich_kennwerte(p, kennwerte=tuple(VERGLEICH_KENNWERTE), gruppen=VERGLEICH_GRUPPEN):
    """Kennwerte je Datensatz und gepaarte Differenz B − A (kWh/m² NFA·a) gesamt und je Gruppe:
    Mediane beider Datensätze, Median, 5. und 95. Perzentil der Differenz, Anteil der Gebäudetypen mit Zunahme."""
    a, b = _vergleich_namen(p)
    zeilen = []
    for k in [k for k in kennwerte if (a, k) in p and (b, k) in p]:
        ya, yb = pd.to_numeric(p[(a, k)], errors='coerce'), pd.to_numeric(p[(b, k)], errors='coerce')
        dz = yb - ya
        teile = [('gesamt', pd.Series('alle', index=p.index))] + [(g, p[(a, g)].astype(str)) for g in gruppen if (a, g) in p]
        for gname, schl in teile:
            for aus, idx in schl.groupby(schl, sort=False).groups.items():
                x = dz.loc[idx].dropna()
                zeilen.append({'kennwert': k, 'gruppierung': gname, 'auspraegung': aus, 'n': len(x),
                               f'median_{a}': ya.loc[idx].median(), f'median_{b}': yb.loc[idx].median(),
                               'delta_median': x.median(), 'delta_p05': x.quantile(.05), 'delta_p95': x.quantile(.95),
                               'anteil_zunahme': float((x > 1e-6).mean()) if len(x) else np.nan,
                               'anteil_gleich': float((x.abs() <= 1e-6).mean()) if len(x) else np.nan})
    t = pd.DataFrame(zeilen)
    t.insert(0, 'datensatz', f'{a}_{b}')
    t.insert(2, 'einheit', 'kWh/m² NFA·a')
    return t


def hwb_vergleich_datensaetze(ga, gb, a='A', b='B'):
    """HWB-Tabellen (`hwb_vergleich_gesamt`) zweier Datensätze nebeneinander: Mediane, Differenz und
    Verhältnisse zu NGRP, TABULA und den OIB-Linien. Gleiche Zeilen (Geometrie × Klasse) sind Pflicht."""
    if not ga.index.equals(gb.index):
        raise ValueError('HWB-Tabellen haben unterschiedliche Zeilen (Geometrie × Klasse)')
    t = ga[['periode', 'modell_median', 'modell_p05', 'modell_p95']].rename(
        columns=lambda c: f'{c}_{a}' if c != 'periode' else c)
    for c in ['modell_median', 'modell_p05', 'modell_p95']:
        t[f'{c}_{b}'] = gb[c]
    t['delta_median'] = t[f'modell_median_{b}'] - t[f'modell_median_{a}']
    for ref in ['ngrp', 'tabula'] + list(OIB_SPALTEN.values()):
        if ref in ga:
            t[ref] = ga[ref]
            t[f'verhaeltnis_{ref}_{a}'] = t[f'modell_median_{a}'] / ga[ref]
            t[f'verhaeltnis_{ref}_{b}'] = t[f'modell_median_{b}'] / ga[ref]
    t.insert(0, 'datensatz', f'{a}_{b}')
    return t


def abbildung_kennwerte_vergleich(p):
    """Vergleich zu Figure 24.1 a (a) und (b) in kWh/m² NFA·a: (a) Heizwärmebedarf je Geometrie und Hülle,
    (b) Strombedarf ohne E-Mobilität je Versorgung. Datensatz A offene Marker, B gefüllte Marker; Linien = 5.–95. Perzentil."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    a, b = _vergleich_namen(p)
    da, db = p[a], p[b]
    farben = {'unsaniert': '#7a7a7a', '10 cm': '#c36532', '20 cm': '#e9be4e', '30 cm': '#405d77'}
    geo = [g for g in GEOMETRIEN if g in set(da['preset_recorded_geometry'])]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.2), constrained_layout=True, gridspec_kw={'width_ratios': [1.6, 1.0]})

    def strich(a_, x, s, farbe, offen):
        a_.vlines(x, s.quantile(.05), s.quantile(.95), color=farbe, lw=0.8, alpha=0.8, ls=':' if offen else '-')
        a_.plot(x, s.median(), 'o', ms=3, color=farbe, mfc='white' if offen else farbe)

    x = np.arange(len(geo))
    for j, h in enumerate(HUELLEN_GRUPPEN):
        for k, (d, offen) in enumerate(((da, True), (db, False))):
            dh = d[d['huelle'] == h]
            for i, g in enumerate(geo):
                strich(ax[0], x[i] + (j - 1.5) * 0.2 + (k - 0.5) * 0.08,
                       dh.loc[dh['preset_recorded_geometry'] == g, 'UED_heating'], farben[h], offen)
    ax[0].set_ylabel('Space heating demand (kWh/m² NFA·a)')
    ax[0].set_title('(a) Heating demand by envelope', fontsize=8.5, loc='left')
    ax[0].set_xticks(x)
    ax[0].set_xticklabels(geo, rotation=90, fontsize=6.5)
    vs = db.groupby('versorgung')['el_demand'].median().sort_values().index.tolist()
    for i, v in enumerate(vs):
        strich(ax[1], i - 0.12, da.loc[da['versorgung'] == v, 'el_demand'], '#405d77', True)
        strich(ax[1], i + 0.12, db.loc[db['versorgung'] == v, 'el_demand'], '#405d77', False)
    ax[1].set_xticks(range(len(vs)))
    ax[1].set_xticklabels([VERSORGUNG_EN.get(v, v) for v in vs], rotation=90, fontsize=6.5)
    ax[1].set_ylabel('Electricity demand (kWh/m² NFA·a)')
    ax[1].set_title('(b) Electricity by heat supply', fontsize=8.5, loc='left')
    for a_ in ax:
        a_.tick_params(axis='y', labelsize=7)
        a_.yaxis.label.set_size(7.5)
        a_.set_ylim(bottom=0)
        a_.spines[['top', 'right']].set_visible(False)
    griff = [Line2D([], [], ls='none', marker='o', ms=3.5, color='#555555', mfc='white', label=a.upper()),
             Line2D([], [], ls='none', marker='o', ms=3.5, color='#555555', label=b.upper())]
    griff += [Line2D([], [], ls='none', marker='s', ms=4, color=farben[h], label={'unsaniert': 'Unrefurbished'}.get(h, h))
              for h in HUELLEN_GRUPPEN]
    fig.legend(handles=griff, loc='outside lower center', ncol=6, fontsize=6.5, frameon=False)
    return fig


# ---------------------------------------------------------------- Export
def repo_wurzel(start):
    """Sucht den Repository-Ordner, der publications/ped-building-stock enthält."""
    start = Path(start).resolve()
    for p in [start, *start.parents]:
        if (p / 'publications' / 'ped-building-stock').is_dir():
            return p
    raise FileNotFoundError('publications/ped-building-stock nicht gefunden')


def exportiere(ziel, fig=None, tabelle=None, name='simulation_weather_pv', ersetzen=False):
    """Schreibt Abbildung (PNG/SVG) nach ziel/figures und Tabelle (CSV) nach ziel/tables."""
    ziel = Path(ziel)
    dateien = []
    if fig is not None:
        for endung in ('png', 'svg'):
            dateien.append(ziel / 'figures' / f'{name}.{endung}')
    if tabelle is not None:
        dateien.append(ziel / 'tables' / f'{name}_summary.csv')
    vorhanden = [d for d in dateien if d.exists()]
    if vorhanden and not ersetzen:
        raise FileExistsError(f'Dateien vorhanden (ERSETZEN=False): {[d.name for d in vorhanden]}')
    for d in dateien:
        d.parent.mkdir(parents=True, exist_ok=True)
        if d.suffix in ('.png', '.svg'):
            fig.savefig(d, dpi=300, bbox_inches='tight', facecolor='white')
        else:
            tabelle.to_csv(d, encoding='utf-8', float_format='%.3f')
    return dateien
