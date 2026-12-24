# DataQuix AI – AI-Powered Data Analysis Agent

An AI-powered data analysis web application that helps users explore, analyze, and understand datasets through automated analysis and natural language questions using Google Gemini AI.

🌐 **Live Website:** https://ai-data-analysis-agent-2.onrender.com

## Features

- Upload CSV and Excel datasets.
- Support multiple file uploads (up to 3 files, with a combined limit of 50 MB).
- Automated dataset analysis using Pandas.
- Statistical summaries and data insights.
- Missing value and data quality analysis.
- Duplicate-row detection.
- Categorical and grouped data analysis.
- Automatic graph generation using Matplotlib, with 17 chart types and variants selected according to the dataset.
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

Charts are generated only when their required data is available. Pie and donut charts use category frequencies rather than arbitrary numeric values, and time-series charts require usable dates. To limit processing time, the automatic gallery considers up to 3 numeric columns, 2 categorical columns and 2 date columns, with a maximum of 34 graphs per dataset. Large point-based plots may be sampled.

## Latest improvements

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

The updated interface was tested using Chromium browser emulation at mobile, tablet and desktop widths, including 320px and 1440px. CSV and Excel uploads, automatic chart generation, the two-column gallery and full-size graph links were exercised locally. Chat integration was tested with a simulated Gemini response; a live API key is required for real AI responses.

Only upload data you are permitted to process. The hosted application and Gemini integration may process dataset information and analysis results externally; session isolation and data-sharing controls are future improvements.

## Deployment

The application is deployed using **Render**.

🌐 Live Application: https://ai-data-analysis-agent-2.onrender.com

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
