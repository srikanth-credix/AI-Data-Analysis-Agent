
import os
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key not found. Check your .env file.")
    client = None

else:
    client = genai.Client(
        api_key=api_key,
        http_options={"timeout": 30000}
    )


conversation_history = []


def ask_ai(question, dataset_summary, analysis_results):

    if client is None:
        print("Gemini client is unavailable.")
        return

    prompt = f"""
    You are an intelligent AI Data Analysis Assistant.

    Your job is to understand the user's questions about a dataset
    and provide accurate, meaningful and easy-to-understand answers.

IMPORTANT RULES:

1. Use Python Analysis Results as the source of truth for numerical answers.
2. Never invent, guess or estimate numerical results.
3. If a required calculation is unavailable, clearly explain that.
4. Do not claim Python performed an analysis unless its result is provided.
5. Explain technical results in simple language.
6. Use previous conversation history when relevant.
7. Understand different ways users may ask the same question.
8. Identify the relevant dataset columns before answering.
9. For comparison questions, compare the relevant available values.
10. For ranking questions, use the available grouped or statistical results.
11. For general insight questions, identify meaningful patterns from
the provided dataset and analysis results.
12. Clearly distinguish between correlation and causation.
13. Do not make unsupported predictions.
14. Keep answers structured and avoid unnecessary explanations.

QUESTION HANDLING:

- Statistics questions: Use the basic statistical results.
- Department or category questions: Use grouped analysis.
- Relationship questions: Use correlation results.
- Data quality questions: Use data quality results.
- Column questions: Use automatic column detection.
- Ranking questions: Use available numerical and grouped results.
- General questions: Use dataset information and available analysis.

    DATASET INFORMATION:
    {dataset_summary}

    PYTHON ANALYSIS RESULTS:
    {analysis_results}

    PREVIOUS CONVERSATION:
    {conversation_history}

    CURRENT QUESTION:
    {question}

    Provide a clear, accurate and simple answer.
    """

    try:
        print("\nGemini is processing your question...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={"max_output_tokens": 300}
        )

        if not response or not response.text:
            print("Gemini returned an empty response.")
            return

        answer = response.text

        print("\n----- AI RESPONSE -----")
        print(answer)

        conversation_history.append({
            "question": question,
            "answer": answer
        })

    except errors.APIError as error:
        print(f"Gemini API Error: {error}")

    except Exception as error:
        print(f"Unexpected Error: {error}")


def summarize_conversation():

    if not conversation_history:
        print("\nNo questions were asked in this session.")
        return

    if client is None:
        print("Gemini client is unavailable. Cannot generate summary.")
        return

    prompt = f"""
    Summarize this AI Data Analysis conversation.

    Include:
    1. Questions asked by the user.
    2. Important answers and findings.
    3. Main topics discussed.

    CONVERSATION:
    {conversation_history}

    Keep the summary simple and clear.
    """

    try:
        print("\nGenerating your conversation summary...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={"max_output_tokens": 500}
        )

        if not response or not response.text:
            print("Gemini returned an empty summary.")
            return

        print("\n===== CONVERSATION SUMMARY =====")
        print(response.text)

    except errors.APIError as error:
        print(f"Summary API Error: {error}")

    except Exception as error:
        print(f"Unexpected Summary Error: {error}")


def extract_ranking_request(question, dataset_summary):

    if client is None:
        print("Gemini client is unavailable.")
        return '{"is_ranking": false}'

    prompt = f"""
    Identify whether the user is requesting a ranking from the dataset.

    Dataset:
    {dataset_summary}

    User question:
    {question}

    Return ONLY valid JSON.

    For employee ranking:
    {{
        "is_ranking": true,
        "ranking_type": "employee",
        "column": "Salary",
        "count": 3,
        "ascending": false
    }}

    For department ranking:
    {{
        "is_ranking": true,
        "ranking_type": "department",
        "department_column": "Department",
        "target_column": "Salary",
        "metric": "mean",
        "count": 3,
        "ascending": false
    }}

    For non-ranking requests:
    {{
        "is_ranking": false
    }}

    Rules:
    - Highest or top means ascending=false.
    - Lowest or bottom means ascending=true.
    - Employee ranking uses a numerical column.
    - Department ranking uses a categorical department column.
    - Average salary means metric="mean".
    - Total salary means metric="sum".
    - Employee count means metric="count".
    - For employee count, target_column should be null.
    - If no count is specified, use 3.
    - Count must be a positive integer.
    - Do not invent column names.
    - Return only valid JSON.
    """

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if not response or not response.text:
            print("Gemini returned an empty ranking response.")
            return '{"is_ranking": false}'

        return response.text

    except errors.APIError as error:
        print(f"Ranking API Error: {error}")
        return '{"is_ranking": false}'

    except Exception as error:
        print(f"Unexpected Ranking Error: {error}")
        return '{"is_ranking": false}'
