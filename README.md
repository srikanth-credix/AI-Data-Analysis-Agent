# DataQuix AI – AI-Powered Data Analysis Agent

An AI-powered data analysis web application that helps users explore, analyze, and understand datasets through automated analysis and natural language questions using Google Gemini AI.

🌐 **Live Website (PythonAnywhere):** https://srikanth17.pythonanywhere.com/

**Alternative deployment (Render):** https://ai-data-analysis-agent-2.onrender.com

## Features

- Upload CSV and Excel datasets.
- Support multiple file uploads (up to 3 files, with a combined limit of 50 MB).
- Automated dataset analysis using Pandas.
- Statistical summaries and data insights.
- Missing value and data quality analysis.
- Duplicate-row detection.
- Categorical and grouped data analysis.
- Automatic generation of at most five relevant basic graphs per dataset: bar, line, pie, histogram and scatter. All 17 chart types and variants remain available on demand through chat.
- Responsive, compact two-column graph gallery for desktop, tablet, and mobile browsers.
- Tap or click any graph to view its original full-resolution image.
- Graph-only dashboard: raw JSON and dataset previews are kept out of the user interface.
- AI-powered question answering using Google Gemini.
- Interactive chat assistant for asking questions about datasets.
- Natural language queries for exploring data.

## Supported Visualizations

| Purpose | Chart types |
| --- | --- |
| Category comparisons | Horizontal bar, mean comparison bar, grouped bar, stacked bar |
| Proportions | Pie, donut |
| Distributions | Histogram, box plot, violin plot, cumulative distribution (ECDF), grouped box plot |
| Relationships | Scatter, bubble, correlation heatmap |
| Trends | Line, area |
| Frequency and ranking | Pareto |

Only suitable basic charts are rendered automatically, at most one per type. Pie/donut charts show category frequencies, line/area graphs use daily mean values (or record counts if no numerical measure is available), and bar charts show category counts. A mean comparison bar chart is available for a numeric measure by category. High-cardinality categories and invalid or constant measurements are skipped when unsuitable. Point-based plots may be sampled to 2,000 points.

### Request additional graphs in chat

- `Generate a box plot for Salary`
- `Generate a scatter plot for Revenue and Profit`
- `Generate a grouped bar chart for Region and Product in sales.csv`
- `Generate a correlation heatmap`

Use exact column names and, if multiple files were uploaded, include the dataset filename. Request one graph at a time; an incompatible or unknown column produces a helpful error. The requested graph is appended to its dataset gallery, scrolled into view, focused and briefly highlighted. Existing graph cards remain. These explicit requests use Python locally (no Gemini API call); ordinary analysis questions still use Gemini.

## Latest improvements

- Limited automatic rendering to five basic charts; advanced charts are generated only on explicit request.
- Added private temporary dataset/graph storage and browser-isolated chat history.
- Appended requested graphs to the existing gallery with automatic scrolling, focus and highlighting.

- Deployed DataQuix AI to PythonAnywhere using the free hosting plan (Python 3.13).
- Configured Flask through WSGI, static file serving, and Gemini API credentials through a private `.env` file.

- Improved the responsive layout and kept the original DataQuix branding.
- Displayed two smaller graphs per row, including on narrow Android-sized screens.
- Removed raw JSON and previews from the dashboard while retaining analytical results for Gemini chat.
- Expanded the graph generator from histograms to 17 chart types and variants.
- Fixed a Pandas categorical-column selection compatibility issue.

## Technologies Used

- Python
- Flask
- Pandas
- NumPy
- Matplotlib
- Google Gemini API
- HTML
- CSS
- JavaScript
- Gunicorn
- python-dotenv

## Project Structure

```text
AI-Data-Analysis-Agent/
│
├── data/
│   ├── sample.csv
│   └── sample.xlsx
│
├── output/
│
├── static/
│   ├── style.css
│   ├── script.js
│   └── generated/
│
├── templates/
│   └── index.html
│
├── app.py
├── main.py
├── data_analyzer.py
├── analysis_engine.py
├── ai_assistant.py
├── visualizer.py
├── chart_requests.py
├── tests/
│   ├── test_charts.py
│   └── browser_test.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/srikanth-credix/AI-Data-Analysis-Agent.git
```

