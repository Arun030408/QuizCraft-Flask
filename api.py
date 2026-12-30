def convert_api_questions(data):
    """Convert trivia API JSON into QuizCraft question format."""

    questions = []

    if not isinstance(data, dict):
        return questions

    results = data.get("results", [])

    if not isinstance(results, list):
        return questions

    for item in results:
        if not isinstance(item, dict):
            continue

        question_text = item.get("question")
        correct_answer = item.get("correct_answer")

        if not question_text or not correct_answer:
            continue

        choices = []

        if item.get("type") == "multiple":
            incorrect = item.get("incorrect_answers", [])

            if not isinstance(incorrect, list):
                incorrect = []

            options = list(incorrect) + [correct_answer]

            choices = [
                f"{chr(65 + index)}) {option}"
                for index, option in enumerate(options)
            ]

        questions.append({
            "text": question_text,
            "answer": correct_answer,
            "choices": choices
        })

    return questions