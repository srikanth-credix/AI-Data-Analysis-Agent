
from visualizer import generate_charts

from data_analyzer import (
    load_dataset,
    analyze_dataset,
    analyze_categories,
    clean_dataset,
    build_dataset_summary
)

from ai_assistant import ask_ai, summarize_conversation


print("===== AI DATA ANALYSIS AGENT =====")

file_path = "data/sample.csv"

data = load_dataset(file_path)


if data is not None:

    analyze_dataset(data)

    analyze_categories(data)

    data = clean_dataset(data)

    generate_charts(data)

    summary = build_dataset_summary(data)

    print("\n===== START YOUR DATA CONVERSATION =====")
    print("Ask questions about your dataset.")
    print("Type 'exit' to end the conversation.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":

            summarize_conversation()

            print("\nThank you for using AI Data Analysis Agent!")

            break

        if not question:

            print("Please enter a question.")

            continue

        ask_ai(question, summary)
