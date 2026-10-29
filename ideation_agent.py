import os
import json
import feedparser
from openai import OpenAI
from pytrends.request import TrendReq

# ---------------- CONFIGURATION ---------------- #
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PITCH_SCHEMA_PATH = "./episode_pitch.json"
SEASON_THEME = "Schools of Strategic Management"

class IdeationAgent:
    def __init__(self):
        self.llm_client = OpenAI(api_key=OPENAI_API_KEY)
        self.pytrends = TrendReq(hl='ar-EG', tz=120) # Configured for MENA/Egypt timezone
        
    def fetch_financial_news(self):
        """Scrapes the latest MENA business headlines to find real-world catalysts."""
        print("Scraping regional financial RSS feeds...")
        # Example using Zawya or Bloomberg ME feeds
        feed_url = "https://www.zawya.com/mena/en/rss/news/business/"
        parsed_feed = feedparser.parse(feed_url)
        
        headlines = []
        for entry in parsed_feed.entries[:10]:
            headlines.append(f"{entry.title}: {entry.description}")
        return headlines

    def check_google_trends(self, keywords):
        """Validates if a company or topic has high search interest in the region."""
        print(f"Checking Google Trends for: {keywords}")
        self.pytrends.build_payload(keywords, cat=0, timeframe='today 3-m', geo='EG')
        trends_data = self.pytrends.interest_over_time()
        
        # Calculate a simple trend score (1-100) based on recent search volume
        if not trends_data.empty:
            avg_interest = int(trends_data[keywords[0]].mean())
            return avg_interest
        return 0

    def generate_pitches(self, news_context, trend_score):
        """Forces the LLM to generate pitches strictly adhering to the JSON schema."""
        print("Generating structured pitches via LLM...")
        
        # We load the exact schema we created in Step 2 to force the LLM to obey it
        with open(PITCH_SCHEMA_PATH, 'r', encoding='utf-8') as f:
            strict_schema = json.load(f)

        prompt = f"""
        You are the Executive Strategist for 'Hawadeet Business'.
        Season Theme: {SEASON_THEME}
        
        Recent MENA Business News:
        {news_context}
        
        Generate 3 high-stakes documentary episode pitches based on these news catalysts or historical corporate failures.
        You MUST return your response as a valid JSON object matching this exact schema:
        {json.dumps(strict_schema, indent=2)}
        """

        response = self.llm_client.chat.completions.create(
            model="gpt-4o",
            response_format={ "type": "json_object" }, # Forces JSON output
            messages=[{"role": "user", "content": prompt}]
        )
        
        final_pitches = json.loads(response.choices[0].message.content)
        
        # Overwrite the trend score with the real data we pulled
        for pitch in final_pitches.get("proposed_pitches", []):
            pitch["search_trend_score"] = trend_score
            
        with open("generated_pitches.json", "w", encoding="utf-8") as f:
            json.dump(final_pitches, f, ensure_ascii=False, indent=2)
            
        print("[SUCCESS] generated_pitches.json created for your approval.")

    def execute(self):
        headlines = self.fetch_financial_news()
        # Example: Let's see if 'Startup' is trending to gauge general business interest
        trend_score = self.check_google_trends(["Startup"]) 
        self.generate_pitches(headlines, trend_score)

if __name__ == "__main__":
    agent = IdeationAgent()
    agent.execute()