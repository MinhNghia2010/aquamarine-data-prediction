"""Train from two local Excel files. No exported model is needed for training."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from workbook import SENSORS, TARGETS, align, holdout, load_book


def coordinates(path):
    data = pd.read_excel(path, usecols=['maHieu', 'X', 'Y']).dropna(subset=['maHieu'])
    number = data.maHieu.astype(str).str.strip().str.extract(r'(?i)^NB(\d+)$', expand=False)
    if number.isna().any():
        raise ValueError('Invalid station ID')
    data['station'] = number.map(lambda n: f'NB{int(n):02d}')
    if data.station.duplicated().any() or not np.isfinite(data[['X','Y']].to_numpy(float)).all():
        raise ValueError('Duplicate station or missing coordinate')
    return data[['station','X','Y']].sort_values('station')


def prepare(df, coords):
    result = df.dropna(subset=TARGETS).merge(coords, how='left', on='station',
                                             validate='many_to_one', sort=False)
    if result[['X','Y']].isna().any().any():
        raise ValueError('Some complete records do not have coordinates')
    phase = np.pi / 2 * (result.quarter - 1)
    result['quarter_sin'] = np.sin(phase)
    result['quarter_cos'] = np.cos(phase)
    return result


def review(data, exported):
    # Empirical affine diagnostic only. Not a CRS transformation.
    points = data[['station','X','Y']].drop_duplicates().merge(
        exported[['station','latitude','longitude']].drop_duplicates(),
        on='station', validate='one_to_one').sort_values('station').reset_index(drop=True)
    if len(points) != data.station.nunique():
        raise ValueError('Station mismatch')
    x = np.c_[points.X, points.Y, np.ones(len(points))]
    y = points[['latitude','longitude']].to_numpy() * [110800,104000]
    keep = np.ones(len(x), dtype=bool)
    for threshold in [20000,3000,300,500]:
        if keep.sum() < 3:
            raise ValueError('Too few consistent stations for affine fit')
        estimate = x @ np.linalg.lstsq(x[keep], y[keep], rcond=None)[0]
        dist = np.linalg.norm(estimate[:,None] - y[None,:], axis=2)
        keep = dist.diagonal() < threshold
    points['approx_residual_m'] = dist.diagonal()
    points['nearest_v4_id'] = points.station.to_numpy()[dist.argmin(axis=1)]
    points['nearest_residual_m'] = dist.min(axis=1)
    return points


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('book')
    parser.add_argument('stations')
    parser.add_argument('--audit-model', help='V4 JSON for optional retrospective checks')
    args = parser.parse_args()
    df, flags = load_book(args.book)
    frame = prepare(df, coordinates(args.stations))
    print('Rows, stations:', len(frame), frame.station.nunique())
    print('DO corrections inherited from V4:', flags)
    fields = SENSORS + ['X','Y','year','quarter_sin','quarter_cos']
    scores = holdout(frame, fields)
    print('Median R2:', scores.R2.median())
    dest = Path('outputs')
    dest.mkdir(exist_ok=True)
    scores.to_csv(dest / 'xy_metrics.csv', index=False)
    if args.audit_model:
        audit = review(frame, align(df, args.audit_model))
        audit.to_csv(dest / 'station_check.csv', index=False)
        suspects = audit[audit.approx_residual_m >= 500]
        print('Check IDs:', ', '.join(suspects.station))
        print('Nearest V4 candidates:', ', '.join(suspects.nearest_v4_id))
