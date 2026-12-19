#!/usr/bin/env python3
# pylint: disable=C0116
"""Module providing functions for loading data"""
import zipfile
from pathlib import Path

import pandas as pd

from automotive.config import load_config

DEFAULT_ZIP_PATH = load_config()['paths']['zip_data']

def unzip_raw_data(zip_file_path=None, destination_path=None):
    """
    Unzip archive. Return paths list of extracted files.
    """
    src = Path(zip_file_path) if zip_file_path is not None else DEFAULT_ZIP_PATH
    dst = Path(destination_path) if destination_path else src.parent

    if not src.exists():
        print(f'Path {src} does not exists!')
        return []
    if not dst.exists():
        print(f'Path {dst} does not exists!')
        return []

    with zipfile.ZipFile(src) as z:
        z.extractall(dst)
        extracted_files = [dst / Path(f.filename) for f in z.filelist]
        return extracted_files

DEFAULT_DATA_PATH = load_config()['paths']['carrier_data']

def load_carrier(data_file_path=None):
    path = Path(data_file_path) if data_file_path is not None else DEFAULT_DATA_PATH
    if not path.exists():
        unzip_raw_data()

    df = pd.read_excel(
        path,
        dtype_backend='numpy_nullable',
        skiprows=[0,2],
        na_values=['-'],
    )
    # Etykiety tekstowe zmiennej target mapujemy na wartości numeryczne/boolowskie
    df['Status'] = df['Status'].map({'Accept':0, 'Reject':1})
    df.insert(0, 'Status', df.pop('Status'))
    return df

def get_mvar_names(df, mask=False):
    mvar_names_mask = df.columns.str.startswith('M') & ~df.columns.str.startswith('MARPOS')
    if mask:
        return mvar_names_mask
    return df.columns[mvar_names_mask]

def get_meta_names(df, mask=False):
    mvar_mask = get_mvar_names(df, mask=True)
    meta_names_mask = ~mvar_mask
    if mask:
        return meta_names_mask
    return df.columns[meta_names_mask]

def get_complementary_names(df, names, mask=False):
    if isinstance(names, str):
        names = [names]

    complementary_names_mask = ~df.columns.isin(names)
    if mask:
        return complementary_names_mask
    return df.columns[complementary_names_mask]
