import json
from visualizer import generate_charts

from analysis_engine import (
    calculate_basic_statistics,
    analyze_correlation,
    analyze_data_quality,
    analyze_columns,
    analyze_grouped_data,
    analyze_ranking,
    analyze_department_ranking,
)

from data_analyzer import (
    load_dataset,
    analyze_dataset,
    analyze_categories,
    clean_dataset,
    build_dataset_summary
)

from ai_assistant import (
    ask_ai,
    summarize_conversation,
    extract_ranking_request
)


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

        analysis_results.pop("ranking_results", None)

        ranking_request = extract_ranking_request(question, summary)

        try:

            ranking_request = ranking_request.strip()

            if ranking_request.startswith("```"):
                ranking_request = ranking_request.replace("```json", "")
                ranking_request = ranking_request.replace("```", "").strip()

            ranking_details = json.loads(ranking_request)

            if ranking_details.get("is_ranking"):

                ranking_type = ranking_details.get("ranking_type")
                count = ranking_details.get("count", 3)
                ascending = ranking_details.get("ascending", False)

                if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
                    raise ValueError("Ranking count must be a positive integer.")

                if not isinstance(ascending, bool):
                    raise ValueError("Invalid ranking order.")

                if ranking_type == "employee":

                    column = ranking_details.get("column")

                    if not isinstance(column, str) or column not in data.columns:
                        raise ValueError("Invalid ranking column.")

                    ranking_results = analyze_ranking(
                        data,
                        column,
                        top_n=count,
                        ascending=ascending
                    )

                elif ranking_type == "department":

                    department_column = ranking_details.get("department_column")
                    target_column = ranking_details.get("target_column")
                    metric = ranking_details.get("metric")

                    if not isinstance(department_column, str) or department_column not in data.columns:
                        raise ValueError("Invalid department column.")

                    if metric not in ["mean", "sum", "count"]:
                        raise ValueError("Invalid ranking metric.")

                    if metric != "count":
                        if not isinstance(target_column, str) or target_column not in data.columns:
                            raise ValueError("Invalid target column.")

                    ranking_results = analyze_department_ranking(
                        data,
                        department_column,
                        target_column,
                        metric=metric,
                        top_n=count,
                        ascending=ascending
                    )

                else:
                    raise ValueError("Unknown ranking type.")

                print("\n----- PYTHON RANKING RESULTS -----")
                print(ranking_results)

                analysis_results["ranking_results"] = ranking_results

            ask_ai(question, summary, analysis_results)

        except (json.JSONDecodeError, TypeError, ValueError) as error:

            print("Unable to process ranking request:", error)
