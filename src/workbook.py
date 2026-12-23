"""Validate the QN workbook and match V4 records without assuming row order."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from predict import FEATURES

TARGETS = ['DO','Độ mặn','Độ trong','Độ đục','Amoni','Phosphat','Florua',
           'Tổng xianua','Coliform','As','Hg','Pb','Cd','Cu','Zn','Cr',
           'Cr(VI)','Mn','Fe','Tổng dầu, mỡ khoáng','Tổng phenol']
SENSORS = ['pH','Temp','TSS']


def load_book(path):
    parts = []
    flags = []
    for name, frame in pd.read_excel(path, header=1, sheet_name=None).items():
        year = re.search(r'20\d\d', name)
        if not year:
            continue
        df = frame.iloc[:, :27].copy()
        df.columns = ['site','station','period'] + [' '.join(str(c).split()) for c in df.columns[3:]]
        df = df.rename(columns={'Nhiệt độ':'Temp', 'Độ muối':'Độ mặn'})
        df['quarter'] = df.period.astype(str).str.extract(r'(?i)quý\s*([1-4])', expand=False)
        df = df.dropna(subset=['station','quarter']).copy()
        df['station'] = df.station.str.strip().str.replace(r'^NB0*(\d+)$',lambda m:f'NB{int(m[1]):02d}',regex=True)
        df['year'] = df.period.str.extract(r'(20\d\d)',expand=False).fillna(year[0]).astype(int)
        df['quarter'] = df.quarter.astype(int)
        for key in SENSORS + TARGETS:
            values = df[key].astype(str).str.strip().str.replace(',','.',regex=False)
            censored = values.str.startswith('<')
            numeric = pd.to_numeric(values.str.extract(r'([-+]?\d+(?:\.\d+)?)',expand=False))
            numeric = numeric.mask(censored, numeric / 2)
            if key == 'DO':
                for idx in numeric[numeric > 20].index:
                    flags.append((name, idx+3, numeric[idx]))
                    while numeric[idx] > 20:
                        numeric.loc[idx] /= 10
            df[key] = numeric
        parts.append(df[['station','year','quarter'] + SENSORS + TARGETS])
    all_rows = pd.concat(parts, ignore_index=True)
    if all_rows.duplicated(['station','year','quarter']).any():
        raise ValueError('Duplicate station and period')
    return all_rows, flags


def align(df, path):
    m = json.loads(Path(path).read_text())
    assert m['featureColumns'] == FEATURES and m['targetColumns'] == TARGETS
    x = pd.DataFrame(np.array(m['trainingX']) / m['featureWeights'] * m['scalerScale'] + m['scalerMean'], columns=FEATURES)
    export = x.join(pd.DataFrame(m['trainingY'], columns=TARGETS))
    clean = df.dropna(subset=TARGETS).copy()
    angle = np.pi/2 * (clean.quarter-1)
    clean['quarter_sin'], clean['quarter_cos'] = np.sin(angle), np.cos(angle)
    keys = SENSORS + ['year','quarter_sin','quarter_cos'] + TARGETS
    a = clean[['station'] + keys].round(10)
    b = export.round(10)
    matches = a.drop_duplicates(keys, keep=False).merge(b.drop_duplicates(keys,keep=False), on=keys, validate='one_to_one')
    print('Unambiguous keys / complete / V4:',len(matches),len(clean),len(export))
    coords = matches[['station','latitude','longitude']].drop_duplicates()
    print('Coordinate pairs / stations:', len(coords), coords.station.nunique())
    if len(clean) != len(export) or coords.station.duplicated().any():
        raise ValueError('Unable to establish complete unambiguous mapping')
    assert len(coords)==clean.station.nunique()==len(coords.drop_duplicates(['latitude','longitude']))
    result=clean.merge(coords, on='station',validate='many_to_one')
    full=keys+['latitude','longitude']
    check=result.round(10).merge(b,on=full,validate='one_to_one')
    if len(check)!=len(export):
        raise ValueError('Full record comparison failed')
    print('Verified records:',len(check))
    return result


def holdout(frame, fields=FEATURES):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.impute import SimpleImputer
    from sklearn.neighbors import KNeighborsRegressor
    from sklearn.metrics import r2_score

    stations = np.array(sorted('quang_ninh:' + s for s in frame.station.unique()))
    np.random.default_rng(20260711).shuffle(stations)
    test = ('quang_ninh:' + frame.station).isin(stations[:20])
    pipe = make_pipeline(SimpleImputer(strategy='median'), StandardScaler(),
                         KNeighborsRegressor(n_neighbors=3, weights='distance'))
    pipe.fit(frame.loc[~test, fields], frame.loc[~test, TARGETS])
    truth = frame.loc[test, TARGETS]
    pred = pipe.predict(frame.loc[test, fields])
    err = pred - truth.to_numpy()
    r2 = r2_score(truth, pred, multioutput='raw_values', force_finite=False)
    r2[truth.nunique().to_numpy() <= 1] = np.nan
    print('Train / test:', (~test).sum(), test.sum())
    return pd.DataFrame(dict(target=TARGETS, MAE=np.abs(err).mean(axis=0),
                             RMSE=np.sqrt((err**2).mean(axis=0)), R2=r2))


if __name__ == '__main__':
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument('excel')
    cli.add_argument('--model')
    args = cli.parse_args()
    df, changes = load_book(args.excel)
    print('DO corrections (sheet, row, original):', changes)
    print(df.assign(complete=df[TARGETS].notna().all(axis=1)).groupby('year').agg(
        rows=('station','size'), stations=('station','nunique'), complete=('complete','sum')))
    if args.model:
        metrics = holdout(align(df, args.model))
        print(metrics.to_string(index=False))
        print('Median R2 (nonconstant targets):', metrics.R2.median())
        Path('outputs').mkdir(exist_ok=True)
        metrics.to_csv('outputs/workbook_metrics.csv', index=False)
