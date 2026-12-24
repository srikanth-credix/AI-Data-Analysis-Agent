"""Automatically generate suitable charts for tabular datasets."""
import os
import re
from itertools import combinations
from textwrap import shorten

import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
import numpy as np
import pandas as pd

BASIC_CHARTS = ("bar", "line", "pie", "histogram", "scatter")
CHART_TYPES = BASIC_CHARTS + ("boxplot", "violin", "ecdf", "donut", "pareto",
    "heatmap", "bubble", "group_bar", "group_box", "stacked_bar", "grouped_bar", "area")
MAX_NUMERIC_COLUMNS = 3
MAX_CATEGORY_COLUMNS = 2
MAX_POINTS = 2000
COLORS = ["#1677b8", "#6866d9", "#13a89e", "#f39c45", "#d96a8b",
          "#64748b", "#83b85c", "#b08ade", "#e0b84b", "#4cb7d5"]


def _label(value, width=28):
    return shorten(str(value), width=width, placeholder="…")


def _sample(data):
    return data.sample(MAX_POINTS, random_state=0) if len(data) > MAX_POINTS else data


def generate_charts(data, output_dir="output", chart_type=None, *, prefix="", strict_columns=False):
    """Render at most one of each default type, or one explicitly requested type."""
    if chart_type is not None and chart_type not in CHART_TYPES:
        raise ValueError("Unsupported chart type.")
    wanted = {chart_type} if chart_type else set(BASIC_CHARTS)
    completed = set()
    os.makedirs(output_dir, exist_ok=True)
    generated = []

    def save(kind, title, draw):
        if kind not in wanted or kind in completed:
            return
        fig = Figure(figsize=(8, 5), layout="constrained")
        ax = fig.subplots()
        draw(ax, fig)
        ax.set_title(_label(title, 72), fontsize=13, pad=12)
        name = re.sub(r"[^a-zA-Z0-9_-]+", "_", title).strip("_")[:75]
        path = os.path.join(output_dir, f"{prefix}{len(generated)+1:02d}_{kind}_{name}.png")
        try:
            fig.savefig(path, dpi=100, facecolor="white")
        finally:
            fig.clear()
        generated.append(path)
        completed.add(kind)

    # Use finite observations, and avoid treating numeric IDs as measurements.
    numeric = {}
    for col in data.select_dtypes(include="number").columns:
        if re.search(r"(^|[ _-])(?:id|identifier)$", str(col), re.I):
            continue
        values = pd.to_numeric(data[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        if values.notna().any() and (values.nunique() > 1 or chart_type == "boxplot"):
            numeric[col] = values
        if len(numeric) == MAX_NUMERIC_COLUMNS:
            break

    dates = {}
    categories = {}
    for col in data.columns:
        if pd.api.types.is_datetime64_any_dtype(data[col]):
            parsed = pd.to_datetime(data[col], errors="coerce", utc=True)
        elif not pd.api.types.is_numeric_dtype(data[col]) and re.search(
            r"date|timestamp|datetime|(^|[ _-])month($|[ _-])", str(col), re.I
        ):
            parsed = pd.to_datetime(data[col], errors="coerce", utc=True, format="mixed")
        else:
            parsed = None
        if parsed is not None and parsed.notna().sum() >= 2 and parsed.nunique() >= 2:
            if len(dates) < 2:
                dates[col] = parsed
            continue
        if pd.api.types.is_numeric_dtype(data[col]) and not pd.api.types.is_bool_dtype(data[col]):
            continue
        if pd.api.types.is_datetime64_any_dtype(data[col]):
            continue
        counts = data[col].dropna().astype(str).value_counts()
        # Never turn unique names, IDs or free-text records into pie slices.
        if 1 < len(counts) <= 50 and len(counts) < counts.sum():
            if len(categories) < MAX_CATEGORY_COLUMNS:
                categories[col] = counts

    if strict_columns:
        # Every named column must actually participate in the requested graph.
        counts = (len(numeric), len(categories), len(dates))
        expected = {
            "histogram": {(1,0,0)}, "boxplot": {(1,0,0)}, "violin": {(1,0,0)},
            "ecdf": {(1,0,0)}, "bar": {(0,1,0)}, "pie": {(0,1,0)},
            "donut": {(0,1,0)}, "pareto": {(0,1,0)}, "scatter": {(2,0,0)},
            "bubble": {(3,0,0)}, "heatmap": {(2,0,0),(3,0,0)},
            "group_bar": {(1,1,0)}, "group_box": {(1,1,0)},
            "stacked_bar": {(0,2,0)}, "grouped_bar": {(0,2,0)},
            "line": {(0,0,1),(1,0,1)}, "area": {(0,0,1),(1,0,1)},
        }
        if sum(counts) != len(data.columns) or counts not in expected[chart_type]:
            raise ValueError("The requested columns do not have suitable data types or varying values for this chart.")

    # Numeric distributions.
    for col, series in numeric.items() if wanted & {"histogram", "boxplot", "violin", "ecdf"} else []:
        values = series.dropna().astype(float)
        name = _label(col)

        def histogram(ax, fig):
            ax.hist(values, bins=min(20, max(5, int(np.sqrt(len(values))))),
                    color=COLORS[0], edgecolor="white")
            ax.set(xlabel=name, ylabel="Frequency")
        save("histogram", f"Distribution of {col}", histogram)

        def box(ax, fig):
            ax.boxplot(values, vert=False, patch_artist=True,
                       boxprops={"facecolor": "#b7dcf4"})
            ax.set(xlabel=name, yticks=[])
        save("boxplot", f"Box plot of {col}", box)

        if len(values) >= 5 and values.nunique() >= 3:
            def violin(ax, fig):
                ax.violinplot(_sample(values), showmedians=True, vert=False)
                ax.set(xlabel=name, yticks=[])
            save("violin", f"Violin plot of {col}", violin)

        if values.nunique() >= 2:
            def cumulative(ax, fig):
                ordered = np.sort(values.to_numpy())
                idx = np.unique(np.linspace(0, len(ordered)-1, min(len(ordered), MAX_POINTS), dtype=int))
                ax.step(ordered[idx], (idx + 1) / len(ordered), where="post", color=COLORS[1])
                ax.set(xlabel=name, ylabel="Cumulative proportion", ylim=(0, 1.03))
            save("ecdf", f"Cumulative distribution of {col}", cumulative)

    # Category frequencies and proportions.
    for col, counts in categories.items() if wanted & {"bar", "pie", "donut", "pareto"} else []:
        top = counts.head(10)
        labels = [_label(x, 20) for x in top.index]

        def bar(ax, fig):
            ax.barh(labels[::-1], top.values[::-1], color=COLORS[0])
            ax.set_xlabel("Record count")
        save("bar", f"Category counts by {col}", bar)

        if 2 <= len(counts) <= 8:
            def pie(ax, fig):
                ax.pie(counts.values, labels=[_label(x, 16) for x in counts.index],
                       autopct="%1.0f%%", colors=COLORS[:len(counts)], startangle=90)
            save("pie", f"Share of records by {col}", pie)

            def donut(ax, fig):
                ax.pie(counts.values, labels=[_label(x, 16) for x in counts.index],
                       autopct="%1.0f%%", pctdistance=.76,
                       colors=COLORS[:len(counts)], wedgeprops={"width": .44}, startangle=90)
                ax.text(0, 0, f"{counts.sum():,}\nrecords", ha="center", va="center")
            save("donut", f"Record composition by {col}", donut)

        def pareto(ax, fig):
            x = np.arange(len(top))
            ax.bar(x, top.values, color=COLORS[0])
            ax.set(xticks=x, xticklabels=labels, ylabel="Record count")
            ax.tick_params(axis="x", labelrotation=35)
            right = ax.twinx()
            right.plot(x, top.cumsum() / counts.sum() * 100, color="#c75b27", marker="o")
            right.set(ylabel="Cumulative % of all records", ylim=(0, 105))
        save("pareto", f"Pareto chart of {col}", pareto)

    # Relationships between numerical measurements.
    varying = [col for col, values in numeric.items() if values.nunique() > 1]
    for left, right in list(combinations(varying, 2))[:3] if "scatter" in wanted else []:
        pair = pd.DataFrame({"x": numeric[left], "y": numeric[right]}).dropna()
        if len(pair) < 3 or pair.x.nunique() < 2 or pair.y.nunique() < 2:
            continue

        def scatter(ax, fig):
            points = _sample(pair)
            ax.scatter(points.x, points.y, s=22, alpha=.65, color=COLORS[0])
            ax.set(xlabel=_label(left), ylabel=_label(right))
        save("scatter", f"{left} versus {right}", scatter)

    if "heatmap" in wanted and len(varying) >= 2:
        corr = pd.DataFrame({col: numeric[col] for col in varying}).corr()
        if np.isfinite(corr.to_numpy()[np.triu_indices(len(varying), 1)]).any():
            def heatmap(ax, fig):
                img = ax.imshow(corr.to_numpy(), cmap="coolwarm", vmin=-1, vmax=1)
                ax.set_xticks(range(len(varying)), [_label(c, 18) for c in varying], rotation=35, ha="right")
                ax.set_yticks(range(len(varying)), [_label(c, 18) for c in varying])
                for i in range(len(varying)):
                    for j in range(len(varying)):
                        val = corr.iloc[i, j]
                        ax.text(j, i, f"{val:.2f}" if np.isfinite(val) else "—", ha="center", va="center")
                fig.colorbar(img, ax=ax, label="Pearson correlation")
            save("heatmap", "Numerical correlation heatmap", heatmap)

    if "bubble" in wanted and len(varying) >= 3:
        x, y, z = varying[:3]
        triple = pd.DataFrame({"x": numeric[x], "y": numeric[y], "z": numeric[z]}).dropna()
        if len(triple) >= 3 and triple.z.min() >= 0 and triple.z.max() > 0:
            def bubble(ax, fig):
                points = _sample(triple)
                ax.scatter(points.x, points.y, s=10 + 180 * points.z / triple.z.max(),
                           alpha=.55, color=COLORS[2], edgecolors="white")
                ax.set(xlabel=_label(x), ylabel=_label(y))
                ax.text(.02, .98, f"Bubble size: {_label(z)}", transform=ax.transAxes, va="top")
            save("bubble", f"{x} versus {y} sized by {z}", bubble)

    # Category comparisons: means and distributions; never mix unrelated units.
    if wanted & {"group_bar", "group_box"} and categories and numeric:
        cat = next(iter(categories))
        measure = next(iter(numeric))
        groups = pd.DataFrame({"category": data[cat].astype("string"), "value": numeric[measure]}).dropna()
        means = groups.groupby("category")["value"].mean().sort_values(ascending=False).head(8)
        if len(means) >= 2:
            def group_bar(ax, fig):
                ax.barh([_label(c, 20) for c in means.index[::-1]], means.values[::-1], color=COLORS[2])
                ax.set_xlabel(f"Mean {_label(measure)}")
            save("group_bar", f"Mean {measure} by {cat}", group_bar)

            def group_box(ax, fig):
                distributions = [groups.loc[groups.category == c, "value"].to_numpy() for c in means.index]
                ax.boxplot(distributions, vert=False, patch_artist=True)
                ax.set_yticks(range(1, len(means)+1), [_label(c, 20) for c in means.index])
                ax.set_xlabel(_label(measure))
            save("group_box", f"Distribution of {measure} by {cat}", group_box)

    if wanted & {"stacked_bar", "grouped_bar"} and len(categories) >= 2:
        left, right = list(categories)[:2]
        both = data[[left, right]].dropna().astype(str)
        table = pd.crosstab(both[left], both[right])
        if 2 <= len(table) <= 8 and 2 <= len(table.columns) <= 8:
            def stacked(ax, fig):
                bottom = np.zeros(len(table))
                for i, col in enumerate(table.columns):
                    ax.bar(range(len(table)), table[col], bottom=bottom, color=COLORS[i], label=_label(col, 18))
                    bottom += table[col].to_numpy()
                ax.set(xticks=range(len(table)), xticklabels=[_label(c, 16) for c in table.index],
                       ylabel="Record count")
                ax.tick_params(axis="x", labelrotation=30)
                ax.legend(fontsize=8, title=_label(right))
            save("stacked_bar", f"Record counts by {left} and {right}", stacked)

            def grouped(ax, fig):
                x = np.arange(len(table))
                width = .8 / len(table.columns)
                for i, col in enumerate(table.columns):
                    ax.bar(x + (i - (len(table.columns)-1)/2) * width, table[col],
                           width=width, color=COLORS[i], label=_label(col, 18))
                ax.set(xticks=x, xticklabels=[_label(c, 16) for c in table.index],
                       ylabel="Record count")
                ax.tick_params(axis="x", labelrotation=30)
                ax.legend(fontsize=8, title=_label(right))
            save("grouped_bar", f"Grouped counts by {left} and {right}", grouped)


    # Time series, sorted and aggregated by day; never infer a trend from row order.
    for date_col, date in dates.items() if wanted & {"line", "area"} else []:
        measure = next(iter(numeric), None)
        time = pd.DataFrame({"date": date.dt.floor("D")})
        if measure is not None:
            time["value"] = numeric[measure]
            trend = time.dropna().groupby("date")["value"].mean()
            metric = f"Daily mean of {_label(measure)}"
        else:
            trend = time.dropna().groupby("date").size()
            metric = "Daily record count"
        if len(trend) < 2:
            continue
        trend = trend.iloc[np.unique(np.linspace(0, len(trend)-1, min(len(trend), MAX_POINTS), dtype=int))]

        def line(ax, fig):
            ax.plot(trend.index, trend.values, marker="o" if len(trend) < 30 else None, color=COLORS[0])
            ax.set(ylabel=metric, xlabel=_label(date_col))
            fig.autofmt_xdate()
        save("line", f"{metric} over time", line)

        if trend.min() >= 0:
            def area(ax, fig):
                ax.fill_between(trend.index, trend.values, alpha=.35, color=COLORS[2])
                ax.plot(trend.index, trend.values, color=COLORS[2])
                ax.set(ylabel=metric, xlabel=_label(date_col))
                fig.autofmt_xdate()
            save("area", f"Area chart of {metric.lower()}", area)

    return generated
