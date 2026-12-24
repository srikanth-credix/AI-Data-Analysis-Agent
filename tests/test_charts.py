import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pandas as pd
from app import app
from visualizer import BASIC_CHARTS, CHART_TYPES

DF = pd.DataFrame({
    "Date": pd.date_range("2025-01-01", periods=30).strftime("%Y-%m-%d"),
    "Region": ["North", "South", "East"] * 10,
    "Product": ["A", "B", "A", "B", "C"] * 6,
    "Sales": list(range(10, 40)),
    "Profit": [i * 2 + i % 3 for i in range(30)],
    "Quantity": [i % 9 + 1 for i in range(30)],
    "Constant": [5] * 30,
})

def upload(client, name="sales.csv", df=DF):
    return client.post("/upload", data={"files": (io.BytesIO(df.to_csv(index=False).encode()), name)},
                       content_type="multipart/form-data")

class GraphTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app.config.update(TESTING=True, PRIVATE_STORAGE=self.tmp.name)
        self.client = app.test_client()
        self.result = upload(self.client)
        self.assertEqual(self.result.status_code, 200, self.result.get_data(as_text=True))
        self.batch = self.result.json["batch_id"]
        self.dataset = self.result.json["results"][0]

    def tearDown(self):
        self.tmp.cleanup()

    def ask(self, question, client=None, **more):
        return (client or self.client).post("/chat", json={
            "question": question, "batch_id": self.batch, **more})

    def test_default_and_all_chart_types(self):
        self.assertEqual(len(self.dataset["charts"]), 5)
        for kind in BASIC_CHARTS:
            self.assertTrue(any("/" in url and f"_{kind}_" in url for url in self.dataset["charts"]), kind)
        cases = {
            "bar": "bar chart for Region", "line": "line chart for Sales by Date",
            "pie": "pie chart for Region", "histogram": "histogram for Sales",
            "scatter": "scatter plot for Sales and Profit", "boxplot": "boxplot for Sales",
            "violin": "violin plot for Sales", "ecdf": "ECDF for Sales",
            "donut": "donut chart for Region", "pareto": "Pareto chart for Region",
            "heatmap": "correlation heatmap for Sales and Profit",
            "bubble": "bubble chart for Sales and Profit and Quantity",
            "group_bar": "mean bar chart for Sales by Region",
            "group_box": "grouped box plot for Sales by Region",
            "stacked_bar": "stacked bar chart for Region and Product",
            "grouped_bar": "grouped bar chart for Region and Product",
            "area": "area chart for Sales by Date",
        }
        self.assertEqual(set(cases), set(CHART_TYPES))
        with patch("app.ask_ai", side_effect=AssertionError("chart called Gemini")):
            urls = set(self.dataset["charts"])
            for kind, phrase in cases.items():
                with self.subTest(kind=kind):
                    result = self.ask("Generate a " + phrase)
                    self.assertEqual(result.status_code, 200, result.get_data(as_text=True))
                    graph = result.json["graph"]
                    self.assertEqual(graph["type"], kind)
                    self.assertNotIn(graph["url"], urls)
                    urls.add(graph["url"])
                    image = self.client.get(graph["url"])
                    self.assertEqual(image.status_code, 200)
                    self.assertTrue(image.data.startswith(b"\x89PNG"))
                    image.close()
        self.assertEqual(len(urls), 22)

    def test_invalid_requests_and_isolation(self):
        for phrase in ("Generate a boxplot for Missing", "Generate scatter plot for Sales",
                       "Generate a line chart for Region", "Generate a box plot for Region",
                       "Generate a pie chart for Sales", "Generate boxplot and histogram"):
            self.assertEqual(self.ask(phrase).status_code, 400, phrase)
        other = app.test_client()
        self.assertEqual(other.get(self.dataset["charts"][0]).status_code, 404)
        self.assertEqual(self.ask("Generate boxplot", client=other).status_code, 404)
        self.assertEqual(self.ask("Generate boxplot", batch_id="../bad").status_code, 404)

    def test_gemini_route_and_history(self):
        with patch("app.ask_ai", return_value="Mock answer") as mock:
            answer = self.ask("What is the mean Sales?", history=[{"question":"previous", "answer":"answer"}])
            self.assertEqual(answer.json["answer"], "Mock answer")
            self.assertEqual(mock.call_args.kwargs["history"][0]["question"], "previous")
            self.ask("Explain a box plot")
            self.assertEqual(mock.call_args.kwargs["history"], [])

    def test_multi_dataset(self):
        result = self.client.post("/upload", data={"files": [
            (io.BytesIO(DF.to_csv(index=False).encode()), "sales.csv"),
            (io.BytesIO(DF.to_csv(index=False).encode()), "gpu.csv")]}, content_type="multipart/form-data")
        batch = result.json["batch_id"]
        self.assertEqual(self.ask("Generate boxplot for Sales", batch_id=batch).status_code, 400)
        graph = self.ask("Generate boxplot for Sales in gpu.csv", batch_id=batch)
        self.assertEqual(graph.status_code, 200, graph.get_data(as_text=True))
        self.assertEqual(graph.json["graph"]["dataset_id"], result.json["results"][1]["dataset_id"])

    def test_sparse_and_expired(self):
        sparse = upload(self.client, "small.csv", pd.DataFrame({"Value": [1, 2, 3]}))
        self.assertEqual(len(sparse.json["results"][0]["charts"]), 1)
        expired = next(p for p in Path(self.tmp.name).glob("*/*") if p.name == self.batch)
        os.utime(expired, (1, 1))
        self.assertEqual(self.ask("Generate boxplot").status_code, 404)
        self.assertFalse(expired.exists())

if __name__ == "__main__":
    unittest.main()
