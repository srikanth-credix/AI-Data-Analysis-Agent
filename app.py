
import os
import uuid

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from data_analyzer import load_dataset

from ai_assistant import (
    ask_ai,
    summarize_conversation,
    extract_ranking_request
)
from analysis_engine import (
    calculate_basic_statistics,
    analyze_correlation,
    analyze_data_quality,
    analyze_columns,
    analyze_grouped_data
)

from visualizer import generate_charts


app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls"}

MAX_FILES = 3
MAX_TOTAL_SIZE = 50 * 1024 * 1024

app.config["MAX_CONTENT_LENGTH"] = MAX_TOTAL_SIZE + (1024 * 1024)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_files():

    files = request.files.getlist("files")

    if not files or all(file.filename == "" for file in files):
        return jsonify({"error": "Please select at least one file."}), 400

    files = [file for file in files if file.filename]

    if len(files) > MAX_FILES:
        return jsonify({"error": "Maximum 3 files are allowed."}), 400

    for file in files:
        if not allowed_file(file.filename):
            return jsonify({
                "error": f"Unsupported file format: {file.filename}"
            }), 400

    saved_paths = []

    try:

        for file in files:

            original_name = secure_filename(file.filename)
            extension = original_name.rsplit(".", 1)[1].lower()

            unique_name = f"{uuid.uuid4().hex}.{extension}"

            file_path = os.path.join(UPLOAD_FOLDER, unique_name)

            file.save(file_path)

            saved_paths.append(file_path)

        total_size = sum(
            os.path.getsize(path) for path in saved_paths
        )

        if total_size > MAX_TOTAL_SIZE:
            raise ValueError("Combined upload size cannot exceed 50 MB.")

        results = []

        for file_path, original_file in zip(saved_paths, files):

            data = load_dataset(file_path)

            if data is None or data.empty:
                raise ValueError(
                    f"{original_file.filename} contains no usable data."
                )

            # Create a separate folder for each dataset.
            dataset_id = uuid.uuid4().hex

            chart_folder = os.path.join(
                app.static_folder,
                "generated",
                dataset_id
            )

            # Generate charts.
            chart_paths = generate_charts(
                data,
                output_dir=chart_folder
            )

            chart_urls = [
                os.path.relpath(
                    path, app.static_folder
                ).replace("\\", "/")
                for path in chart_paths
            ]

            # Run existing analysis functions.
            statistics = calculate_basic_statistics(data)

            data_quality = analyze_data_quality(data)

            column_analysis = analyze_columns(data)

            correlation = analyze_correlation(data)

            if hasattr(correlation, "to_dict"):
                correlation = correlation.to_dict()

            grouped_analysis = analyze_grouped_data(data)

            # Store results for this dataset.
            results.append({
                "filename": secure_filename(original_file.filename),
                "rows": int(len(data)),
                "columns_count": int(len(data.columns)),
                "columns": [str(column) for column in data.columns],
                "preview": data.head(5).fillna("").to_dict(orient="records"),
                "data_types": data.dtypes.astype(str).to_dict(),
                "statistics": statistics,
                "data_quality": data_quality,
                "column_analysis": column_analysis,
                "correlation": correlation,
                "grouped_analysis": grouped_analysis,
                "charts": chart_urls
            })

        return jsonify({
            "message": "Files uploaded and analyzed successfully.",
            "total_files": len(results),
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "results": results
        })

    except Exception as error:

        return jsonify({"error": str(error)}), 400

    finally:

        for path in saved_paths:
            if os.path.exists(path):
                os.remove(path)


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "Upload request is too large. Maximum combined file size is 50 MB."
    }), 413


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json() or {}

        question = data.get("question", "").strip()
        dataset_summary = data.get("dataset_summary", "")
        analysis_results = data.get("analysis_results", {})

        if not question:
            return jsonify({"error": "Please enter a question."}), 400

        # Debugging
        print("QUESTION:", question)
        print("DATASET SUMMARY:", dataset_summary)
        print("ANALYSIS RESULTS:", analysis_results)

        answer = ask_ai(
            question,
            dataset_summary,
            analysis_results
        )

        return jsonify({"answer": answer})

    except Exception as error:
        print("CHAT ERROR:", error)
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=True)
