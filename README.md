
# QuizCraft — Dark Learning Dashboard

QuizCraft is a Flask-based interactive quiz application designed to make learning and self-assessment easier through quiz decks, answer reviews, and performance tracking.

## Features

### 1. Learning Dashboard
- Professional dark-themed interface.
- Responsive dashboard layout.
- Quiz decks loaded from JSON.
- Learner name entry before starting a quiz.

### 2. Quiz System
- Multiple-choice questions.
- Text-based questions.
- One question displayed at a time.
- Automatic answer checking.
- Session-based score tracking.
- Question progress indicator.

### 3. Results and Answer History
- Final score and percentage.
- Correct and incorrect answer review.
- Correct answers displayed for mistakes.
- Permanent answer history for completed quizzes.
- Learner name and previous attempt tracking.

### 4. Statistics
- Total quiz attempts.
- Personal best score.
- Recent quiz results.
- Performance tracking.

### 5. API Question Conversion
- Converts trivia API JSON responses into QuizCraft question format.
- Supports multiple-choice question conversion.
- Validates input structure before conversion.
- Includes automated tests using sample JSON data.

## Technologies Used

- Python 3
- Flask
- HTML5
- CSS3
- JavaScript
- JSON
- Pytest

## Project Structure

```text
QuizCraft_Dark_Dashboard/
│
├── app.py
├── api.py
├── decks.json
├── progress.json
├── test_app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
└── templates/
    ├── base.html
    ├── index.html
    ├── play.html
    ├── result.html
    ├── stats.html
    └── history.html
```

## Installation

### 1. Install dependencies

Open PowerShell inside the project folder.

```powershell
python -m pip install -r requirements.txt
```

If Python is not recognized, use:

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m pip install -r requirements.txt
```

### 2. Run the application

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m flask --app app run --debug
```

### 3. Open the application

Visit:

http://127.0.0.1:5000

## Running Automated Tests

Run:

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m pytest -v
```

### Test Coverage

The project currently includes four automated tests:

1. Answer checking with different capitalization and spacing.
2. Multiple-choice answer validation.
3. Quiz deck loading.
4. API JSON question conversion.

Latest test result:

```text
4 passed
```

## Adding Quiz Questions

Open `decks.json` and add a new deck using this structure:

```json
{
  "Example Deck": [
    {
      "text": "What does HTML stand for?",
      "answer": "HyperText Markup Language",
      "choices": [
        "A) HyperText Markup Language",
        "B) HighText Machine Language",
        "C) Home Tool Markup Language"
      ]
    }
  ]
}
```

The `text` and `answer` fields are required. The `choices` field is optional.

## Data Storage

- `decks.json` stores quiz questions.
- `progress.json` stores completed quiz attempts and answer history.
- Flask sessions maintain current quiz progress.

## Future Enhancements

- Document-based quiz generation.
- Topic-based question discovery.
- Flashcard learning mode.
- Mixed question formats.
- Diagram-based questions.
- Advanced learning analytics.
- Online trivia question fetching and integration.

## Project Status

Implemented:
- Flask quiz application.
- Interactive quiz sessions.
- Answer checking and review.
- Persistent quiz history.
- Statistics dashboard.
- API JSON conversion.
- Four passing automated tests.

## Future Development

Additional learning features and integrations are planned for future development.

---

**QuizCraft — Learn. Practice. Improve.**
