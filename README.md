# Customer Call Transcript Analyzer

A Python Flask application that analyzes customer call transcripts using the Groq API to generate summaries and sentiment analysis.

## Features

- Web-based interface for inputting customer call transcripts
- AI-powered summarization using Groq API
- Sentiment analysis (Positive/Neutral/Negative)
- CSV export of results
- Sample transcripts for testing



## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file and add your Groq API key:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. Run the application:
   ```bash
   python app.py
   ```

5. Open your browser and go to `http://localhost:5000`

## Usage

1. Enter a customer call transcript in the text area
2. Click "Analyze Transcript"
3. View the generated summary and sentiment analysis
4. Results are automatically saved to `call_analysis.csv`

## Output Format

Results are saved in CSV format with columns:
- Transcript: Original customer call text
- Summary: AI-generated summary (2-3 sentences)
- Sentiment: Detected sentiment (Positive/Neutral/Negative)