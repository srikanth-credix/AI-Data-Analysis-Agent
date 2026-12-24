import json
import os
import re
import shutil
import time
import uuid
import math
from filelock import FileLock
from pathlib import Path
from contextlib import contextmanager

from flask import Flask, render_template, request, jsonify, abort, send_from_directory, url_for
from werkzeug.utils import secure_filename

from data_analyzer import load_dataset
from ai_assistant import ask_ai
from analysis_engine import (
    calculate_basic_statistics, analyze_correlation, analyze_data_quality,
    analyze_columns, analyze_grouped_data,
)
from visualizer import generate_charts
from chart_requests import explicit_chart, resolve_request


app = Flask(__name__)
ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls"}
MAX_FILES = 3
MAX_TOTAL_SIZE = 50 * 1024 * 1024
MAX_PRIVATE_STORAGE = 120 * 1024 * 1024
MAX_EXTRA_CHARTS = 20
TTL_SECONDS = 2 * 60 * 60
app.config["MAX_CONTENT_LENGTH"] = MAX_TOTAL_SIZE + (1024 * 1024)
app.config["PRIVATE_STORAGE"] = str(Path(app.instance_path) / "datasets")
COOKIE = "dataquix_owner"
TOKEN = re.compile(r"^[a-f0-9]{32}$")


def token(value):
    return isinstance(value, str) and TOKEN.fullmatch(value)


def owner_id():
    owner = request.cookies.get(COOKIE)
    return owner if token(owner) else None


def set_owner(response, owner):
    response.set_cookie(COOKIE, owner, httponly=True, samesite="Strict",
                        secure=request.is_secure, max_age=TTL_SECONDS)
    return response


def storage_root():
    root = Path(app.config["PRIVATE_STORAGE"])
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    return root


@contextmanager
def storage_lock():
    # One writer at a time across workers; cap expensive plotting and disk use.
    root = storage_root()
    with FileLock(str(root / ".lock")):
        yield root


def cleanup(root):
    now = time.time()
    for owner in root.iterdir():
        if not owner.is_dir() or not token(owner.name):
            continue
        for batch in owner.iterdir():
            if batch.is_dir() and token(batch.name) and now - batch.stat().st_mtime >= TTL_SECONDS:
                shutil.rmtree(batch, ignore_errors=True)
        if not any(owner.iterdir()):
            owner.rmdir()


def usage(root):
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def batch_path(batch_id):
    owner = owner_id()
    if not owner or not token(batch_id):
        return None
    batch = storage_root() / owner / batch_id
    if not batch.is_dir() or time.time() - batch.stat().st_mtime >= TTL_SECONDS:
        return None
    return batch


def json_safe(value):
    """Replace undefined numeric statistics with null for browser JSON parsing."""
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def chart_url(batch, dataset, path):
    return url_for("private_graph", batch_id=batch, dataset_id=dataset,
                   filename=Path(path).name)


@app.after_request
def no_cache_private(response):
    if request.path in {"/upload", "/chat"}:
        response.headers["Cache-Control"] = "private, no-store"
    return response


@app.route("/")
def home():
    response = app.make_response(render_template("index.html"))
    return set_owner(response, owner_id() or uuid.uuid4().hex)


