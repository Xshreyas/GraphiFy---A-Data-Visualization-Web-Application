import numpy as np
import pandas as pd

def validate_numeric_input(value):
    """Validate and convert input to float."""
    try:
        return float(value.strip())
    except (ValueError, AttributeError):
        return 0.0


def csv_data_process_no_col_skip(F):
    if F.filename.endswith('.csv'):
        df=pd.read_csv(F)
        return df
    elif F.filename.endswith('.xlsx'):
        df=pd.read_excel(F)
        return df
    else:
        return "No supported file is uploaded !!"