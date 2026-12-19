# pylint: disable=C0114,C0115,C0116,C0103,W0613
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class DropDuplicates(BaseEstimator, TransformerMixin):
    def __init__(self, column=None):
        self.column = column

    def fit(self, X, y=None):
        if self.column is not None:
            if isinstance(X, pd.DataFrame):
                if self.column not in X.columns:
                    raise KeyError(f"Kolumna '{self.column}' nie istnieje.")
            elif not isinstance(self.column, int):
                raise TypeError(
                    "Dla danych tablicowych column musi być indeksem kolumny (int)."
                )
        return self

    def transform(self, X):
        if isinstance(X, pd.DataFrame):
            subset = [self.column] if self.column is not None else None
            return X.drop_duplicates(subset=subset, keep='last')

        frame = pd.DataFrame(X)
        subset = [self.column] if self.column is not None else None
        return frame.drop_duplicates(subset=subset).to_numpy()
