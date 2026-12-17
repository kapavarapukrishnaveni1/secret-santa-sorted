# Secret Santa, Sorted

A constraint-safe Secret Santa pairing app with AI-powered gift suggestions, built for **AWS Winter Hacks 2026**.

## Features
- **Constraint-Safe Matching:** Automatically enforces blocked pairs and prevents self-assignment so every draw is valid.
- **Late Dropout Re-pairing:** Safely removes a participant and re-pairs the group without breaking existing constraints.
- **AI Gift Ideas:** Uses the **AWS Strands Agents SDK** powered by **Gemini (`gemini-3.5-flash-lite`)** to generate tailored, budget-friendly gift recommendations for each match.
- **Simple Web UI:** Clean, interactive interface built with Streamlit.

## Tech Stack
- **Language:** Python
- **Agent Framework:** AWS Strands Agents SDK
- **LLM:** Gemini (`gemini-3.5-flash-lite`)
- **Frontend:** Streamlit

## Getting Started

1. **Install dependencies:**
   `pip install -r requirements.txt`

2. **Run the app:**
   `python -m streamlit run app.py`

3. **Enter your API key** in the sidebar to enable AI gift suggestions.

## Note on Security
API keys are never hardcoded or committed to this repository.

## AI Coding Tools Used
- **Gemini:** Used for brainstorming, code assistance, and debugging during development.
