"""Szenariotabelle und Batchlauf für die Gebäudesektor-Szenarien.

Die Tabelle erzeugt Laufzeitprofile, AP6.3-Eingaben und Rekonstruktionspaare.
Der bestehende Szenariokern, die Priorableitung und die Flächenstromanalyse
bleiben die einzigen Rechenwege.
"""
from pathlib import Path
import copy
from datetime import datetime
import hashlib
import io
import json
import math
import re
import shutil
import uuid

import numpy as np
import pandas as pd

import distribution_to_json as dto
import flaechenstroeme as fs
import gebaeudesektor as gs
import massnahmen as ms
import prioren as pr
import szenarienvergleich as sv


_FIX = [
    'ID', 'Jahr', 'Statistikjahr', 'Basis', 'Basis_NGF_m2', 'Ziel_NGF_m2',
    'Neubau_Eingabeart', 'Neubau_Wert', 'Abriss_Eingabeart', 'Abriss_Wert',
    'Prior_Datei', 'Wechselgewicht', 'Beschreibung',
]
_ZIELE = (
    ['Qualitaet_' + x for x in dto.QUAL]
    + ['Versorgung_WP_gesamt']
    + ['Versorgung_' + x for x in dto.ENERGY[4:]]
    + ['PV_' + x for x in dto.PVS]
)
SPALTEN = _FIX + _ZIELE
_ARTEN = {'Rate_pct_pro_Jahr', 'Periodenflaeche_m2'}


class SzenariolaufFehler(ValueError):
    """Ungültige Szenariotabelle oder nicht reproduzierbarer Batchcache."""


def _sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def _rel(root, path):
    return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()


def _num(value, label, required=False, minimum=None):
    if value is None or pd.isna(value) or (isinstance(value, str) and not value.strip()):
        if required:
            raise SzenariolaufFehler(f'{label}: Wert fehlt.')
        return None
    if isinstance(value, (bool, np.bool_)):
        raise SzenariolaufFehler(f'{label}: boolesche Werte sind nicht zulässig.')
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise SzenariolaufFehler(f'{label}: kein Zahlenwert ({value!r}).') from None
    if not math.isfinite(number) or (minimum is not None and number < minimum):
        raise SzenariolaufFehler(f'{label}: ungültiger Zahlenwert ({value!r}).')
    return number


def _integer(value, label, required=True):
    number = _num(value, label, required=required, minimum=1 if required else None)
    if number is None:
        return None
    if not number.is_integer():
        raise SzenariolaufFehler(f'{label}: ganzzahliges Jahr erwartet.')
    return int(number)


def _targets(row):
    result = {}
    for sheet, cats, prefix in [
        ('Qualitaet', dto.QUAL, 'Qualitaet_'),
        ('Versorgung', ['WP_gesamt'] + dto.ENERGY[4:], 'Versorgung_'),
        ('PV', dto.PVS, 'PV_'),
    ]:
        values = {cat: _num(row[prefix + cat], f'{sheet}/{cat}', required=True, minimum=0)
                  for cat in cats}
        if any(value > 1 for value in values.values()) or not math.isclose(
                math.fsum(values.values()), 1.0, rel_tol=0, abs_tol=1e-9):
            raise SzenariolaufFehler(
                f'{sheet}: Ziele müssen Anteile von 0 bis 1 sein und zusammen 1 ergeben.')
        for category, value in values.items():
            row[prefix + category] = value
        result[sheet] = values
    return result


