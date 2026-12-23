"""Run the course benchmark with authorized local AquaMerge source files."""
from pathlib import Path
import sys

from experiment import evaluate
from predict import FEATURES


def prepare(loader, folder):
    source = loader.merge_strategy
    observations = source.load_quang_ninh_monitoring()
    if observations.empty:
        raise ValueError('No monitoring rows')
    # Use explicit station keys instead of assuming the order in a weather table.
    import pandas as pd
    coords = pd.read_csv(folder / 'station_coordinates.csv', dtype={'station_id': str})
    coords = coords[['station_id', 'latitude', 'longitude']].copy()
    coords['station_id'] = coords.station_id.map(source.normalize_station_id)
    for key, bound in [('latitude', 90), ('longitude', 180)]:
        coords[key] = pd.to_numeric(coords[key], errors='raise')
        if not coords[key].between(-bound, bound).all():
            raise ValueError('Invalid ' + key)
    joined = observations.merge(coords, on='station_id', how='left', validate='many_to_one')
    if joined[['latitude', 'longitude']].isna().any().any():
        raise ValueError('Unmapped station')
    frame = loader.canonical_frame(joined, 'quang_ninh', 'Nhiệt độ', 'TSS',
                                   'station_id', 'year', 'quarter', 'latitude', 'longitude')
    targets = list(loader.TARGET_MAPPINGS)
    clean = frame.drop_duplicates().dropna(subset=targets).reset_index(drop=True)
    print('Rows before / complete unique:', len(frame), len(clean))
    if len(targets) != 21 or clean.station_id.nunique() < 5:
        raise ValueError('Check targets and station coverage')
    return clean[FEATURES], clean[targets], clean.station_id


if __name__ == '__main__':
    folder = Path(__file__).resolve().parent.parent / 'private'
    sys.path.insert(0, str(folder / 'scripts'))
    import train_optimized_merge_model as loader
    X, y, groups = prepare(loader, folder)
    scores, truth, _ = evaluate(X, y, groups)
    print('Test rows:', len(truth))
    print(scores.groupby('model').R2.median())
    dest = folder / 'results'
    dest.mkdir(exist_ok=True)
    scores.to_csv(dest / 'qn_metrics.csv', index=False)
