#!/usr/bin/env python3
# pylint: disable=C0116, C0114, C0301, C0103, C3001, W0102
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import display
from sklearn.metrics import accuracy_score, roc_auc_score, average_precision_score, classification_report
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, roc_curve, RocCurveDisplay

def model_measure(pipe, X_test, y_test):
    y_pred = pipe.predict(X_test)
    positive_class_index = list(pipe.classes_).index(1)
    y_pred_proba = pipe.predict_proba(X_test)[:, positive_class_index]
    fpr, tpr, _ = roc_curve(y_test, y_pred_proba, pos_label=1)
    roc_auc = roc_auc_score(y_test, y_pred_proba)

    metrics = pd.DataFrame(
        {'Wartość': [
            accuracy_score(y_test, y_pred),
            roc_auc,
            average_precision_score(y_test, y_pred_proba),
        ]},
        index=['Accuracy', 'ROC-AUC', 'Average Precision'],
    )

    report = pd.DataFrame(classification_report(
        y_test,
        y_pred,
        labels=[0, 1],
        target_names=['Accept', 'Reject'],
        output_dict=True,
        zero_division=0,
    )).T

    confusion = pd.DataFrame(
        confusion_matrix(y_test, y_pred, labels=[0, 1]),
        index=['Real Accept', 'Real Reject'],
        columns=['Predict Accept', 'Predict Reject'],
    )

    return {
        'metrics': metrics,
        'classification_report': report,
        'confusion_matrix': confusion,
        'roc_curve': {'fpr': fpr, 'tpr': tpr, 'roc_auc': roc_auc},
    }

def pprint_model_measure(meas):
    display(meas['metrics'].style.format(precision=2).set_caption('Model Metrics'))

    # Cls report is passed as DF, need work to look closer to like string version
    clsr = meas['classification_report'].copy()
    clsr.support = clsr.support.astype('int')
    clsr.loc['accuracy','precision'] = np.nan
    clsr.loc['accuracy','recall'] = np.nan
    clsr.loc['accuracy','support'] = clsr.loc['macro avg','support']
    empty = pd.DataFrame([{'precision':' ','recall':' ', 'f1-score':' ', 'support':' '}], index=[' '])
    clsr = pd.concat([
        empty,
        clsr.iloc[:2],
        empty,
        clsr.iloc[2:]
    ])
    display(clsr.style.format(precision=2).set_caption('Classification Report'))

    _, axes = plt.subplots(1, 2, figsize=(12, 5))
    ConfusionMatrixDisplay(np.asanyarray(meas['confusion_matrix'])).plot(ax=axes[0])
    RocCurveDisplay(**meas['roc_curve']).plot(ax=axes[1])

def model_measure_compare(pipes, X_test, y_test, pipe_names=None):
    if not pipes:
        raise ValueError('Lista pipes nie może być pusta.')

    if pipe_names is None:
        pipe_names = [f'pipe{index}' for index in range(1, len(pipes) + 1)]
    elif len(pipe_names) != len(pipes):
        raise ValueError('Liczba nazw musi być równa liczbie pipeline-ow')

    performances = {
        pipe_name: model_measure(pipe, X_test, y_test)
        for pipe_name, pipe in zip(pipe_names, pipes)
    }

    metrics = pd.concat(
        [
            performance['metrics'].rename(columns={'Wartość': pipe_name})
            for pipe_name, performance in performances.items()
        ],
        axis=1,
    )

    classification_report_comparison = pd.concat(
        {
            pipe_name: performance['classification_report']
            for pipe_name, performance in performances.items()
        },
        axis=0,
        names=['pipe', 'class'],
    )

    confusion_matrix_comparison = pd.concat(
        {
            pipe_name: performance['confusion_matrix']
            for pipe_name, performance in performances.items()
        },
        axis=0,
        names=['pipe', 'actual'],
    )

    _, ax = plt.subplots(figsize=(10,10))
    for pipe_name, performance in performances.items():
        RocCurveDisplay(**performance['roc_curve']).plot(ax=ax, name=pipe_name)

    return {
        'metrics': metrics,
        'classification_report': classification_report_comparison,
        'confusion_matrix': confusion_matrix_comparison,
    }

def pprint_model_compare(compare, include=[]):
    display_metrics = lambda: display(compare['metrics'].style.format(precision=3).set_caption('Models Metrics'))
    display_clsr = lambda: display(compare['classification_report'].style.format(precision=3).set_caption('Classification Report'))
    display_cm = lambda: display(compare['confusion_matrix'].style.format(precision=3).set_caption('Confusion Matrix'))

    if len(include) > 0:
        include_set = set(include)
        if any(include_set.intersection({'m','metrics'})):
            display_metrics()
        if any(include_set.intersection({'clsr','classification_report'})):
            display_clsr()
        if any(include_set.intersection({'cm','confustion_matrix'})):
            display_cm()
    else:
        display_metrics()
        display_clsr()
        display_cm()

def print_cv_scores(cv, scores):
    for s in scores:
        print(f"CV {s:18s}: {cv[f'test_{s}'].mean():.4f} +/- {cv[f'test_{s}'].std():.4f}")