def _lies_szenariotabelle(projekt=None, datei=None):
    """Liest gültige Zeilen und meldet Validierungsfehler mit Excel-Zeilennummern."""
    projekt = gs.lade_projekt(projekt)
    path = Path(datei) if datei is not None else projekt['konfiguration'].get(
        'szenario_tabelle', Path(projekt['root']) / 'config' / 'szenarien.xlsx')
    if not path.is_absolute():
        path = Path(projekt['root']) / path
    if not path.is_file():
        raise FileNotFoundError(f'Szenariotabelle fehlt: {path}')
    frame = pd.read_excel(path, sheet_name='Szenarien', dtype=object).dropna(how='all')
    frame.columns = [str(column).strip() for column in frame.columns]
    required = set(SPALTEN) - {'Basis_NGF_m2'}
    missing, extra = required - set(frame.columns), set(frame.columns) - set(SPALTEN)
    if missing or extra:
        raise SzenariolaufFehler(
            f'Szenarientabelle: fehlende Spalten {sorted(missing)}, unbekannte Spalten {sorted(extra)}.')
    if 'Basis_NGF_m2' not in frame.columns:
        frame['Basis_NGF_m2'] = None
    rows = []
    errors = []
    seen = set()
    for index, source in frame.iterrows():
        row = source.to_dict()
        line = index + 2
        name = row.get('ID')
        name = name.strip() if isinstance(name, str) else ''
        try:
            if not name or not re.fullmatch(r'[A-Za-z0-9_-]+', name):
                raise SzenariolaufFehler(f'Excel-Zeile {line}: ID muss ein sicherer Ordnername sein.')
            if name in seen:
                raise SzenariolaufFehler(f'Excel-Zeile {line}: ID {name!r} ist doppelt.')
            seen.add(name)
            row['ID'] = name
            row['Jahr'] = _integer(row['Jahr'], f'{name}/Jahr')
            row['Statistikjahr'] = _integer(row['Statistikjahr'], f'{name}/Statistikjahr', required=False)
            row['Basis'] = str(row['Basis']).strip() if pd.notna(row['Basis']) else ''
            if not re.fullmatch(r'[A-Za-z0-9_-]+', row['Basis']):
                raise SzenariolaufFehler(f'{name}: Basis muss eine gültige Szenario-ID sein.')
            row['Basis_NGF_m2'] = _num(row['Basis_NGF_m2'], f'{name}/Basis_NGF_m2', minimum=0)
            row['Ziel_NGF_m2'] = _num(row['Ziel_NGF_m2'], f'{name}/Ziel_NGF_m2', True, 1)
            if row['Jahr'] <= (row['Statistikjahr'] or 0):
                raise SzenariolaufFehler(f'{name}: Jahr muss nach dem Statistikjahr liegen.')
            for art in ('Neubau', 'Abriss'):
                mode = row[art + '_Eingabeart']
                value = row[art + '_Wert']
                has_mode = pd.notna(mode) and str(mode).strip()
                number = _num(value, f'{name}/{art}_Wert', required=has_mode, minimum=0)
                if number is not None and not has_mode:
                    raise SzenariolaufFehler(f'{name}/{art}: Eingabeart fehlt.')
                if has_mode and str(mode).strip() not in _ARTEN:
                    raise SzenariolaufFehler(
                        f'{name}/{art}: Eingabeart muss eine von {sorted(_ARTEN)} sein.')
                row[art + '_Eingabeart'] = str(mode).strip() if has_mode else None
                row[art + '_Wert'] = number
            weight = _num(row['Wechselgewicht'], f'{name}/Wechselgewicht', minimum=0)
            if weight is not None and weight > 1:
                raise SzenariolaufFehler(f'{name}/Wechselgewicht: muss in (0, 1] liegen.')
            row['Wechselgewicht'] = weight if weight is not None else pr.WECHSELGEWICHT
            prior = row['Prior_Datei']
            row['Prior_Datei'] = str(prior).strip() if pd.notna(prior) and str(prior).strip() else None
            row['Beschreibung'] = str(row['Beschreibung']).strip() if pd.notna(row['Beschreibung']) else ''
            row['Ziele'] = _targets(row)
            row['_excel_zeile'] = line
            rows.append(row)
        except Exception as exc:
            errors.append({
                'ID': name, 'Excel_Zeile': line,
                'Hinweis': f'{type(exc).__name__}: {exc}',
            })
    return rows, errors


def lies_szenariotabelle(projekt=None, datei=None):
    """Liest und validiert config/szenarien.xlsx (Blatt ``Szenarien``)."""
    rows, errors = _lies_szenariotabelle(projekt, datei)
    if errors:
        raise SzenariolaufFehler(errors[0]['Hinweis'])
    return rows


