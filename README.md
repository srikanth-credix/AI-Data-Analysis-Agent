# AI Data Analysis Agent

A Python-based AI Data Analysis Agent that helps users explore and understand CSV datasets through natural language questions using Google Gemini AI.

## Features

- CSV dataset loading using Pandas.
- Dataset information and statistical analysis.
- Missing value handling and duplicate removal.
- Categorical data analysis.
- Automatic data visualization using Matplotlib.
- AI-powered question answering using Google Gemini.
- Multiple questions in one conversation.
- Conversation summary when the session ends.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Google Gemini API
- python-dotenv

## Project Structure

```text
AI-Data-Analysis-Agent/
│
├── data/
│   └── sample.csv
├── output/
├── main.py
├── data_analyzer.py
├── ai_assistant.py
├── visualizer.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

1. Clone this repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate into the project folder:

```bash
cd AI-Data-Analysis-Agent
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

5. Install the required packages:

```bash
pip install -r requirements.txt
```

6. Create a `.env` file and add your Gemini API key:

```text
GEMINI_API_KEY=your_api_key_here
```

7. Run the project:

```bash
python main.py
```

## Usage

- Run the application.
- Load the sample CSV dataset.
- Ask questions about the dataset in natural language.
- Continue asking multiple questions.
- Type `exit` to generate a conversation summary and end the session.

## Future Improvements

- Excel dataset support.
- Advanced statistical analysis.
- Interactive dashboards.
- More data visualization options.
- Improved AI-based analytical insights.

## Author

Developed as a learning project to explore Python, Data Analysis and Generative AI.