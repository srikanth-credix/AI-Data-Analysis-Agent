
import os
import re
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.pyplot as plt


def generate_charts(data, output_dir="output"):

    os.makedirs(output_dir, exist_ok=True)

    print("\n----- DATA VISUALIZATION -----")

    numeric_columns = data.select_dtypes(
        include="number"
    ).columns

    generated_charts = []

    for column in numeric_columns:

        plt.figure(figsize=(8, 5))

        data[column].dropna().hist(bins=10)

        plt.title(f"Distribution of {column}")
        plt.xlabel(column)
        plt.ylabel("Frequency")

        plt.tight_layout()

        safe_name = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            str(column)
        )

        filename = f"{safe_name}_histogram.png"

        filepath = os.path.join(output_dir, filename)

        plt.savefig(filepath, dpi=120)
        plt.close()

        generated_charts.append(filepath)

    print("Charts generated successfully!")

    return generated_charts
