import csv
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from allelochemical_tppt import REQUIRED, inspect, read_updated
from structure import structure_features


def test_reference_discovery_is_not_a_label_and_invalid_occurrence_joins_remain_visible(tmp_path):
    database = tmp_path / 'source.db'
    key = structure_features('CCO')['structure_inchikey']
    with sqlite3.connect(database) as conn:
        conn.executescript('''CREATE TABLE Phytotoxins (Phytotoxin_number TEXT PRIMARY KEY,
            Phytotoxin_name TEXT, InChIKey TEXT);
            CREATE TABLE Toxic_plant_species (Plant_number TEXT PRIMARY KEY);
            CREATE TABLE Phytotoxin_toxic_plant_species_relationships
            (Phytotoxin_number TEXT, Plant_number TEXT);
            CREATE TABLE Bibliography (Abbreviation TEXT, Literature_reference TEXT);
            CREATE TABLE Toxicity_data (Test_animal TEXT);''')
        conn.execute('INSERT INTO Phytotoxins VALUES (?,?,?)', ('T1', 'fixture', 'OLD-KEY'))
        conn.execute('INSERT INTO Toxic_plant_species VALUES (?)', ('P1',))
        conn.executemany('INSERT INTO Phytotoxin_toxic_plant_species_relationships VALUES (?,?)',
                         [('T1', 'P1'), ('T2', 'P1')])
        conn.execute('INSERT INTO Bibliography VALUES (?,?)', ('A (2000)', 'Allelopathy of whole extract'))
        conn.execute('INSERT INTO Toxicity_data VALUES (?)', ('mouse',))
    rows = [{'Phytotoxin_number': 'T1', 'Phytotoxin_name': 'fixture', 'InChIKey': key,
             'MergedSMILES': 'CCO', 'References': 'A (2000)'}]
    inventory, leads, audit = inspect(database, rows, [{'full_key': key}])
    assert inventory[0]['source_key_agrees'] and inventory[0]['exact_evidence_overlap']
    assert inventory[0]['native_key_changed']
    assert leads[0]['join_status'] == 'unstructured_reference_lead'
    assert not any(k in leads[0] for k in ('evidence_tier', 'model_1_target', 'model_2_target'))
    assert audit['measured_test_organisms'] == {'mouse': 1}
    assert audit['native_broken_occurrence_joins'] == [{'Phytotoxin_number': 'T2', 'Plant_number': 'P1'}]


def test_corrected_csv_duplicate_headers_or_ids_fail_instead_of_silent_overwrite(tmp_path):
    path = tmp_path / 'source.csv'
    fields = sorted(REQUIRED)
    row = dict.fromkeys(fields, 'fixture')
    for headers, rows in ((fields + ['InChIKey'], [row]), (fields, [row, row])):
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        with pytest.raises(ValueError):
            read_updated(path)