@app.route("/upload", methods=["POST"])
def upload_files():
    files = [file for file in request.files.getlist("files") if file.filename]
    if not files or len(files) > MAX_FILES:
        return jsonify(error="Please select 1–3 files."), 400
    for file in files:
        if "." not in file.filename or file.filename.rsplit(".", 1)[1].lower() not in ALLOWED_EXTENSIONS:
            return jsonify(error=f"Unsupported file format: {file.filename}"), 400
    owner = owner_id() or uuid.uuid4().hex
    batch_id = uuid.uuid4().hex
    with storage_lock() as root:
        cleanup(root)
        if usage(root) + MAX_TOTAL_SIZE > MAX_PRIVATE_STORAGE:
            return jsonify(error="Temporary storage is busy. Try again later."), 503
        batch = root / owner / batch_id
        batch.mkdir(parents=True, mode=0o700)
        try:
            total_size = 0
            results = []
            metadata = []
            for file in files:
                dataset_id = uuid.uuid4().hex
                folder = batch / dataset_id
                folder.mkdir(mode=0o700)
                extension = file.filename.rsplit(".", 1)[1].lower()
                source = folder / ("source." + extension)
                file.save(source)
                total_size += source.stat().st_size
                if total_size > MAX_TOTAL_SIZE:
                    raise ValueError("Combined upload size cannot exceed 50 MB.")
                data = load_dataset(str(source))
                if data is None or data.empty:
                    raise ValueError(f"{file.filename} contains no usable data.")
                name = secure_filename(file.filename) or "dataset." + extension
                columns = [str(column) for column in data.columns]
                data.columns = columns
                chart_paths = generate_charts(data, output_dir=str(folder / "charts"))
                correlation = analyze_correlation(data)
                if hasattr(correlation, "to_dict"):
                    correlation = correlation.to_dict()
                results.append({
                    "dataset_id": dataset_id, "filename": name,
                    "rows": int(len(data)), "columns_count": int(len(columns)),
                    "columns": columns,
                    "preview": data.head(5).fillna("").to_dict(orient="records"),
                    "data_types": data.dtypes.astype(str).to_dict(),
                    "statistics": calculate_basic_statistics(data),
                    "data_quality": analyze_data_quality(data),
                    "column_analysis": analyze_columns(data),
                    "correlation": correlation,
                    "grouped_analysis": analyze_grouped_data(data),
                    "charts": [chart_url(batch_id, dataset_id, path) for path in chart_paths],
                })
                metadata.append({"dataset_id": dataset_id, "filename": name,
                                 "columns": columns, "source": source.name})
            (batch / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
            if usage(root) > MAX_PRIVATE_STORAGE:
                raise ValueError("Temporary storage limit reached. Try again later.")
            response = jsonify(message="Files uploaded and analyzed successfully.",
                               batch_id=batch_id, total_files=len(results),
                               total_size_mb=round(total_size / (1024 * 1024), 2), results=json_safe(results))
            return set_owner(response, owner)
        except ValueError as error:
            shutil.rmtree(batch, ignore_errors=True)
            return jsonify(error=str(error)), 400
        except Exception:
            shutil.rmtree(batch, ignore_errors=True)
            app.logger.exception("Upload processing failed")
            return jsonify(error="Could not analyze the uploaded files."), 400


@app.route("/graphs/<batch_id>/<dataset_id>/<filename>")
def private_graph(batch_id, dataset_id, filename):
    batch = batch_path(batch_id)
    if batch is None or not token(dataset_id) or not filename.endswith(".png"):
        abort(404)
    response = send_from_directory(batch / dataset_id / "charts", filename, max_age=0)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.errorhandler(413)
def file_too_large(error):
    return jsonify(error="Upload request is too large. Maximum combined file size is 50 MB."), 413


def requested_chart(parsed, batch_id):
    with storage_lock() as root:
        cleanup(root)
        batch = batch_path(batch_id)
        if batch is None:
            return jsonify(error="Your dataset is unavailable or expired. Upload it again."), 404
        datasets = json.loads((batch / "metadata.json").read_text(encoding="utf-8"))
        dataset, kind, columns = resolve_request(parsed, datasets)
        folder = batch / dataset["dataset_id"]
        chart_folder = folder / "charts"
        if len(list(chart_folder.glob("extra_*.png"))) >= MAX_EXTRA_CHARTS:
            return jsonify(error="This dataset has reached its 20 additional graph limit. Re-upload to start again."), 400
        if usage(root) >= MAX_PRIVATE_STORAGE:
            return jsonify(error="Temporary storage is full. Try again later."), 503
        data = load_dataset(str(folder / dataset["source"]))
        if data is None:
            raise ValueError("Could not reload the dataset. Upload it again.")
        data.columns = [str(column) for column in data.columns]
        if columns:
            data = data[columns]
        paths = generate_charts(data, str(chart_folder), chart_type=kind,
                                prefix="extra_" + uuid.uuid4().hex + "_",
                                strict_columns=bool(columns))
        if not paths:
            raise ValueError("This chart needs different or more usable columns. Try specifying suitable column names.")
        if usage(root) > MAX_PRIVATE_STORAGE:
            for path in paths:
                Path(path).unlink(missing_ok=True)
            return jsonify(error="Temporary storage limit reached. Try again later."), 503
        return jsonify(answer=f"Generated your {kind.replace('_', ' ')} graph for {dataset['filename']}.",
                       graph={"dataset_id": dataset["dataset_id"], "type": kind,
                              "url": chart_url(batch_id, dataset["dataset_id"], paths[0])})


@app.route("/chat", methods=["POST"])
def chat():
    try:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("question"), str):
            return jsonify(error="Please enter a question."), 400
        question = payload["question"].strip()
        if not question or len(question) > 2000:
            return jsonify(error="Please enter a question of up to 2,000 characters."), 400
        parsed = explicit_chart(question)
        if parsed:
            return requested_chart(parsed, payload.get("batch_id"))
        if batch_path(payload.get("batch_id")) is None:
            return jsonify(error="Your dataset is unavailable or expired. Upload it again."), 404
        # History belongs to this page, never the global CLI conversation.
        history = payload.get("history", [])
        if not isinstance(history, list):
            history = []
        history = [{"question": item["question"][:2000], "answer": item["answer"][:4000]}
                   for item in history[-8:] if isinstance(item, dict)
                   and isinstance(item.get("question"), str) and isinstance(item.get("answer"), str)]
        answer = ask_ai(question, payload.get("dataset_summary", ""),
                        payload.get("analysis_results", {}), history=history)
        return jsonify(answer=answer)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except Exception:
        app.logger.exception("Chat processing failed")
        return jsonify(error="Could not process your request."), 500


if __name__ == "__main__":
    app.run(debug=True)
