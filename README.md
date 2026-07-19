# LangChain AI Playground

Streamlit app with four LangChain NLP tools powered by GPT-4o-mini and structured outputs. Each prediction is saved to a local SQLite database, and you can download the table as a CSV using pandas.

## Features

| Tool | Description | Database | Table | CSV export |
|------|-------------|----------|-------|------------|
| Review Sentiment | Labels a review as Positive, Negative, or Neutral | `review.db` | `reviews` | `reviews.csv` |
| News Classification | Maps a headline to a topic category | `news.db` | `newsheadline` | `newsheadline.csv` |
| Spam Detection | Classifies a message as Spam or Ham | `spam.db` | `spam_classifier` | `spam_classifier.csv` |
| Language Translator | Translates text into a chosen language | `translator.db` | `language_translator` | `language_translator.csv` |

- Each module creates its own SQLite database and table automatically on first run.
- The UI includes a **Download CSV** button that reads the table with pandas and exports it.

## Project structure

```
LangChain_Projects/
├── app.py              # Streamlit UI + CSV download
├── review.py           # Sentiment analysis + review.db
├── news.py             # Headline classification + news.db
├── spam.py             # Spam detection + spam.db
├── translator.py       # Language translation + translator.db
├── view_db.py          # Helper to print all DB rows in the terminal
├── requirements.txt
└── README.md
```

## Setup

1. Create and activate a virtual environment:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set your OpenAI API key:

```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="your-api-key"

# macOS / Linux
export OPENAI_API_KEY="your-api-key"
```

Or create a `.env` file in the project root:

```
OPENAI_API_KEY=your-api-key
```

## Run

Run Streamlit from **this** project folder only:

```bash
cd LangChain_Projects
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

## How it works

1. Choose a tool from the sidebar.
2. Enter text and run the action.
3. The LLM returns a structured result.
4. The result is stored in that tool’s SQLite database.
5. Click **Download CSV** to export the table with pandas.

## View database records in the terminal

```bash
python view_db.py
```

## Tech stack

- Python 3.10+
- Streamlit
- LangChain + OpenAI (`gpt-4o-mini`)
- SQLite
- pandas (CSV export)

## Requirements

- Python 3.10+
- OpenAI API key
