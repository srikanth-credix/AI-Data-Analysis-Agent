
from visualizer import generate_charts

from analysis_engine import (
    calculate_basic_statistics,
    analyze_correlation,
    analyze_data_quality,
    analyze_columns,
    analyze_grouped_data
)

from data_analyzer import (
    load_dataset,
    analyze_dataset,
    analyze_categories,
    clean_dataset,
    build_dataset_summary
)

from ai_assistant import ask_ai, summarize_conversation


print("===== AI DATA ANALYSIS AGENT =====")

file_path = input("\nEnter your dataset file path: ").strip()

data = load_dataset(file_path)


if data is not None:

    # Dataset information
    analyze_dataset(data)

    # Category analysis
    analyze_categories(data)

    # Data cleaning
    data = clean_dataset(data)

    # Data quality analysis
    quality_results = analyze_data_quality(data)

    print("\n----- DATA QUALITY ANALYSIS -----")
    print(quality_results)

    print("\n===== PYTHON ANALYSIS ENGINE =====")

    # Basic statistics
    statistics = calculate_basic_statistics(data)

    # Automatic column detection
    column_results = analyze_columns(data)

    # Grouped data analysis
    grouped_results = analyze_grouped_data(data)

    print("\n----- GROUPED DATA ANALYSIS -----")
    print(grouped_results)

    print("\n----- AUTOMATIC COLUMN DETECTION -----")
    print(column_results)

    # Correlation analysis
    correlation_results = analyze_correlation(data).to_dict()

    # Department analysis temporarily disabled
    department_results = {}

    # Combine all Python analysis results
    analysis_results = {
        "statistics": statistics,
        "department_average_salary": department_results,
        "grouped_analysis": grouped_results,
        "correlation": correlation_results,
        "data_quality": quality_results,
        "column_information": column_results
    }

    print("\n----- COMPLETE ANALYSIS RESULTS -----")
    print(analysis_results)

    print("\n----- CORRELATION ANALYSIS -----")
    print(analyze_correlation(data))

    # Generate charts
    generate_charts(data)

    # Dataset summary for Gemini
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

        ask_ai(question, summary, analysis_results)

else:

    print("Unable to process the dataset.")
