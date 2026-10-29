import os
import json
import requests
from bs4 import BeautifulSoup
from edgar import set_identity, Company # Official EDGAR API library
from openai import OpenAI

# ---------------- CONFIGURATION ---------------- #
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
APPROVED_PITCH_PATH = "./generated_pitches.json"
DOSSIER_OUTPUT_PATH = "./case_dossier.md"

# The SEC requires you to identify yourself to use their API
set_identity("Hawadeet Business Research Engine (yahya@yourdomain.com)")

class ResearchAgent:
    def __init__(self):
        self.llm_client = OpenAI(api_key=OPENAI_API_KEY)

    def scrape_sec_financials(self, ticker_symbol):
        """Pulls hard financial data from the SEC to prevent AI hallucinations."""
        print(f"Querying SEC EDGAR database for {ticker_symbol}...")
        try:
            company = Company(ticker_symbol)
            financials = company.get_financials()
            
            # Extract factual numbers (e.g., latest revenue and net income)
            revenue = financials.get_revenue()
            net_income = financials.get_net_income()
            
            return f"SEC Verified Financials - Revenue: ${revenue:,}, Net Income: ${net_income:,}"
        except Exception as e:
            return f"Could not retrieve SEC filings for {ticker_symbol}. Relying on web search."

    def search_corporate_history(self, company_name):
        """Scrapes Wikipedia or business articles for chronological timeline data."""
        print(f"Scraping timeline data for {company_name}...")
        # In production, you would use a web search API like SerpApi or DuckDuckGo Search here.
        # For this example, we simulate retrieving a historical summary.
        return f"Historical timeline and leadership data for {company_name}."

    def compile_dossier(self, pitch_data, financial_data, history_data):
        """Forces the LLM to write the Markdown dossier based ONLY on scraped facts."""
        print("Compiling factual case_dossier.md...")
        
        prompt = f"""
        You are the Lead Academic Researcher for 'Hawadeet Business'.
        Write the `case_dossier.md` for this approved pitch:
        {json.dumps(pitch_data)}
        
        You MUST ground all financial claims in this empirical data:
        {financial_data}
        
        Historical Context:
        {history_data}
        
        Format your response EXACTLY matching the case_dossier.md Markdown schema provided in our workspace constitution. 
        Extract 5 Micro-Content zones as requested. Do NOT hallucinate numbers.
        """

        response = self.llm_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}]
        )
        
        with open(DOSSIER_OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write(response.choices[0].message.content)
            
        print(f"[SUCCESS] {DOSSIER_OUTPUT_PATH} generated and ready for the Scriptwriter.")

    def execute(self):
        # Load the pitch you manually approved
        with open(APPROVED_PITCH_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Assuming you approved the first pitch in the list
            approved_pitch = data["proposed_pitches"][0] 
            
        company_name = approved_pitch["company_or_case_study"]
        
        # Attempt to pull SEC data if it's a US-traded company (e.g., "AAPL", "NOK")
        # In a full Antigravity environment, the LLM would dynamically decide the ticker symbol.
        financial_proof = self.scrape_sec_financials(company_name) 
        historical_proof = self.search_corporate_history(company_name)
        
        self.compile_dossier(approved_pitch, financial_proof, historical_proof)

if __name__ == "__main__":
    agent = ResearchAgent()
    agent.execute()