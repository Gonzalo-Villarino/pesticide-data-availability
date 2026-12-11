"""Descriptive sensitivity and paired transitions; no sampling inference."""
import csv
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '02_Data'
with (DATA / 'pesticide_use_grid.csv').open() as handle:
    records = list(csv.DictReader(handle))
COUNTRIES = sorted({row['Country_code'] for row in records})
CROPS = sorted({row['Crop_code'] for row in records})
PAIRS = [(country, crop) for country in COUNTRIES for crop in CROPS]
PERIODS = [(2010, 2014), (2015, 2019), (2020, 2024)]

def numeric_groups(country, crop, year):
    return {row['Pesticide_code'] for row in records
            if row['Country_code'] == country and row['Crop_code'] == crop
            and int(row['Year']) == year and row['Unit'] == 'KG' and row['Value'] != ''}

lookup = {(country, crop, year): numeric_groups(country, crop, year)
          for country, crop in PAIRS for year in range(2010, 2025)}

def available(country, crop, start, end, all_groups=False):
    return any(len(lookup[country, crop, year]) == 3 if all_groups
               else bool(lookup[country, crop, year]) for year in range(start, end + 1))

rows = []
for label, pairs, strict, trim in [
        ('Any F/H/I numeric KG', PAIRS, False, False),
        ('All F/H/I numeric KG in same year', PAIRS, True, False),
        ('Any F/H/I excluding Switzerland', [pair for pair in PAIRS if pair[0] != 'CH'], False, False),
        
        ('Any F/H/I first four years only', PAIRS, False, True)] + [(f'Leave one country out: {country}', [pair for pair in PAIRS if pair[0] != country], False, False) for country in COUNTRIES]:
    for start, end in PERIODS:
        count = sum(available(country, crop, start, end - int(trim), strict)
                    for country, crop in pairs)
        rows.append(dict(Definition=label, Period=f'{start}–{end}', Pairs_with_data=count,
                         Selected_pairs=len(pairs), Fraction=f'{count}/{len(pairs)}'))
with (DATA / 'statistical_sensitivity.csv').open('w', newline='') as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
    writer.writeheader(); writer.writerows(rows)
transitions = Counter()
for country, crop in PAIRS:
    first = available(country, crop, 2010, 2014)
    last = available(country, crop, 2020, 2024)
    label = ('Both periods' if first and last else 'First period only' if first
             else 'Last period only' if last else 'Neither period')
    transitions[label] += 1
with (DATA / 'paired_transitions.csv').open('w', newline='') as handle:
    writer = csv.DictWriter(handle, fieldnames=['Transition', 'Pairs', 'Scope'])
    writer.writeheader()
    writer.writerows(dict(Transition=label, Pairs=transitions[label],
                         Scope='2010–2014 versus 2020–2024; any numeric KG in F/H/I; 35 selected pairs')
                     for label in ['Both periods', 'First period only', 'Last period only', 'Neither period'])
assert sum(transitions.values()) == len(PAIRS)
print('Paired transitions:', dict(transitions))
print('Sensitivity:', rows)

import json
summary = {"pairs_with_data_every_period": sum(all(available(country, crop, start, end) for start, end in PERIODS) for country, crop in PAIRS), "pairs_with_data_ever": sum(any(available(country, crop, start, end) for start, end in PERIODS) for country, crop in PAIRS), "paired_transitions": dict(transitions)}
(DATA / 'statistical_checks.json').write_text(json.dumps(summary, indent=2))