### 2. Navigate into the project folder

```bash
cd AI-Data-Analysis-Agent
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install the required packages

```bash
pip install -r requirements.txt
```

### 6. Configure the Gemini API key

Create a `.env` file in the project root directory:

```text
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual Google Gemini API key.

**Important:** Never upload your actual `.env` file or API key to GitHub.

### 7. Run the web application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Usage

1. Open Dataquix AI in your browser.
2. Upload CSV or Excel datasets.
3. Explore the automatically generated analysis and visualizations.
4. Tap or click a graph to open its full-size image, or ask questions about your datasets using the AI chat assistant.
5. Receive insights and answers through natural language interactions.

## Testing

Run the Python request/graph tests with `python -m unittest discover -s tests -p "test_*.py" -v`. For browser tests, install Playwright and Chromium and run `python tests/browser_test.py` (set `CHROMIUM_PATH` to the executable if needed).

The updated interface was tested using Chromium browser emulation at mobile, tablet and desktop widths, including 320px and 1440px. CSV and Excel uploads, automatic chart generation, the two-column gallery and full-size graph links were exercised locally. Chat integration was tested with a simulated Gemini response; a live API key is required for real AI responses.

Only upload data you are permitted to process. Ordinary Gemini chat may send dataset summaries and analytical results to Google. Explicit chart requests do not call Gemini. Uploaded files and generated images are stored under the private, ignored Flask instance directory, not under static files. Graph URLs require the same browser cookie; page-local chat history is reset on new upload. Batches expire after two hours; expired files are deleted opportunistically on the next upload or chart request. This is temporary browser isolation, not account authentication. Storage is limited to 120 MB across active batches and 20 additional chart requests per dataset. Free hosting is intended for small datasets, not confidential or production workloads.

## Deployment

### Primary deployment — PythonAnywhere

- Live application: https://srikanth17.pythonanywhere.com/
- Hosting: free plan, with no inactivity-based sleep; manual renewal is required every month.
- Runtime: Python 3.13, Flask via WSGI.
- Free-plan CPU, storage and outbound network restrictions apply. Continuous availability is not guaranteed.

To deploy a fresh copy on PythonAnywhere:

1. Clone the repository in a Bash console.
2. Create a Python 3.13 virtual environment and install `requirements.txt`.
3. Create a manually configured Python 3.13 web app and set its source directory, working directory and virtual environment.
4. Configure the WSGI file to add the project directory to `sys.path` and import `app` from `app.py` as `application`.
5. Map `/static/` to the project's static directory.
6. Create a private `.env` file containing `GEMINI_API_KEY`, enable HTTPS and reload the web app.
7. Test uploads, charts and Gemini responses with non-sensitive sample data.

### Updating an existing PythonAnywhere deployment

After the changes have been committed to GitHub, open Bash:

```bash
cd ~/AI-Data-Analysis-Agent
git status --short
git pull --ff-only origin main
# Activate the virtualenv already configured on the Web tab.
source ~/dataquixenv/bin/activate
python -m pip install -r requirements.txt
```

If your Web tab instead uses `~/dataquix313`, activate that environment. Keep the existing private `.env` file and WSGI settings. Review local tracked edits before pulling; never commit the API key. New generated images use the private Flask route. If old charts from prior versions remain under `static/generated/`, remove only those obsolete public images after verifying they are no longer needed. In the Web tab, reload the web app and upload a fresh non-sensitive dataset to test basic graphs, advanced graph requests, and ordinary Gemini chat. Old open pages must upload their datasets again.

Renew the free web app using the **Run until 1 month from today** button before its expiry date. No paid upgrade is required for renewal.

### Alternative deployment — Render

https://ai-data-analysis-agent-2.onrender.com

The existing Render deployment has not been changed as part of this documentation update.

## Future Improvements

- Advanced analytical capabilities.
- More interactive visualizations and chart selection controls.
- Improved AI-generated insights.
- Enhanced user experience.
- Additional data processing features.

## Author

Developed as my first AI Agent project to explore Python, Data Analysis, Generative AI, and Web Development.

**Learn. Try. Fail. Learn Again. Try Again.** 🚀

This project is a continuous learning journey, with more features and improvements planned as I gain experience.
