# Model Monitoring Under Concept Drift

**When should a predictive model be retrained?** This demo simulates a change in the relationship between inputs and labels, then compares a frozen baseline, scheduled retraining, and retraining triggered by a drop in labelled accuracy. All data are generated in code. This is a standalone illustration, not the source code or results of the original thesis.

![Rolling accuracy and refit events for a representative simulation](monitoring_results.png)

## Results

Mean post-drift accuracy and retraining counts across 12 synthetic streams. Initial training is excluded from refit counts.

| Policy | Post-drift accuracy | Mean refits, drift | Mean refits, no drift |
| --- | ---: | ---: | ---: |
| Frozen model | 36.8% ± 0.8 pp | 0 | 0 |
| Scheduled retraining | 83.4% ± 0.5 pp | 9 | 9 |
| Triggered retraining | 88.4% ± 0.4 pp | 2 | 0 |

In this simulation, triggered retraining made seven fewer refits than scheduled retraining and achieved higher post-drift accuracy. This is not a general ranking: results depend on drift shape, schedule, threshold and label availability. The monitoring policy does not know when drift happens.

## Run it

Use Python 3.12. In a virtual environment:

```bash
python -m pip install -r requirements.txt
python -m pip install notebook
python -m notebook
```

Open **model_monitoring_demo.ipynb** and run all cells. It regenerates the chart and evaluates all 12 seeds and their no-drift controls. To reproduce the test without Jupyter, run `python verify_demo.py`.

## Design notes

- Each policy predicts before retraining on the batch; only later predictions can benefit from a refit.
- The trigger uses a held-out pre-drift validation set, two consecutive low-accuracy batches and a cooldown.
- Refit counts are a simple proxy for retraining work, not runtime or production cost. This demo assumes labels arrive after each batch.
