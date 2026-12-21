# Codex Prompting Exercises

## Environment Setup

```shell
conda activate dsi-codex-demo-01
conda create -n dsi-codex-demo-01 python=3.14 -y

codex --sandbox workspace-write --ask-for-approval on-request
```

## Project Inspection

1. Inspect this project folder and tell me what files and folders are currently here. Do not create, edit, delete, or install anything yet.

2. Inspect the CSV file and tell me what columns are there. Do not create, edit, delete, or install anything yet.

3. Create a `raw-data` folder and move the CSV file into it. Keep the CSV file unchanged. Do not create anything else yet.

## Project Instructions

4. Create an `AGENTS.md` file with the following rules:
   - Use `.py` scripts rather than notebooks.
   - Add clear comments to coded logic, explaining what is happening and why.
   - Keep the raw CSV unchanged.
   - Before making changes, check the current folders and files so you understand what already exists.

5. Summarise the project guidance you can see from `AGENTS.md`.

## Data Analysis

Our goal is to create a Machine Learning model that predicts whether a visitor will register for a free Data Science career session.

- The target column is `registered`.
- Each row represents one unique visitor session.
- All columns other than `user_id` may be considered input variables for prediction.

Please use Python to analyse the data for Machine Learning purposes, especially its preprocessing requirements. Use the CSV file in the `raw-data` folder.

Create `scripts/01_inspect_data.py` and save summary files and charts in `outputs/data-overview`. Include:

- Missing values
- Target balance
- Data types
- Numeric summaries
- Traffic source counts
- Started form counts
- Simple relationships between the input columns and the target
- Simple charts

Also create a `.txt` summary of the key findings in `outputs/data-overview`. Do not build the model yet.

## Machine Learning Build Plan

Based on the recent data inspection, please propose a simple Machine Learning build plan for this project.

The goal is to predict the binary target column `registered`. Please explain:

- What scripts and folders should be created
- What preprocessing steps are needed based on the data
- How missing values should be handled
- How categorical variables should be handled
- What type of baseline model should be compared against
- What main model type you recommend training
- What evaluation metrics should be created and saved
- How to check for overfitting
- What files should be saved, including the final joblib pipeline

Please justify the key choices briefly. Do not create, edit, delete, or run anything yet. Just propose the plan.

## Proposed build plan

The project has 1,000 rows, a balanced binary target (registered: 500 zeros and 500 ones), five input columns, and no missing target values. Each user_id is unique, so I’d leave it out of model inputs. The inspection also flags that started_registration_form should only be used if it’s available at the intended prediction point; otherwise it could leak information about the outcome.

### Folders and scripts

Keep raw-data/sample-site-data.csv unchanged. Add:

```text
scripts/
├── 02_train_model.py
└── 03_predict.py
outputs/
└── model/
    ├── metrics.json
    ├── classification_report.csv
    ├── confusion_matrix.csv
    ├── predictions.csv
    └── final_pipeline.joblib
```

- `scripts/02_train_model.py` would own the reproducible workflow: load the CSV, split the data, fit preprocessing and models, evaluate them, and save the metrics and final pipeline.
- `scripts/03_predict.py` is optional and would provide a small example of loading the saved pipeline for new rows.

### Preprocessing

Use a scikit-learn ColumnTransformer inside a Pipeline, so preprocessing is learned from training data and travels with the saved model.

- **Numeric inputs:** `time_on_page_seconds`, `scroll_depth_percent`, and `previous_visits`.
  - Impute missing values with the training-set median.
  - Add missingness indicators so the model can use any signal associated with whether a value was absent.
  - Scaling is not necessary for the recommended tree model, although it would be needed if comparing against logistic regression.
- **Categorical inputs:** `traffic_source` and `started_registration_form`.
  - Treat `started_registration_form` as categorical because it is binary.
  - Impute missing values with an explicit `"Missing"` category.
  - One-hot encode both variables to avoid imposing an arbitrary numeric ordering.
- **Identifier:** Drop `user_id`; its 1,000 unique values provide no useful repeat-group structure in this dataset.

### Models and evaluation

Use a DummyClassifier as the baseline, predicting the most common training class. Because the target is exactly balanced, this baseline should be around 50% accuracy; it shows whether the trained model improves over a trivial prediction.

