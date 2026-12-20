
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(
    api_key=api_key,
    http_options={"timeout": 30000}
) if api_key else None


conversation_history = []


def ask_ai(question,dataset_summary,analysis_results):

    if client is None:
        print("Gemini API key not found. Check your .env file.")
        return

    prompt = f"""
    You are an AI Data Analysis Assistant.

    Answer the user's question using the dataset information and Python analysis results.

IMPORTANT RULES:

1. Use Python Analysis Results as the source of truth for numerical answers.
2. Never invent or estimate numerical results.
3. If the requested calculation is not available, clearly say it is not available.
4. Do not claim that Python performed an analysis unless its result is provided.
5. Explain results in simple language.
6. Use previous conversation history when relevant.

    DATASET INFORMATION:
    {dataset_summary}

    PYTHON ANALYSIS RESULTS:
{analysis_results}

    PREVIOUS CONVERSATION:
    {conversation_history}

    CURRENT QUESTION:
    {question}

    Give a clear and simple answer.
    """

    try:
        print("\nGemini is processing your question...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={"max_output_tokens": 300}
        )

        answer = response.text

        print("\n----- AI RESPONSE -----")
        print(answer)

        conversation_history.append({
            "question": question,
            "answer": answer
        })

    except Exception as error:
        print("Gemini error:", error)


def summarize_conversation():

    if not conversation_history:
        print("\nNo questions were asked in this session.")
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

        print("\n===== CONVERSATION SUMMARY =====")
        print(response.text)

    except Exception as error:
        print("Summary error:", error)
