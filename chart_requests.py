"""Conservative local routing: only explicit chart requests call the renderer."""
import re

ALIASES = {
    "group_box": ("grouped box plot", "grouped boxplot"),
    "group_bar": ("mean comparison bar", "mean bar chart", "average bar chart"),
    "grouped_bar": ("grouped bar chart", "grouped bar"),
    "stacked_bar": ("stacked bar chart", "stacked bar"),
    "boxplot": ("box plot", "boxplot", "box and whisker plot", "box chart"),
    "violin": ("violin plot", "violin chart", "violin"),
    "ecdf": ("cumulative distribution", "ecdf"),
    "heatmap": ("correlation heatmap", "heatmap", "heat map"),
    "bubble": ("bubble chart", "bubble plot"),
    "donut": ("donut chart", "doughnut chart", "donut"),
    "pareto": ("pareto chart", "pareto"),
    "histogram": ("histogram",),
    "scatter": ("scatter plot", "scatter chart", "scatterplot", "scatter"),
    "line": ("line chart", "line graph", "line plot"),
    "area": ("area chart", "area graph", "area plot"),
    "pie": ("pie chart", "pie graph", "piechart", "pie"),
    "bar": ("horizontal bar chart", "bar chart", "bar graph", "bar plot", "barchart"),
}
ALIASES_FLAT = sorted(
    ((alias, kind) for kind, aliases in ALIASES.items() for alias in aliases),
    key=lambda entry: -len(entry[0]),
)
PATTERN = re.compile(r"\b(" + "|".join(re.escape(a) for a, _ in ALIASES_FLAT) + r")\b")
KIND = dict(ALIASES_FLAT)
ACTION = re.compile(r"\b(generate|create|draw|plot|show|make|add|display|render|produce|give|visualize)\b")


def normalize(text):
    return re.sub(r"[^\w.]+|_", " ", str(text).casefold()).strip()


def explicit_chart(question):
    text = normalize(question).rstrip(".")
    if re.match(r"^(what|why|explain|describe|how (does|do|to)|interpret|compare)", text):
        return None
    if re.search(r"\b(?:do not|don t|without|not generate|not show)\b", text):
        return None
    matches = list(PATTERN.finditer(text))
    if not matches:
        return None
    outside = PATTERN.sub(" ", text)
    if not (ACTION.search(outside) or matches[0].start() == 0):
        return None
    if re.search(r"\b(what|why|explain|interpret|meaning|means)\b", outside):
        return None
    if len(matches) != 1:
        raise ValueError("Please request one chart type at a time.")
    match = matches[0]
    return KIND[match.group()], text, match.span()


def resolve_request(parsed, datasets):
    kind, text, span = parsed
    # Remove chart wording to prevent a column such as 'line' accidentally matching.
    rest = text[:span[0]] + " " + text[span[1]:]
    def contains(phrase):
        return bool(phrase and re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", rest))
    matches = []
    for ds in datasets:
        name = normalize(ds["filename"])
        stem = normalize(ds["filename"].rsplit(".", 1)[0])
        if contains(name) or (contains(stem) and stem not in {normalize(c) for c in ds["columns"]}):
            matches.append(ds)
    if len(matches) == 1:
        ds = matches[0]
    elif len(datasets) == 1:
        ds = datasets[0]
    else:
        raise ValueError("Please specify the dataset filename: " + ", ".join(d["filename"] for d in datasets))
    # Remove the named file first, then match exact column names longest-first.
    for name in (normalize(ds["filename"]), normalize(ds["filename"].rsplit(".", 1)[0])):
        if name and (name == normalize(ds["filename"]) or name not in {normalize(c) for c in ds["columns"]}):
            rest = re.sub(r"(?<!\w)" + re.escape(name) + r"(?!\w)", " ", rest)
    found = []
    normalized = [normalize(col) for col in ds["columns"] if normalize(col)]
    if any(normalized.count(key) > 1 and re.search(r"(?<!\w)" + re.escape(key) + r"(?!\w)", rest) for key in set(normalized)):
        raise ValueError("These column names are ambiguous. Rename duplicate or similar columns and re-upload.")
    for col in sorted(ds["columns"], key=lambda c: -len(normalize(c))):
        key = normalize(col)
        if not key:
            continue
        match = re.search(r"(?<!\w)" + re.escape(key) + r"(?!\w)", rest)
        if match:
            found.append((match.start(), col))
            rest = rest[:match.start()] + " " * (match.end() - match.start()) + rest[match.end():]
    columns = [col for _, col in sorted(found)]
    # Refuse unknown terms instead of silently choosing a different measure.
    filler = set("please can could would you i want need to a an the me generate create draw plot show make add display render produce give visualize for of by with against versus vs and in from using on dataset file data between chart graph plot requested now kindly".split())
    if any(word.strip(".") not in filler for word in rest.split() if word.strip(".")):
        raise ValueError("Please use exact column names from " + ds["filename"] + ": " + ", ".join(ds["columns"]))
    if kind == "boxplot" and len(columns) == 2:
        kind = "group_box"
    elif kind == "bar" and len(columns) == 2:
        kind = "group_bar"
    limits = {
        "histogram": (1,1), "boxplot": (1,1), "violin": (1,1), "ecdf": (1,1),
        "bar": (1,1), "pie": (1,1), "donut": (1,1), "pareto": (1,1),
        "scatter": (2,2), "bubble": (3,3), "heatmap": (2,3),
        "line": (1,2), "area": (1,2), "group_bar": (2,2), "group_box": (2,2),
        "stacked_bar": (2,2), "grouped_bar": (2,2),
    }
    lo, hi = limits[kind]
    if columns and not lo <= len(columns) <= hi:
        raise ValueError(f"That chart needs {lo}" + (f"–{hi}" if hi != lo else "") + " suitable column(s).")
    return ds, kind, columns
