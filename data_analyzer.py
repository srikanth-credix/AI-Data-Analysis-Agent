import pandas as pd


def load_dataset(file_path):

    try:
        if file_path.endswith(".csv"):
            data = pd.read_csv(file_path)

        elif file_path.endswith(".xlsx") or file_path.endswith(".xls"):
            data = pd.read_excel(file_path)

        else:
            print("Unsupported file format.")
            return None

        print("\nDataset loaded successfully!")
        return data

    except FileNotFoundError:
        print("File not found:", file_path)
        return None

    except Exception as error:
        print("Error loading dataset:", error)
        return None


def analyze_dataset(data):

    print("\n----- DATASET INFORMATION -----")

    print("\nFirst 5 rows:")
    print(data.head())

    print("\nDataset Shape:")
    print(data.shape)

    print("\nColumn Names:")
    print(data.columns.tolist())

    print("\nData Types:")
    print(data.dtypes)

    print("\nMissing Values:")
    print(data.isnull().sum())

    print("\nDuplicate Rows:")
    print(data.duplicated().sum())

    print("\nStatistical Summary:")
    print(data.describe())

def analyze_categories(data):

     print("\n----- CATEGORY ANALYSIS -----")

     for column in data.select_dtypes(include="str").columns:

        print(f"\n{column} Distribution:")
        print(data[column].value_counts())

def clean_dataset(data):

    print("\n----- DATA CLEANING -----")

    data = data.drop_duplicates()

    for column in data.columns:

        if data[column].isnull().sum() > 0:

            if data[column].dtype in ["int64", "float64"]:

                data[column] = data[column].fillna(
                    data[column].median()
                )

            else:

                data[column] = data[column].fillna(
                    data[column].mode()[0]
                )

    print("Data cleaning completed!")

    return data

def build_dataset_summary(data):

    summary = f"""
    DATASET INFORMATION:

    Dataset Shape:
    {data.shape}

    Column Names:
    {data.columns.tolist()}

    Data Types:
    {data.dtypes}

    Missing Values:
    {data.isnull().sum()}

    Statistical Summary:
    {data.describe(include="all")}

    COMPLETE DATASET:
    {data.to_string(index=False)}
    """

    return summary