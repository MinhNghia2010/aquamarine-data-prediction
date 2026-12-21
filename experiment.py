"""Group-held-out experiment on synthetic or privately supplied V4 data."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from predict import FEATURES


def dataset(path=None):
    if path:
        m = json.loads(Path(path).read_text(encoding='utf-8'))
        if m['featureColumns'] != FEATURES or m['featureWeights'] != [1]*8:
            raise ValueError('Expected the eight unit-weight V4 features')
        # Undo affine scaling only. Previous median replacements are irreversible.
        X = np.array(m['trainingX'])*m['scalerScale'] + m['scalerMean']
        y = pd.DataFrame(m['trainingY'], columns=m['targetColumns'])
    else:
        rng = np.random.default_rng(42)
        site = np.repeat(np.arange(25), 16)
        n = len(site)
        angle = np.arange(n) % 4 * np.pi/2
        temp = 25 + 4*np.sin(angle) + rng.normal(size=n)
        ph = rng.normal(8, .2, n)
        tss = rng.gamma(2, 4, n)
        X = np.column_stack([ph, temp, tss, 20+site*.02, 106+site*.03,
                             2021+np.arange(n)%16//4, np.sin(angle), np.cos(angle)])
        y = pd.DataFrame({'DO': 7-.12*(temp-25)+rng.normal(0,.2,n),
                          'Độ mặn': 25+site*.2+rng.normal(0,.6,n)})
        for i in range(19):
            y[f'sim_{i+1}'] = ph + .01*i*tss + rng.normal(0,.1,n)
        X[::17,0] = np.nan
    X = pd.DataFrame(X, columns=FEATURES)
    valid = y.notna().all(axis=1)
    return X.loc[valid].reset_index(drop=True), y.loc[valid].reset_index(drop=True)


def evaluate(X, y, groups=None):
    if groups is None:
        groups = X.groupby(['latitude', 'longitude']).ngroup()
    splitter = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42)
    train, test = next(splitter.split(X, y, groups))
    assert set(groups.iloc[train]).isdisjoint(groups.iloc[test])
    estimators = {'Median': DummyRegressor(strategy='median'),
                  'Linear': LinearRegression(),
                  'Forest': RandomForestRegressor(n_estimators=80, random_state=42),
                  'KNN-3': KNeighborsRegressor(n_neighbors=3, weights='distance')}
    scores, predictions = [], {}
    for name, estimator in estimators.items():
        pipe = make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), estimator)
        pipe.fit(X.iloc[train], y.iloc[train])
        pred = pipe.predict(X.iloc[test])
        predictions[name] = pred
        error = pred - y.iloc[test].to_numpy()
        r2 = r2_score(y.iloc[test], pred, multioutput='raw_values', force_finite=False)
        r2[y.iloc[test].nunique().to_numpy() <= 1] = np.nan
        scores.append(pd.DataFrame(dict(model=name, target=y.columns,
            MAE=np.abs(error).mean(axis=0), RMSE=np.sqrt((error**2).mean(axis=0)),
            R2=r2)))
    return pd.concat(scores, ignore_index=True), y.iloc[test], predictions


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--model')
    args = parser.parse_args()
    X, y = dataset(args.model)
    results, truth, _ = evaluate(X, y)
    print('V4 export' if args.model else 'Synthetic demo', len(X), 'test:', len(truth))
    print(results.groupby('model').R2.median())
    dest = Path('outputs') / ('v4' if args.model else 'demo')
    dest.mkdir(exist_ok=True, parents=True)
    results.to_csv(dest / 'metrics.csv', index=False)
