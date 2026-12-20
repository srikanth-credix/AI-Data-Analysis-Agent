
import pandas as pd


def calculate_basic_statistics(data):

    results = {}

    numeric_columns = data.select_dtypes(include="number").columns

    for column in numeric_columns:

        results[column] = {
            "mean": float(data[column].mean()),
            "median": float(data[column].median()),
            "mode": data[column].mode().tolist(),
            "minimum": float(data[column].min()),
            "maximum": float(data[column].max()),
            "variance": float(data[column].var()),
            "standard_deviation": float(data[column].std()),
            "Q1": float(data[column].quantile(0.25)),
            "Q2": float(data[column].quantile(0.50)),
            "Q3": float(data[column].quantile(0.75))
        }

    return results

def analyze_department(data, department_column, target_column):

    if department_column not in data.columns:
        return "Department column not found."

    if target_column not in data.columns:
        return "Target column not found."

    result = data.groupby(department_column)[target_column].mean()

    return result.to_dict()

def analyze_correlation(data):

    numeric_data = data.select_dtypes(include="number")

    if numeric_data.shape[1] < 2:
        return "Not enough numerical columns for correlation analysis."

    correlation = numeric_data.corr()

    return correlation


def analyze_data_quality(data):

    missing_values = data.isnull().sum().to_dict()

    duplicates = int(data.duplicated().sum())

    outliers_result = {}

    numeric_columns = data.select_dtypes(include="number").columns

    for column in numeric_columns:

        Q1 = data[column].quantile(0.25)
        Q3 = data[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_limit = Q1 - 1.5 * IQR
        upper_limit = Q3 + 1.5 * IQR

        outliers = data[
            (data[column] < lower_limit) |
            (data[column] > upper_limit)
        ]

        outliers_result[column] = int(len(outliers))

    return {
        "missing_values": missing_values,
        "duplicate_rows": duplicates,
        "outliers": outliers_result
    }

def analyze_columns(data):

    column_results = {}

    for column in data.columns:

        if pd.api.types.is_numeric_dtype(data[column]):

            column_type = "Numerical"

        elif pd.api.types.is_datetime64_any_dtype(data[column]):

            column_type = "Date"

        else:

            column_type = "Categorical/Text"

        column_results[column] = {
            "type": column_type,
            "unique_values": int(data[column].nunique()),
            "missing_values": int(data[column].isnull().sum())
        }

    return column_results

def analyze_grouped_data(data):

    results = {}

    categorical_columns = data.select_dtypes(
        include=["object", "str", "category"]
    ).columns

    numeric_columns = data.select_dtypes(
        include="number"
    ).columns

    for category in categorical_columns:

        for number in numeric_columns:

            grouped = data.groupby(category)[number].agg(
                ["mean", "sum", "min", "max", "count"]
            )

            results[f"{category}_by_{number}"] = (
                grouped.to_dict(orient="index")
            )

    return results