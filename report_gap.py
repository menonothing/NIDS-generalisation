"""Compute Table 6.4's descriptive metric from notebook 05, without replacing its outputs."""
from pathlib import Path
import pandas as pd

def summarize(df):
    df = df.copy()
    df['year'] = df.Dataset.str.extract(r'^(2017|2018)_', expand=False)
    if df.year.isna().any() or df.duplicated(['Model','Dataset']).any() or not df.F1.between(0,1).all():
        raise ValueError('Check year prefixes, duplicate model/file pairs and F1 values.')
    means = df.groupby(['Model','year']).F1.mean().unstack()
    if set(means.columns) != {'2017','2018'} or means.isna().any().any():
        raise ValueError('Each model needs both years.')
    means['absolute_gap'] = (means['2017'] - means['2018']).abs()
    return means

if __name__ == '__main__':
    root = Path(__file__).resolve().parent / 'results'
    scores = summarize(pd.read_csv(root / 'evaluation_results.csv'))
    scores.to_csv(root / 'recomputed_year_gap.csv')
    print(scores)
