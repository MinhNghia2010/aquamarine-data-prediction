"""Compare saved estimates against a local model export, by column name."""
import csv
import json
from pathlib import Path
from predict import predict


def audit(root, tolerance=1e-6):
    model = json.loads((root / 'lib/model-data.json').read_text())
    keys = ['merged_' + t for t in model['targetColumns']]
    for i in range(1, 5):
        path = root / f'outputs/quan_trac_{i}/prediction_input_merged_31cols.csv'
        matches = dict.fromkeys(keys, 0)
        count = 0
        with path.open(encoding='utf-8-sig', newline='') as src:
            for row in csv.DictReader(src):
                out = predict(row, model)
                count += 1
                for key in keys:
                    matches[key] += abs(out[key] - float(row[key])) <= tolerance
        yield i, count, matches


if __name__ == '__main__':
    import sys
    for station, total, matched in audit(Path(sys.argv[1])):
        print(station, total, {k: total-v for k,v in matched.items() if v != total})