def _ziele_frame(sheet, goals):
    keys, values, _ = dto._sheet_specs()[sheet]
    target = goals[sheet]
    has_wp = sheet == 'Versorgung'
    columns = keys + values + (['WP_gesamt'] if has_wp else []) + ['Pruefsumme']
    row = {key: ('ZIEL' if i == 0 else 'GLOBAL') for i, key in enumerate(keys)}
    for value in values:
        row[value] = None
    if sheet == 'Versorgung':
        for value in dto.ENERGY[4:]:
            row[value] = target[value]
        row['WP_gesamt'] = target['WP_gesamt']
    else:
        row.update(target)
    row['Pruefsumme'] = 1.0
    return pd.DataFrame([row], columns=columns)


def _write_prior_input(row, path, root):
    source_path = None
    if row['Prior_Datei']:
        source_path = Path(row['Prior_Datei'])
        if not source_path.is_absolute():
            source_path = root / source_path
        if not source_path.is_file():
            raise FileNotFoundError(f'{row["ID"]}: Prior-Datei fehlt: {source_path}')
        if not source_path.resolve().is_relative_to(root.resolve()):
            raise SzenariolaufFehler(f'{row["ID"]}: Prior-Datei muss im Projektordner liegen.')
    frames = {}
    specs = dto._sheet_specs()
    for sheet, (keys, values, _) in specs.items():
        if source_path is not None:
            with pd.ExcelFile(source_path, engine='openpyxl') as book:
                frame = (pd.read_excel(book, sheet_name=sheet, dtype=object)
                         if sheet in book.sheet_names else pd.DataFrame(columns=keys + values))
        else:
            frame = pd.DataFrame(columns=keys + values)
        allowed = keys + values + ['Pruefsumme'] + (['WP_gesamt'] if sheet == 'Versorgung' else [])
        extra = set(frame.columns) - set(allowed)
        missing = set(keys + values) - set(frame.columns)
        if extra or missing:
            raise SzenariolaufFehler(
                f'{row["ID"]}/{sheet}: Prior-Datei hat unbekannte Spalten {sorted(extra)} '
                f'oder fehlende Spalten {sorted(missing)}.')
        frame = frame.dropna(how='all').copy()
        if sheet in ('Qualitaet', 'Versorgung', 'PV') and len(frame):
            target_key = keys[0]
            frame = frame.loc[~frame[target_key].astype(str).str.strip().str.upper().eq('ZIEL')]
        frames[sheet] = frame.reindex(columns=allowed)
    for sheet in ('Qualitaet', 'Versorgung', 'PV'):
        target = _ziele_frame(sheet, row['Ziele'])
        frames[sheet] = (target if frames[sheet].empty else
                         pd.concat([frames[sheet], target], ignore_index=True))
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        for sheet in specs:
            frames[sheet].to_excel(writer, sheet_name=sheet, index=False)
    pr._deterministisch(path)
    pr.lies_eingabe(path)


