"""Weighted multi-output KNN for a local AquaMerge V4 JSON export."""
import argparse
import csv
import json
import math
from datetime import datetime, timedelta, timezone

FEATURES = ['pH','Temp','TSS','latitude','longitude','year','quarter_sin','quarter_cos']
CONTEXT = ['deviceSerialNumber','latestReceivedDate','latitude','longitude','region']
MEASURED = ['COD','NH4','pH','Temp','TSS']


def features(row):
    stamp = datetime.fromisoformat(row['latestReceivedDate'].replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('Use a timestamp with a UTC offset')
    local = stamp.astimezone(timezone(timedelta(hours=7)))
    angle = math.pi / 2 * ((local.month - 1) // 3)
    x = [float(row[key]) for key in FEATURES[:5]]
    return x + [local.year, math.sin(angle), math.cos(angle)]


def weighted_mean(pairs):
    exact = [(d, y) for d, y in pairs if d <= 1e-12]
    chosen = exact or pairs
    weights = [1 if exact else 1 / d for d, _ in chosen]
    return [sum(w*v for w, v in zip(weights, col)) / sum(weights)
            for col in zip(*(y for _, y in chosen))]


def predict(row, model):
    if model['featureColumns'] != FEATURES or model['neighbors'] != 3:
        raise ValueError('Expected V4 feature order and K=3')
    x = features(row)
    for i, value in enumerate(x):
        if not math.isfinite(value):
            value = model['imputerMedian'][i]
        x[i] = ((value - model['scalerMean'][i]) / model['scalerScale'][i]
                * model['featureWeights'][i])
    X, Y = model['trainingX'], model['trainingY']
    targets = model['targetColumns']
    if len(X) != len(Y) or len(X) < 3 or len(set(targets)) != 21 or len(targets) != 21:
        raise ValueError('Invalid training data or target count')
    nearest = sorted(range(len(X)), key=lambda i: math.dist(x, X[i]))[:3]
    values = weighted_mean([(math.dist(x, X[i]), Y[i]) for i in nearest])
    if len(values) != 21:
        raise ValueError('Invalid target width')
    out = {key: row[key] for key in CONTEXT + MEASURED}
    for key, value in zip(targets, values):
        bounds = model['targetBounds'][key]
        out['merged_' + key] = max(bounds['min'], min(bounds['max'], value))
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model')
    parser.add_argument('--input')
    parser.add_argument('--output', default='predictions.csv')
    args = parser.parse_args()
    if not args.model and not args.input:
        demo = [(4.0035,[5.84]), (4.0265,[5.96]), (4.1067,[5.87])]
        print(f'Demo DO = {weighted_mean(demo)[0]:.2f} mg/L')
        return
    if not (args.model and args.input):
        parser.error('Provide both --model and --input')
    with open(args.model, encoding='utf-8') as f:
        model = json.load(f)
    with open(args.input, encoding='utf-8-sig', newline='') as src, open(
            args.output, 'x', encoding='utf-8', newline='') as dst:
        writer = None
        for row in csv.DictReader(src):
            result = predict(row, model)
            if writer is None:
                writer = csv.DictWriter(dst, fieldnames=list(result))
                writer.writeheader()
            writer.writerow(result)


if __name__ == '__main__':
    main()