For the main model, start with HistGradientBoostingClassifier or another scikit-learn gradient-boosted tree classifier. The numeric summaries show meaningful differences by target, and a tree model can learn nonlinear patterns and interactions without requiring feature scaling. Keep tuning modest because 1,000 rows is a small dataset.

Create a stratified train/test split, such as 80/20, with a fixed random seed. Fit and select models using only the training portion, ideally with stratified cross-validation, and reserve the test portion for a final evaluation. Save:

- Accuracy and balanced accuracy.
- Precision, recall, and F1 for the positive class.
- ROC AUC.
- Confusion matrix and classification report.
- Test-set predictions, including predicted probabilities.

The target is balanced, so accuracy is interpretable, but precision, recall, F1, and ROC AUC provide a fuller view of errors and ranking quality.

### Overfitting checks and saved pipeline

Compare training and validation cross-validation scores, then compare the selected model’s cross-validation results with its held-out test results. A large drop from training to validation or test performance would suggest overfitting. Keep hyperparameter tuning controlled and report the variation across folds, since one split of a small dataset can be noisy.

After model selection, fit the chosen preprocessing-plus-model pipeline on the full dataset and save it as outputs/model/final_pipeline.joblib. Save the selected model’s evaluation metrics and predictions from the held-out test evaluation separately; those should reflect the model’s performance before the final full-data refit.

- This is great, thanks, everything sounds good, but please could you instead look to utilise Random Forest model for the main model. Please summarise anything that would change in the plan with this is mind.

- Thank you so much Codex! Please put the Machine Learning plan that you just proposed into action! Create the scripts, folders, model-training outputs, and saved joblib pipeline described in your plan. Please create and run the baseline script and the main model training script, but skip the optional prediction script for now. Keep the raw CSV unchanged, keep the code clear and commented, and do not add any unnecessary complexity. If you need to change anything from the plan, explain that to me first! Once you've finished working on this step, please provide a concise bullet-point summary of everything that you have done in a .md file.

- Please review everything you have built so far in the eyes of a Data Science and Machine Learning expert. Check for data leakage, incorrect preprocessing, missing value issues, categorical encoding issues, weak evaluation, missing baseline comparisons, overfitting concerns, unclear assumptions, or anything else that might be technically incorrect. Only report things that are truly not best-practice please do not report things for the sake of reporting things. Do not make any changes yet. First, just tell me what you find!

- Thanks. Please now propose a simple plan for a local Streamlit app for this project. The app should load the saved JobLib model pipeline that you created earlier. It should not retrain the model inside the app. I'd like it to have a modern dark-tech-style design and be a simple form-based app. The app should have a submit button for the five input columns of our data, and should use suitable widget/field types based on each of their raw data types. When the user submits the form, the app should create a single-row input DataFrame with the same feature column names used during model training and pass it to the pipeline for prediction. It should also show a recommended action. If the probability is low, recommend triggering a chat widget or FAQ prompt. If the probability is medium, recommend showing reassurance or a student success story. If the probability is high, recommend advising interrupting and keeping a call-do-action visible. Please suggest the app. Do not build anything yet. Just propose the app plan.

- Thanks. Please build the Streamlit app based on the plan you just proposed. Please follow your planned layout, inputs, probability bands, and recommendation logic. Keep the code clear and commented. When you are finished, please provide me with a concise summary of what you created. Please also give me some instructions to run this app locally, using Anaconda Prompt.

- Please create a concise README.md file for this project. Summarise what we built, explain the folder structure, mention where the raw data is saved, explain how to inspect the data, explain how to train the model, explain how to run the Streamlit app, and include a short note that this is a local proof of concept rather than a production system. Keep this file clear, practical, and not too long.

- Please review the project that we've built, as well as the current AGENTS.md file, and suggest concise updates to AGENTS.md that would help you (Codex) continue this project in a future session. Focus only on durable guidance such as folder conventions, the raw data location, the modelling workflow, processing expectations, saved pipeline location, Streamlit app location, and the fact that the app should load the saved pipeline rather than retrain the model. Do not update the file yet. First, just tell me what you recommend adding.

- Thanks. Please update AGENTS.md with the useful guidance that you recommended. Keep it concise, practical, and focused on helping you (Codex) continue this project consistently in a future session.