def _inventory_basis(be):
    payload = {
        key: be[key].where(pd.notna(be[key]), None).to_dict(orient='records')
        for key in ('Parameter', 'Freigaben')
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def _write_inventory(row, path, source, rek_id):
    sheets = pd.read_excel(source, sheet_name=None)
    connections = sheets['Verbindungen'].dropna(how='all').copy()
    if 'Verbindung_ID' not in connections:
        raise SzenariolaufFehler('Bestandsentwicklung.xlsx: Spalte Verbindung_ID fehlt.')
    connections = connections.loc[connections.Verbindung_ID.astype(str).str.strip().ne(rek_id)]
    supplied = {}
    for art in ('Neubau', 'Abriss'):
        mode, value = row[art + '_Eingabeart'], row[art + '_Wert']
        if mode is not None:
            supplied[art] = (mode, value)
    if len(supplied) == 1:
        other = 'Abriss' if 'Neubau' in supplied else 'Neubau'
        supplied[other] = ('Bilanzrest', np.nan)
    records = []
    for art, (mode, value) in supplied.items():
        records.append({
            'Verbindung_ID': rek_id, 'Szenario_A': row['Basis'], 'Szenario_B': row['ID'],
            'Groesse': art, 'Eingabeart': mode, 'Wert': value,
            'Einheit': '%' if mode == 'Rate_pct_pro_Jahr' else 'm2',
            'Quelle': 'config/szenarien.xlsx', 'Bemerkung': '',
        })
    if records:
        connections = pd.concat([connections, pd.DataFrame(records)], ignore_index=True)
    sheets['Verbindungen'] = connections
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
    pr._deterministisch(path)


def _read_reconstruction_file(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def _pair_for(row, registry, rules_path, root):
    pairs = registry['rekonstruktionen']
    found = [(name, item) for name, item in pairs.items()
             if item.get('szenario_a') == row['Basis'] and item.get('szenario_b') == row['ID']]
    if len(found) > 1:
        raise SzenariolaufFehler(f'{row["ID"]}: mehrere Rekonstruktionspaare für dieselbe Basis.')
    if found:
        name, item = found[0]
        rules = item.get('regeln') or _rel(root, rules_path)
    else:
        name = row['Basis'] + '__' + row['ID']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', name):
            raise SzenariolaufFehler(f'{row["ID"]}: ungültige Rekonstruktions-ID {name!r}.')
        if name in pairs:
            raise SzenariolaufFehler(f'Rekonstruktions-ID {name!r} ist bereits anderweitig belegt.')
        rules = _rel(root, rules_path)
        item = {}
    pairs[name] = {
        **item, 'beschreibung': row['Beschreibung'] or f'{row["Basis"]} → {row["ID"]}',
        'szenario_a': row['Basis'], 'szenario_b': row['ID'], 'regeln': rules,
        'flussdatei': None,
    }
    return name, rules


def _atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('.' + path.name + '.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    tmp.replace(path)


def _order(rows):
    by_id = {row['ID']: row for row in rows}
    ordered, pending = [], dict(by_id)
    while pending:
        ready = [key for key, row in pending.items()
                 if row['Basis'] not in pending or row['Basis'] in {r['ID'] for r in ordered}]
        if not ready:
            raise SzenariolaufFehler('Zyklus in den Basis-Verweisen der ausgewählten Szenarien.')
        for key in ready:
            ordered.append(pending.pop(key))
    return ordered


def _pruefe_neue_id(name, registry):
    if name in registry:
        raise SzenariolaufFehler(
            f'{name}: ID ist bereits im Szenarioregister vergeben; vorhandene Zustände werden nicht ersetzt.')


def _basis_ngf(row, actual):
    supplied = row['Basis_NGF_m2']
    warning = ''
    if supplied is not None and not math.isclose(supplied, actual, rel_tol=0, abs_tol=1e-6):
        warning = (
            f'Basis_NGF_m2 {supplied:,.0f} m² weicht von gespeicherter '
            f'Basis {actual:,.0f} m² ab; gespeicherter Wert wird verwendet.')
    row['Basis_NGF_m2'] = actual
    return warning


def _run_output_path(cache_root):
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    return Path(cache_root) / '_laeufe' / f'{stamp}_{uuid.uuid4().hex[:8]}'


def _expected_id(eingabe):
    identity = {
        'eingabe': eingabe['fingerprint'],
        'kern_sha256': gs._sha(Path(gs.__file__)),
        'kalibrierung_sha256': gs._sha(Path(dto.__file__)),
    }
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()


def _run_project(project, registry_path, recon_path, inventory_path):
    result = copy.copy(project)
    result['konfiguration'] = dict(project['konfiguration'])
    result['konfiguration'].update({
        'szenarien': Path(registry_path), 'rekonstruktionen': Path(recon_path),
        'bestandsentwicklung': Path(inventory_path),
    })
    return result


def _cached_state(name, expected, project, energy):
    folder = Path(project['ergebnisse']['szenarien']) / name
    if not folder.exists():
        return None
    saved = gs.lade_gespeichertes_szenario(name, project)
    if saved.get('zustand_id') != expected:
        return None
    if energy and saved.get('energiestatus') != 'Ausgeführt':
        return None
    state = {'name': name, 'jahr': saved['jahr'], 'zustand_id': saved['zustand_id'],
             'verteilung': saved['df'], 'gespeichert': saved}
    return state


def _write_batch_outputs(path, rows, comparison=None, rates=None, replace=False, run_hash=None):
    path = Path(path)
    overview = pd.DataFrame(rows)
    frames = {'Szenarienstatus.csv': overview}
    for name, frame in (rates or {}).items():
        frames[f'{name}_Massnahmenraten.csv'] = frame
    if comparison is not None:
        for key, filename in [
            ('kennwerte', 'Kennwerte_Alle_Szenarien.csv'),
            ('vergleichbarkeit', 'Vergleichbarkeit.csv'),
            ('referenzvergleich', 'Referenzvergleich.csv'),
        ]:
            frames[filename] = comparison[key]
    contents = {}
    for filename, frame in frames.items():
        buffer = io.BytesIO()
        frame.to_csv(buffer, sep=';', index=False, encoding='utf-8-sig')
        contents[filename] = buffer.getvalue()
    if path.exists():
        if not path.is_dir():
            raise FileExistsError(f'Batchausgabe ist kein Ordner: {path}')
        log_path = path / 'Batchprotokoll.json'
        if log_path.is_file():
            try:
                log = json.loads(log_path.read_text(encoding='utf-8'))
            except json.JSONDecodeError:
                if not replace:
                    raise FileExistsError(f'Batchprotokoll ist ungültig: {log_path}')
            else:
                expected_names = set(contents)
                recorded = log.get('ausgaben', {})
                valid = set(recorded) == expected_names
                for name, content in contents.items():
                    file = path / name
                    valid &= file.is_file() and file.read_bytes() == content
                    valid &= recorded.get(name) == hashlib.sha256(content).hexdigest()
                if valid:
                    return pd.read_csv(path / 'Szenarienstatus.csv', sep=';', encoding='utf-8-sig')
        if not replace:
            raise FileExistsError(
                f'{path} enthält andere oder veränderte Batchausgaben; zum Ersetzen ERSETZEN=True setzen.')

    path.parent.mkdir(parents=True, exist_ok=True)
    stage = path.with_name(f'.{path.name}_arbeit_{uuid.uuid4().hex[:12]}')
    stage.mkdir()
    try:
        for name, content in contents.items():
            (stage / name).write_bytes(content)
        outputs = list(contents)
        clean_rows = overview.astype(object).where(pd.notna(overview), None).to_dict(orient='records')
        log = {
            'szenarien': clean_rows,
            'ausgaben': {name: hashlib.sha256(contents[name]).hexdigest() for name in outputs},
        }
        if run_hash is not None:
            log['run_hash'] = run_hash
        (stage / 'Batchprotokoll.json').write_text(
            json.dumps(log, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
        gs.veroeffentliche_ordner(stage, path)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return overview


def szenarienlauf(projekt=None, szenarien=None, energie=False, ersetzen=False, zeitlimit_s=None):
    """Führt die gewählten Tabellenzeilen einzeln aus und speichert Status sowie Gesamtvergleich."""
    project = gs.lade_projekt(projekt)
    all_rows, table_errors = _lies_szenariotabelle(project)
    requested_names = None if szenarien is None else list(szenarien)
    selected = all_rows if requested_names is None else [
        row for row in all_rows if row['ID'] in set(requested_names)]
    selected_errors = table_errors if requested_names is None else [
        error for error in table_errors if error['ID'] in set(requested_names)]
    if requested_names is not None:
        known = {row['ID'] for row in all_rows} | {error['ID'] for error in table_errors if error['ID']}
        unknown = set(requested_names) - known
        if unknown:
            raise KeyError(f'Nicht in config/szenarien.xlsx registriert: {sorted(unknown)}')
        if len(set(requested_names)) != len(requested_names):
            raise SzenariolaufFehler('Szenarioauswahl enthält Duplikate.')
    if not selected and not selected_errors:
        raise SzenariolaufFehler('Keine Szenarien ausgewählt.')
    selected = _order(selected)
    results = [{
        'Szenario_ID': error['ID'] or f'Zeile_{error["Excel_Zeile"]}',
        'Excel_Zeile': error['Excel_Zeile'], 'Status': 'FEHLER',
        'Priorenstatus': '', 'Zustand_ID': '', 'Erreichbarkeit': '',
        'Rekonstruktion': '', 'Rekonstruktionsstatus': '',
        'Defizit_max_m2': np.nan, 'Randfehler_max_m2': np.nan,
        'Hinweis': error['Hinweis'],
    } for error in selected_errors]
    root = Path(project['root'])
    cache_root = Path(project['ergebnisse']['szenarienlauf']) if 'szenarienlauf' in project['ergebnisse'] \
        else root / 'results' / 'szenarienlaeufe'
    cache_root.mkdir(parents=True, exist_ok=True)
    runtime = cache_root / '_runtime'
    runtime.mkdir(parents=True, exist_ok=True)

    original_registry = gs.lade_szenarioregister(project)
    generated_registry = copy.deepcopy(original_registry)
    recon_path = Path(project['konfiguration']['rekonstruktionen'])
    generated_recon = _read_reconstruction_file(recon_path)
    inventory_source = Path(project['konfiguration']['bestandsentwicklung'])
    inventory_sheets = pd.read_excel(inventory_source, sheet_name=None)
    if not {'Parameter', 'Verbindungen', 'Freigaben'} <= set(inventory_sheets):
        raise SzenariolaufFehler('Bestandsentwicklung.xlsx braucht Parameter, Verbindungen und Freigaben.')
    rules_path = Path(project['konfiguration']['uebergaenge'])
    prepared = {}
    setup_errors = {}
    base_cache = {}
    for row in selected:
        name = row['ID']
        try:
            _pruefe_neue_id(name, original_registry['szenarien'])
            if row['Basis'] not in base_cache:
                base_cache[row['Basis']] = pr.lade_basis(row['Basis'], project)
            basis = base_cache[row['Basis']]
            ngf_warning = _basis_ngf(row, basis['ngf'])
            if row['Jahr'] <= basis['jahr']:
                raise SzenariolaufFehler(f'{name}: Jahr muss nach dem Basisjahr {basis["jahr"]} liegen.')
            if row['Ziel_NGF_m2'] <= 0:
                raise SzenariolaufFehler(f'{name}: Ziel_NGF_m2 muss positiv sein.')
            if row['Statistikjahr'] is None:
                base_profile = original_registry['szenarien'].get(row['Basis'], {})
                row['Statistikjahr'] = int(base_profile.get('statistikjahr', basis['jahr']))
            rek_id, rule_ref = _pair_for(row, generated_recon, rules_path, root)
            chosen_rules = root / rule_ref
            prior_path = None
            if row['Prior_Datei']:
                prior_path = Path(row['Prior_Datei'])
                if not prior_path.is_absolute():
                    prior_path = root / prior_path
                if not prior_path.is_file():
                    raise FileNotFoundError(f'{name}: ungültige Prior-Datei {prior_path}')
                if not prior_path.resolve().is_relative_to(root.resolve()):
                    raise SzenariolaufFehler(f'{name}: Prior-Datei muss im Projektordner liegen.')
            prior_hash = _sha(prior_path) if prior_path else None
            source_digest = _inventory_basis(inventory_sheets)
            row_payload = {key: row[key] for key in SPALTEN}
            row_digest = hashlib.sha256(json.dumps({
                'row': row_payload, 'prior_sha256': prior_hash, 'basis_zustand_id': basis['zustand_id'],
                'basis_verteilung_sha256': basis['sha256'], 'regel_sha256': _sha(chosen_rules),
                'bestandsparameter_freigaben_sha256': source_digest,
            }, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:20]
            scenario_cache = cache_root / '_cache' / name / row_digest
            input_path = scenario_cache / 'prior_eingabe.xlsx'
            inventory_path = scenario_cache / 'Bestandsentwicklung.xlsx'
            manifest_path = scenario_cache / 'cache.json'
            if manifest_path.exists():
                manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
                if manifest.get('row_hash') != row_digest:
                    raise SzenariolaufFehler(f'{name}: Cache-Metadaten passen nicht zur Tabellenzeile.')
                for file, field in ((input_path, 'prior_input_sha256'),
                                    (inventory_path, 'bestandsentwicklung_sha256')):
                    if not file.is_file() or _sha(file) != manifest.get(field):
                        raise SzenariolaufFehler(f'{name}: generierter Cache wurde verändert: {file.name}')
            else:
                if input_path.exists() or inventory_path.exists():
                    raise SzenariolaufFehler(f'{name}: unvollständiger Cache ohne cache.json.')
                _write_prior_input(row, input_path, root)
                _write_inventory(row, inventory_path, inventory_source, rek_id)
                _atomic_json(manifest_path, {
                    'row_hash': row_digest, 'prior_input_sha256': _sha(input_path),
                    'bestandsentwicklung_sha256': _sha(inventory_path),
                })
            profile = {
                'beschreibung': row['Beschreibung'], 'typ': 'Zukunftszustand',
                'jahr': row['Jahr'], 'statistikjahr': row['Statistikjahr'],
                'verteilungen': _rel(root, scenario_cache / 'abgeleitet.xlsx'),
                'ziel_ngf_m2': row['Ziel_NGF_m2'],
                'prioren': {'eingabe': _rel(root, input_path), 'basis': row['Basis'],
                            'rekonstruktion': rek_id},
            }
            profile['prioren']['wechselgewicht'] = row['Wechselgewicht']
            generated_registry['szenarien'][name] = profile
            prepared[name] = {
                'row': row, 'rek_id': rek_id, 'inventory': inventory_path,
                'profile': profile, 'row_hash': row_digest, 'ngf_warning': ngf_warning,
            }
        except Exception as exc:
            setup_errors[name] = f'{type(exc).__name__}: {exc}'
    registry_path = runtime / 'szenarien.json'
    generated_recon_path = runtime / 'rekonstruktionen.json'
    _atomic_json(registry_path, generated_registry)
    _atomic_json(generated_recon_path, generated_recon)

    comparisons = []
    rates_by_scenario = {}
    for row in selected:
        name = row['ID']
        status = {
            'Szenario_ID': name, 'Excel_Zeile': row['_excel_zeile'],
            'Status': 'FEHLER', 'Priorenstatus': '',
            'Zustand_ID': '', 'Erreichbarkeit': '', 'Rekonstruktion': '',
            'Rekonstruktionsstatus': '', 'Defizit_max_m2': np.nan,
            'Randfehler_max_m2': np.nan, 'Hinweis': '',
        }
        if name in setup_errors:
            status['Hinweis'] = setup_errors[name]
            results.append(status)
            continue
        setup = prepared[name]
        row = setup['row']
        scenario_project = _run_project(project, registry_path, generated_recon_path, setup['inventory'])
        try:
            prior_status = pr.status(name, scenario_project)
            if prior_status['status'] != pr.AKTUELL:
                _, _, derived = pr.ableiten(name, scenario_project)
                prior_status = pr.status(name, scenario_project)
                if prior_status['status'] != pr.AKTUELL:
                    raise SzenariolaufFehler(
                        'Priorableitung nicht aktuell: ' + '; '.join(prior_status['gruende']))
            status['Priorenstatus'] = prior_status['status']
            eingabe = gs.lade_szenario(name, scenario_project)
            expected_id = _expected_id(eingabe)
            state = _cached_state(name, expected_id, scenario_project, energie)
            saved = state is not None
            if not saved:
                state = gs.erstelle_zustand(eingabe)
                reach, _ = pr.erreichbarkeit(state, scenario_project)
                state['erreichbarkeit'] = reach
                evaluation = gs.analysiere_zustand(state, eingabe, energie=energie)
                gs.speichere_szenario(
                    state, evaluation, eingabe, ersetzen=ersetzen,
                    ergebnisordner=project['ergebnisse']['szenarien'])
                status['Status'] = 'BERECHNET'
            else:
                reach, _ = pr.erreichbarkeit(state, scenario_project)
                state['erreichbarkeit'] = reach
                status['Status'] = 'GELADEN'
            status['Zustand_ID'] = state['zustand_id']
            if len(reach):
                status['Erreichbarkeit'] = '; '.join(
                    f'{item.Rekonstruktion}: {item.Status}' for item in reach.itertuples())
                status['Defizit_max_m2'] = pd.to_numeric(
                    reach.get('Defizit_max_m2', pd.Series(dtype=float)), errors='coerce').max()
            comparison_base = row['Basis']
            if comparison_base not in comparisons:
                comparisons.append(comparison_base)
            if name not in comparisons:
                comparisons.append(name)

            recon = fs.analysiere_rekonstruktion(
                setup['rek_id'], scenario_project, modus='VorhandeneFluesse',
                rekonstruieren=False, exportieren=False)
            if recon['status'] in (fs.NICHT_AUSGEFUEHRT, fs.EINGABEN_UNGUELTIG):
                recon = fs.analysiere_rekonstruktion(
                    setup['rek_id'], scenario_project, modus='Rekonstruktion',
                    rekonstruieren=True, exportieren=True, ersetzen=ersetzen,
                    zeitlimit_s=zeitlimit_s)
            status['Rekonstruktion'] = setup['rek_id']
            status['Rekonstruktionsstatus'] = recon['status']
            status['Hinweis'] = recon.get('meldung') or recon.get('statusbedeutung', '')
            if recon['status'] == fs.MACHBAR:
                rates = ms.massnahmenraten(
                    recon, ms.lade_definition(scenario_project))
                rates_by_scenario[name] = rates
            if recon.get('diagnose') is not None and len(recon['diagnose']):
                diag = recon['diagnose']
                if 'Defizit_m2' in diag:
                    status['Defizit_max_m2'] = pd.to_numeric(diag.Defizit_m2, errors='coerce').max()
                if 'Max_Randfehler_m2' in diag:
                    status['Randfehler_max_m2'] = pd.to_numeric(
                        diag.Max_Randfehler_m2, errors='coerce').max()
                if not recon.get('meldung') and 'Meldung' in diag:
                    meldungen = diag.Meldung.dropna().astype(str).unique().tolist()
                    if meldungen:
                        status['Hinweis'] = '; '.join(meldungen[:3])
                    if pd.notna(status['Randfehler_max_m2']):
                        status['Hinweis'] += (
                            f' Max. Randsummenfehler {status["Randfehler_max_m2"]:,.6g} m² '
                            f'in {len(diag)} Blöcken.')
        except Exception as exc:
            status['Status'] = 'FEHLER'
            status['Hinweis'] = f'{type(exc).__name__}: {exc}'
        if setup['ngf_warning']:
            if status['Hinweis']:
                status['Hinweis'] += ' | '
            status['Hinweis'] += setup['ngf_warning']
        results.append(status)

    # Vergleich ist unabhängig vom Erfolg der Rekonstruktion und umfasst alle Zustände, die tatsächlich vorliegen.
    available = []
    for name in comparisons:
        try:
            gs.lade_gespeichertes_szenario(name, project)
            available.append(name)
        except (FileNotFoundError, ValueError):
            continue
    comparison_result = None
    comparison_error = ''
    if len(available) >= 2:
        try:
            comparison_result = sv.vergleiche(
                available, referenz=available[0], projekt=project,
                vergleich_id='Batch_' + hashlib.sha256(
                    '|'.join(available).encode()).hexdigest()[:12])
        except Exception as exc:
            comparison_error = f'{type(exc).__name__}: {exc}'
    if comparison_error:
        for item in results:
            if item['Hinweis']:
                item['Hinweis'] += ' | '
            item['Hinweis'] += 'Vergleich fehlgeschlagen: ' + comparison_error
    results.sort(key=lambda item: item['Excel_Zeile'])
    modules = [Path(__file__), Path(gs.__file__), Path(dto.__file__), Path(pr.__file__),
               Path(fs.__file__), Path(ms.__file__), Path(sv.__file__)]
    run_hash = hashlib.sha256(json.dumps({
        'zeilen': [
            (row['ID'], prepared[row['ID']]['row_hash'] if row['ID'] in prepared else
             hashlib.sha256(json.dumps(
                 {key: row[key] for key in SPALTEN}, sort_keys=True,
                 ensure_ascii=False, default=str).encode()).hexdigest())
            for row in selected
        ],
        'tabellenfehler': selected_errors,
        'setup_fehler': setup_errors,
        'module_sha256': {path.name: _sha(path) for path in modules},
    }, sort_keys=True).encode()).hexdigest()[:16]
    output = _run_output_path(cache_root)
    overview = _write_batch_outputs(
        output, results, comparison_result, rates_by_scenario,
        replace=ersetzen, run_hash=run_hash)
    overview.attrs['ausgabeordner'] = str(output)
    overview.attrs['vergleich_fehler'] = comparison_error
    return {'status': overview, 'vergleich': comparison_result, 'vergleich_fehler': comparison_error,
            'ausgabeordner': output}
