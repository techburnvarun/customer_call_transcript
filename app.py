from flask import Flask, render_template, request, flash
import os
from dotenv import load_dotenv
import csv
from datetime import datetime
from groq import Groq
import pandas as pd

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Initialize Groq client
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

def analyze_transcript_with_groq(transcript):
    """
    Analyze transcript using Groq API for summary and sentiment
    """
    try:
        # Generate summary
        summary_prompt = f"""
        Please summarize the following customer call transcript in 2-3 sentences. 
        Focus on the main issue, resolution, and outcome:
        
        {transcript}
        """
        
        summary_response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a customer service analyst. Provide clear, concise summaries of customer interactions."
                },
                {
                    "role": "user",
                    "content": summary_prompt
                }
            ],
            model="llama-3.1-8b-instant",  # Using Llama3 model available on Groq
            temperature=0.3,
            max_tokens=150
        )
        
        summary = summary_response.choices[0].message.content.strip()
        
        # Generate sentiment analysis
        sentiment_prompt = f"""
        Analyze the sentiment of this customer call transcript. 
        Respond with only one word: "Positive", "Neutral", or "Negative"
        
        {transcript}
        """
        
        sentiment_response = client.chat.completions.create(
            messages=[
                {
                    "role": "system", 
                    "content": "You are a sentiment analysis expert. Respond with only 'Positive', 'Neutral', or 'Negative'."
                },
                {
                    "role": "user",
                    "content": sentiment_prompt
                }
            ],
            model="llama-3.1-8b-instant",
            temperature=0.1,
            max_tokens=10
        )
        
        sentiment = sentiment_response.choices[0].message.content.strip()
        
        # Ensure sentiment is one of the expected values
        if sentiment not in ['Positive', 'Neutral', 'Negative']:
            sentiment = 'Neutral'  # Default fallback
            
        return summary, sentiment
        
    except Exception as e:
        print(f"Error with Groq API: {str(e)}")
        return None, None

def save_to_csv(transcript, summary, sentiment):
    """
    Save the analysis results to CSV file
    """
    try:
        csv_file = 'call_analysis.csv'
        file_exists = os.path.isfile(csv_file)
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            
            # Write header if file doesn't exist
            if not file_exists:
                writer.writerow(['Timestamp', 'Transcript', 'Summary', 'Sentiment'])
            
            # Write the data
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            writer.writerow([timestamp, transcript, summary, sentiment])
            
        return True
    except Exception as e:
        print(f"Error saving to CSV: {str(e)}")
        return False

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        transcript = request.form.get('transcript', '').strip()
        
        if not transcript:
            return render_template('index.html', error="Please enter a transcript")
        
        # Check if Groq API key is configured
        if not os.getenv('GROQ_API_KEY'):
            return render_template('index.html', 
                                 error="Groq API key not configured. Please add GROQ_API_KEY to your .env file")
        
        # Analyze transcript
        summary, sentiment = analyze_transcript_with_groq(transcript)
        
        if summary is None or sentiment is None:
            return render_template('index.html', 
                                 transcript=transcript,
                                 error="Error analyzing transcript. Please check your API key and try again")
        
        # Save to CSV
        csv_saved = save_to_csv(transcript, summary, sentiment)
        
        if not csv_saved:
            return render_template('index.html',
                                 transcript=transcript,
                                 summary=summary,
                                 sentiment=sentiment,
                                 error="Results generated but failed to save to CSV")
        
        return render_template('index.html',
                             transcript=transcript,
                             summary=summary,
                             sentiment=sentiment)
    
    return render_template('index.html')

@app.route('/view-csv')
def view_csv():
    """
    Optional route to view CSV contents (for debugging)
    """
    try:
        if os.path.exists('call_analysis.csv'):
            df = pd.read_csv('call_analysis.csv')
            return df.to_html(classes='table table-striped')
        else:
            return "No CSV file found. Process some transcripts first."
    except Exception as e:
        return f"Error reading CSV: {str(e)}"

if __name__ == '__main__':
    print("🚀 Starting Customer Call Transcript Analyzer")
    print("📝 Make sure to add your GROQ_API_KEY to the .env file")
    print("🌐 Open http://localhost:5000 in your browser")
    print("📊 Results will be saved to call_analysis.csv")
    
    app.run(debug=True, host='0.0.0.0', port=5000)