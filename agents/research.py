"""Research Agent (Fast Executor - Gemini 1.5 Flash).

Responsibilities:
- Deep empirical investigation of corporate cases.
- Binds skills: scrape_sec_edgar, web_search, parse_pdf_report, fetch_stock_history.
- Produces rigorous research dossiers preventing financial hallucinations.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from core.api_handler import GeminiAPIHandler, ModelTier
import tools.skills as skills

logger = logging.getLogger("studio.agents.research")


class ResearchAgent:
    """Empirical Financial Research & Case Dossier Agent."""

    def __init__(self, api_handler: Optional[GeminiAPIHandler] = None):
        self.api_handler = api_handler or GeminiAPIHandler(test_mode=True)

    def scrape_sec_edgar(self, ticker_or_cik: str) -> Dict[str, Any]:
        """Skill binding: scrape SEC Edgar regulatory filings."""
        return skills.scrape_sec_edgar(ticker_or_cik)

    def web_search(self, query: str) -> List[Dict[str, str]]:
        """Skill binding: web search."""
        return skills.web_search(query)

    def parse_pdf_report(self, pdf_path: str) -> Dict[str, Any]:
        """Skill binding: parse earnings PDF report."""
        return skills.parse_pdf_report(pdf_path)

    def fetch_stock_history(self, ticker: str) -> Dict[str, Any]:
        """Skill binding: historical stock price and valuation trajectory."""
        return skills.fetch_stock_history(ticker)

    def compile_case_dossier(self, company_name: str, ticker: str = "SWVL") -> Dict[str, Any]:
        """Synthesize SEC filings, market history, and search into a case dossier."""
        filing = self.scrape_sec_edgar(ticker)
        stock = self.fetch_stock_history(ticker)
        search_res = self.web_search(f"{company_name} governance")

        return {
            "company": company_name,
            "ticker": ticker,
            "filing_data": filing,
            "stock_data": stock,
            "search_references": search_res,
            "core_thesis": f"تحليل هيكلي لأزمة {company_name} المالية وسرعة استنزاف السيولة النقدية.",
        }

