
import matplotlib.pyplot as plt


def generate_charts(data):

    print("\n----- DATA VISUALIZATION -----")

    numeric_columns = data.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        plt.figure(figsize=(8, 5))

        data[column].hist(bins=10)

        plt.title(f"Distribution of {column}")
        plt.xlabel(column)
        plt.ylabel("Frequency")

        plt.tight_layout()

        plt.savefig(f"output/{column}_histogram.png")

        plt.close()

    print("Charts generated successfully!")
