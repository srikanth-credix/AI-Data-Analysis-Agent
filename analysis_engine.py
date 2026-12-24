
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
        include=["object", "string", "category"]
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


def analyze_department_ranking(data, department_column, target_column, metric="mean", top_n=3, ascending=False):

    if department_column not in data.columns:
        return f"Column '{department_column}' not found."

    if metric not in ["mean", "sum", "count"]:
        return "Invalid ranking metric."

    if metric != "count" and target_column not in data.columns:
        return f"Column '{target_column}' not found."

    if metric != "count" and not pd.api.types.is_numeric_dtype(data[target_column]):
        return "Target column must be numerical."

    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n <= 0:
        return "Ranking count must be a positive integer."

    if metric == "count":
        grouped = data.groupby(department_column).size()

    else:
        grouped = data.groupby(department_column)[target_column].agg(metric)

    ranked = grouped.sort_values(ascending=ascending).head(top_n)

    return ranked.to_dict()


def analyze_ranking(data, column, top_n=3, ascending=False):

    if column not in data.columns:
        return f"Column '{column}' not found."

    if not pd.api.types.is_numeric_dtype(data[column]):
        return f"Column '{column}' must contain numerical values."

    ranked_data = data.sort_values(
        by=column,
        ascending=ascending
    )

    return ranked_data.head(top_n).to_dict(orient="records")
