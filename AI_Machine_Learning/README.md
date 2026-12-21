# AI and Machine Learning

Workspace folder for machine learning modeling, evaluation pipelines, experiment tracking, and AI engineering tasks.

## What Belongs Here

- Supervised and unsupervised learning baselines
- Feature scaling, cross-validation, and hyperparameter tuning
- Model evaluation metrics, error analysis, and fairness/bias checks
- Experiment notes and prompt/LLM evaluation workflows

## Starter File

- [`ml_starter.py`](./ml_starter.py) — Uses Scikit-learn to generate a synthetic classification dataset (no downloads needed), split into train/test sets, fit a `StandardScaler` + `LogisticRegression` pipeline, and print evaluation metrics.

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe AI_Machine_Learning\ml_starter.py
```

## Sample Project Idea

**Tabular Model Comparison Benchmark:** Load a real dataset from `../Data_Files/`, build a reproducible preprocessing `Pipeline`, and compare Logistic Regression, Random Forest, and HistGradientBoostingClassifier using stratified k-fold cross-validation. Report accuracy, ROC-AUC, and confusion matrices in `../Reports/`.

## Suggested Organization

Create one subfolder per experiment (for example, `AI_Machine_Learning/baseline_classifier/`), keep shared datasets in `../Data_Files/`, and store validation checks in `../Verification/`.
