# How does training data composition affect intrusion detection?

I tested whether changing the mix of network traffic used for training could make a classifier more consistent across benchmarks. The task was binary classification of network flows as benign or attack.

**Mixing 2017 and 2018 traffic narrowed the difference between scores on those two sources. Performance remained weak on a third benchmark.** For example, Random Forest trained on 2017 alone scored 0.7635 on 2017 files and 0.0465 on 2018 files. With a 50/50 mix, the corresponding mean F1 scores were 0.7202 and 0.6490.

## Experiment

I trained logistic regression, Random Forest, XGBoost and a multilayer perceptron (MLP) on five compositions. This produced 20 fitted models. Each was evaluated on 18 source files and 10 external test files.

| Mix | CIC-IDS2017 | CSE-CIC-IDS2018 |
|---|---:|---:|
| A | 100% | 0% |
| B | 0% | 100% |
| C | 50% | 50% |
| D | 75% | 25% |
| E | 25% | 75% |

The ratios describe the mix of dataset sources, not the ratio of attacks to benign flows. Notebook 04 samples up to 100,000 rows per source file before forming training pools.

## Results

### 1. Consistency across the two training sources

![Absolute F1 differences by algorithm and training mix](figures/year_gap.png)

XGBoost at 75/25 had the smallest reported gap (0.0191), with mean F1 of 0.7136 and 0.6944. For comparison, logistic regression at 25/75 also had a relatively small gap (0.0516), but both scores were below 0.30. A gap measures consistency and needs to be read alongside both scores.

[All 20 comparisons](results/year_gap.csv) · Project report, Table 6.4. Values are rounded independently in the report.

**Evaluation limitation.** Notebook 04 samples from the same processed files that notebook 05 evaluates in full. Scores on sources used for training can include training rows. Treat these as descriptive source comparisons. For a stricter test, reserve disjoint files or time windows before sampling, then evaluate every mix on the same held-out flows.

### 2. Transfer to CIC-DDoS2019

![Mean F1 on the ten external test files](figures/external_2019.png)

The 2019 files were excluded from training. Logistic regression achieved the highest mean F1 (0.2056), followed by MLP (0.0756), XGBoost (0.0302) and Random Forest (0.0009). Each mean weights the 50 model/file pairs equally. These results apply to the ten DDoS test files evaluated here. They do not establish performance on live traffic or other attack families.

[All 200 external evaluations](results/external_2019.csv) · Saved outputs in notebook 06, rounded to six decimals. F1 uses attack as the positive class.

## Data

Download the flow tables separately. The original notebook outputs record filenames but do not identify exact download versions. The Kaggle links are alternative sources. Check file names, columns, label spelling and preprocessing before comparing scores.

| Dataset | Publisher | Kaggle mirror | Inputs used |
|---|---|---|---|
| CIC-IDS2017 | [UNB](https://www.unb.ca/cic/datasets/ids-2017.html) | [Download](https://www.kaggle.com/datasets/dhoogla/cicids2017) | Eight Parquet files ending in -no-metadata.parquet |
| CSE-CIC-IDS2018 | [UNB](https://www.unb.ca/cic/datasets/ids-2018.html) | [Download](https://www.kaggle.com/datasets/dhoogla/csecicids2018) | Ten date-named files, e.g. 02-14-2018.parquet |
| CIC-DDoS2019 | [UNB](https://www.unb.ca/cic/datasets/ddos-2019.html) | [Download](https://www.kaggle.com/datasets/dhoogla/cicddos2019) | Ten files matching *testing.parquet |

## Running the notebooks

The notebooks are an experiment archive and require local path and data preparation. Original package versions were not recorded. The included requirements are inferred from imports and Excel exports.

1. Create a virtual environment with `python -m venv .venv`. Activate it, run `python -m pip install -r requirements.txt`, then `jupyter lab`.
2. Replace the Windows paths in all notebooks with your local project root. Check relative paths such as `../results` and folder capitalization. Create `datasets/harmonized`, `datasets/processed`, `models`, `results`, `reports` and `figures` under that root.
3. **00 (optional)** converts 2018 CSVs under `datasets/raw/2018 Cyber Dataset` to Parquet in place. Move the Parquet files to `datasets/intermediate/2018 Cyber Dataset`. Place 2017 Parquet files in `datasets/intermediate/2017 Cyber Dataset` and 2019 test files in `datasets/2019 test`.
4. **01** inspects and harmonizes features. Stop at “All harmonized datasets saved.” Later plotting cells depend on results produced downstream and may need their column names adjusted.
5. **02** prepares binary labels. Verify that benign rows are labelled exactly `Benign` before running 02 and 06. Adjust the three date-specific cleanup filenames in 02 if needed. Check for missing values after numeric conversion.
6. **03** contains three exploratory notebooks. Run parts 1–3 in order for the exploratory analysis.
7. **04** trains and saves model bundles locally. **05** evaluates the source files. **06** evaluates external transfer. Check that the external tables contain all saved feature names. Only load trusted model files.
8. To compute the Table 6.4 metric, run `python report_gap.py` after 05 writes `results/evaluation_results.csv`. It saves `results/recomputed_year_gap.csv`. The script averages attack F1 over files within each year and takes the absolute difference. Notebook 05's original gap cell instead subtracts average cross-file F1 from a training metric. The two calculations are different.

The raw data and serialized models are excluded. See the publisher pages for attribution and usage terms.

**Author** · Adwaith P Nambiar
