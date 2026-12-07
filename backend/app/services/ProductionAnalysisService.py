"""Run synchronous analysis without blocking the ASGI event loop."""

import asyncio
import os
import threading
import time

from backend.app.config.ApplicationConfig import ApplicationConfig
from backend.app.services.AdvisoryRanker import AdvisoryRanker
from backend.app.services.AnalysisPipeline import AnalysisPipeline
from backend.app.services.EvidenceRouter import EvidenceRouter
from backend.app.services.MockAnalysisService import MockAnalysisService
from backend.app.services.TavilyEvidenceProvider import TavilyEvidenceProvider


class AnalysisBusy(Exception):
    """All configured analysis slots are occupied."""


class ProductionAnalysisService:
    """Keep one worker slot occupied until its synchronous job actually exits."""

    def __init__(self):
        self.slot = threading.BoundedSemaphore(1)
        live = TavilyEvidenceProvider(
            enabled=os.getenv("CLEARVOTE_ENABLE_LIVE_RETRIEVAL") == "1",
            timeout=float(os.getenv("CLEARVOTE_LIVE_TIMEOUT_SECONDS", "3")),
            retries=int(os.getenv("CLEARVOTE_LIVE_RETRIES", "1")),
        )
        advisory = AdvisoryRanker(os.getenv("CLEARVOTE_ADVISORY_MODEL", "none"))
        self.pipeline = AnalysisPipeline(EvidenceRouter(live=live), advisory=advisory)
        self.mock = MockAnalysisService()

    async def analyze(self, text):
        if self.mock_enabled():
            return await self.mock.analyze(text)
        deadline = time.monotonic() + ApplicationConfig.get_analysis_timeout()
        if not self.slot.acquire(blocking=False):
            raise AnalysisBusy()

        def run():
            try:
                return self.pipeline.analyze(text, deadline)
            finally:
                self.slot.release()

        loop = asyncio.get_running_loop()
        try:
            work = loop.run_in_executor(None, run)
        except Exception:
            self.slot.release()
            raise

        def consume_error(future):
            if not future.cancelled():
                future.exception()

        work.add_done_callback(consume_error)
        return await asyncio.shield(work)

    @staticmethod
    def mock_enabled():
        return (ApplicationConfig.get_environment() == "development"
                and os.getenv("CLEARVOTE_ENABLE_MOCK_ANALYSIS") == "1")

    def readiness(self):
        return {
            "analysis_mode": "development_mock" if self.mock_enabled() else "evidence",
            "fact_check_configured": bool(os.getenv("CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY", "").strip()),
            "live_retrieval_configured": (
                self.pipeline.router.live.enabled and bool(os.getenv("TAVILY_API_KEY", "").strip())
            ),
        }
