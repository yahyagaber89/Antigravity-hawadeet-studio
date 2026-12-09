"""Hawadeet Business - Studio Mission Control & Agent Workflow Monitor.

Lightweight local web server (zero heavy dependencies) providing a real-time,
visual command center to monitor all 10 agents, track pipeline states,
approve/veto gates, and sync with Notion and Telegram.
"""

from __future__ import annotations

import json
import logging
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urlparse, parse_qs

from core.api_handler import load_env_file
from studio.orchestrator.state_manager import StateManager

load_env_file()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("studio.tools.mission_control")

REPO_ROOT = Path(__file__).resolve().parent.parent
SPECIFY_DIR = REPO_ROOT / ".specify"


def load_json_safely(filename: str) -> Dict[str, Any]:
    file_path = SPECIFY_DIR / filename
    if file_path.exists():
        try:
            return json.loads(file_path.read_text(encoding="utf-8"))
        except Exception as e:
            logger.error("Error reading %s: %s", filename, e)
    return {}


class MissionControlHandler(BaseHTTPRequestHandler):
    state_manager = StateManager()

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            data = self.get_telemetry_data()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
            return

        if parsed.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html = self.render_dashboard_html()
            self.wfile.write(html.encode("utf-8"))
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/gate":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            payload = json.loads(body) if body else {}

            gate_num = int(payload.get("gate_number", 1))
            action = payload.get("action", "approve")  # approve or reject

            if action == "approve":
                self.state_manager.approve_gate(gate_num)
                msg = f"Gate {gate_num} approved successfully"
            else:
                reason = payload.get("reason", "Founder veto via Mission Control")
                self.state_manager.reject_gate(gate_num, reason=reason)
                msg = f"Gate {gate_num} rejected/returned for revision"

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "message": msg}).encode("utf-8"))
            return

        self.send_response(404)
        self.end_headers()

    def get_telemetry_data(self) -> Dict[str, Any]:
        pipeline_state = self.state_manager.load_state()
        state_dict = pipeline_state.model_dump() if pipeline_state else {}

        roadmap = load_json_safely("strategic_roadmap.json")
        analytics = load_json_safely("analytics_payload.json")
        calendar = load_json_safely("marketing_calendar.json")
        pulse = load_json_safely("community_pulse.json")
        audit = load_json_safely("compliance_audit_report.json")
        monetization = load_json_safely("monetization_campaign.json")

        offset_file = SPECIFY_DIR / "dida_telegram_offset.txt"
        telegram_offset = offset_file.read_text(encoding="utf-8").strip() if offset_file.exists() else "Active"

        active_episode = state_dict.get("current_episode_id") or calendar.get("main_episode_title") or "Active Pipeline"
        active_state = state_dict.get("current_state") or "IDLE"
        apv_val = analytics.get("channel_kpis", {}).get("average_percentage_viewed", "--")

        agents = [
            {
                "name": "Dida",
                "role": "Executive Assistant & Mobile Comms Hub",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Online",
                "badge_color": "green",
                "current_task": f"Active Telegram Polling (@Dida7bot, Offset: {telegram_offset})",
                "channel": "Telegram Bot",
            },
            {
                "name": "CSO Agent",
                "role": "Chief Strategy Officer & Growth",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Ready",
                "badge_color": "green",
                "current_task": f"Masterplan Active ({roadmap.get('quarter', 'Dynamic Quarter')})",
                "channel": "Strategic Roadmap",
            },
            {
                "name": "Guardian Agent",
                "role": "Chief Quality & Compliance Officer",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Guarding",
                "badge_color": "blue",
                "current_task": f"Audit Approved: {audit.get('approved', 'Pending Script Audit')} (SEC Verification)",
                "channel": "Legal & Rigor Audit",
            },
            {
                "name": "CDO Agent",
                "role": "Chief Data Officer & Retention",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Tracking",
                "badge_color": "green",
                "current_task": f"Period {analytics.get('reporting_period', 'Current')} | APV: {apv_val}%",
                "channel": "Analytics Scorecard",
            },
            {
                "name": "CMO Agent",
                "role": "Chief Marketing Officer",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Scheduled",
                "badge_color": "green",
                "current_task": f"{len(calendar.get('social_campaigns', []))} Omnichannel Campaigns ({calendar.get('campaign_week', 'Active Week')})",
                "channel": "X/Twitter & LinkedIn",
            },
            {
                "name": "Research Agent",
                "role": "Senior SEC Edgar & Financial Auditor",
                "model": "Gemini 3.5 Flash",
                "status": "Ready",
                "badge_color": "green",
                "current_task": f"SEC EDGAR & Yahoo Finance Telemetry ({active_episode})",
                "channel": "SEC Edgar / yfinance",
            },
            {
                "name": "Scriptwriter Agent",
                "role": "5-Phase Story Arc & Teleprompter Writer",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Standby",
                "badge_color": "yellow",
                "current_task": f"Stage: {active_state} ({active_episode})",
                "channel": "Channel Memory / ChromaDB",
            },
            {
                "name": "Virtual Director",
                "role": "B-roll Visual Cues & Asset Planner",
                "model": "Gemini 3.5 Flash",
                "status": "Standby",
                "badge_color": "yellow",
                "current_task": f"Preparing Wikimedia Commons Archival Visual Cut List ({active_episode})",
                "channel": "Asset Engine",
            },
            {
                "name": "Monetization Agent",
                "role": "Head of Business Development & Sponsorships",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Active",
                "badge_color": "green",
                "current_task": f"Pipeline: {len(monetization.get('target_leads', []))} B2B Partner Archetypes",
                "channel": "CRM & B2B Pitch",
            },
            {
                "name": "Engagement Agent",
                "role": "Head of Community & Executive Culture",
                "model": "Gemini 4 Hydrogen / 3.5 Flash",
                "status": "Monitoring",
                "badge_color": "green",
                "current_task": f"Inspired Sentiment: {pulse.get('sentiment_overview', {}).get('inspired_percent', '--')}%",
                "channel": "YouTube Comments",
            },
        ]

        return {
            "pipeline_state": state_dict,
            "agents": agents,
            "roadmap": roadmap,
            "analytics": analytics,
        }

    def render_dashboard_html(self) -> str:
        return """<!DOCTYPE html>
<html lang="ar" dir="rtl" class="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>حواديت بيزنس | غرفة عمليات وإدارة الوكلاء (Studio Mission Control)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    body { font-family: 'Cairo', sans-serif; background-color: #0b0f19; color: #f3f4f6; }
    .glass-card { background: rgba(17, 24, 39, 0.85); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.08); }
    .agent-card:hover { transform: translateY(-2px); transition: all 0.2s ease; border-color: rgba(59, 130, 246, 0.4); }
  </style>
</head>
<body class="min-h-screen flex flex-col">
  <!-- Top Navigation Bar -->
  <header class="glass-card sticky top-0 z-50 px-6 py-4 border-b border-gray-800 flex justify-between items-center">
    <div class="flex items-center gap-3">
      <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-500 to-indigo-600 flex items-center justify-center text-white shadow-lg shadow-indigo-500/20">
        <i class="fa-solid fa-microphone-lines text-lg"></i>
      </div>
      <div>
        <h1 class="text-xl font-bold text-white tracking-wide">حواديت بيزنس <span class="text-xs font-semibold px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">Mission Control</span></h1>
        <p class="text-xs text-gray-400">إشراف المؤسس: د. يحيى جابر (MBA, ongoing DBA) • السبت القادم: جلسة التصوير</p>
      </div>
    </div>
    
    <div class="flex items-center gap-4">
      <div class="flex items-center gap-2 bg-gray-900/80 px-3 py-1.5 rounded-lg border border-gray-800 text-xs">
        <span class="w-2.5 h-2.5 rounded-full bg-green-500 animate-pulse"></span>
        <span class="text-gray-300 font-semibold" id="daemon-status">بوت ديدا: متصل بالتيليجرام</span>
      </div>
      <a href="https://app.notion.com/p/7Bs-Workflow-40b48bb1ec9880efa721fab549463ec9" target="_blank" class="px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 text-xs text-gray-200 border border-gray-700 flex items-center gap-1.5 transition">
        <i class="fa-solid fa-cube text-amber-400"></i> لوحة Notion (7Bs-Workflow)
      </a>
      <button onclick="fetchData()" class="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white shadow transition flex items-center gap-1.5">
        <i class="fa-solid fa-arrows-rotate"></i> تحديث
      </button>
    </div>
  </header>

  <!-- Main Container -->
  <main class="flex-1 max-w-7xl w-full mx-auto p-6 space-y-8">
    
    <!-- Hero Pipeline Workflow Section -->
    <section class="glass-card rounded-2xl p-6 shadow-xl relative overflow-hidden">
      <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
        <div>
          <span class="text-xs font-bold uppercase tracking-wider text-indigo-400">تدفق العمل المباشر (The Pipeline Workflow)</span>
          <h2 class="text-2xl font-black text-white mt-1" id="active-episode-title">الحلقة الحالية: قيد التشغيل الديناميكي</h2>
          <p class="text-xs text-gray-400 mt-1">تتبع رحلة الحلقة من الفكرة والتدقيق المالي لدى هيئة SEC وحتى إعداد شريط فيلمورا واليوتيوب</p>
        </div>
        <div class="flex items-center gap-2" id="gate-controls">
          <!-- Gate buttons populated by JS -->
        </div>
      </div>

      <!-- Pipeline Stepper / Kanban Flow -->
      <div class="grid grid-cols-2 md:grid-cols-6 gap-3 pt-2">
        <!-- Stage 1 -->
        <div id="step-1" class="p-3.5 rounded-xl border border-gray-800 bg-gray-900/50 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between text-xs text-gray-400 mb-1.5">
              <span>المرحلة 1</span>
              <span id="badge-1" class="px-1.5 py-0.5 rounded text-[10px] bg-gray-800 text-gray-400">قيد الإعداد</span>
            </div>
            <div class="font-bold text-sm text-gray-200">طرح الفكرة (Pitch)</div>
            <p class="text-[11px] text-gray-400 mt-1">فريق التوليد و CSO</p>
          </div>
          <div class="mt-3 pt-2 border-t border-gray-800/60 text-[10px] text-indigo-400 font-semibold flex items-center justify-between">
            <span>بوابة 1: اعتماد الفكرة</span>
            <span id="gate-icon-1"><i class="fa-solid fa-clock"></i></span>
          </div>
        </div>

        <!-- Stage 2 -->
        <div id="step-2" class="p-3.5 rounded-xl border border-gray-800 bg-gray-900/50 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between text-xs text-gray-400 mb-1.5">
              <span>المرحلة 2</span>
              <span id="badge-2" class="px-1.5 py-0.5 rounded text-[10px] bg-gray-800 text-gray-400">انتظار</span>
            </div>
            <div class="font-bold text-sm text-gray-200">الملف البحثي (Dossier)</div>
            <p class="text-[11px] text-gray-400 mt-1">فريق البحث وإفصاحات SEC</p>
          </div>
          <div class="mt-3 pt-2 border-t border-gray-800/60 text-[10px] text-indigo-400 font-semibold flex items-center justify-between">
            <span>بوابة 2: اعتماد الحقائق</span>
            <span id="gate-icon-2"><i class="fa-solid fa-clock"></i></span>
          </div>
        </div>

        <!-- Stage 3 -->
        <div id="step-3" class="p-3.5 rounded-xl border border-gray-800 bg-gray-900/50 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between text-xs text-gray-400 mb-1.5">
              <span>المرحلة 3</span>
              <span id="badge-3" class="px-1.5 py-0.5 rounded text-[10px] bg-gray-800 text-gray-400">انتظار</span>
            </div>
            <div class="font-bold text-sm text-gray-200">السكريبت والتدقيق</div>
            <p class="text-[11px] text-gray-400 mt-1">الكاتب و Guardian (التوثيق)</p>
          </div>
          <div class="mt-3 pt-2 border-t border-gray-800/60 text-[10px] text-indigo-400 font-semibold flex items-center justify-between">
            <span>بوابة 3: اعتماد التصوير</span>
            <span id="gate-icon-3"><i class="fa-solid fa-clock"></i></span>
          </div>
        </div>

        <!-- Stage 4 -->
        <div id="step-4" class="p-3.5 rounded-xl border border-gray-800 bg-gray-900/50 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between text-xs text-gray-400 mb-1.5">
              <span>المرحلة 4</span>
              <span id="badge-4" class="px-1.5 py-0.5 rounded text-[10px] bg-gray-800 text-gray-400">انتظار</span>
            </div>
            <div class="font-bold text-sm text-gray-200">جلسة تصوير السبت</div>
            <p class="text-[11px] text-gray-400 mt-1">تسجيل د. يحيى بالأستوديو</p>
          </div>
          <div class="mt-3 pt-2 border-t border-gray-800/60 text-[10px] text-gray-500 font-semibold flex items-center justify-between">
            <span>تسجيل الخام (Raw)</span>
            <span><i class="fa-solid fa-video"></i></span>
          </div>
        </div>

        <!-- Stage 5 -->
        <div id="step-5" class="p-3.5 rounded-xl border border-gray-800 bg-gray-900/50 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between text-xs text-gray-400 mb-1.5">
              <span>المرحلة 5</span>
              <span id="badge-5" class="px-1.5 py-0.5 rounded text-[10px] bg-gray-800 text-gray-400">انتظار</span>
            </div>
            <div class="font-bold text-sm text-gray-200">التجميع والمونتاج</div>
            <p class="text-[11px] text-gray-400 mt-1">توليد شريط Filmora XML</p>
          </div>
          <div class="mt-3 pt-2 border-t border-gray-800/60 text-[10px] text-indigo-400 font-semibold flex items-center justify-between">
            <span>بوابة 4: مراجعة الرندر</span>
            <span id="gate-icon-4"><i class="fa-solid fa-clock"></i></span>
          </div>
        </div>

        <!-- Stage 6 -->
        <div id="step-6" class="p-3.5 rounded-xl border border-gray-800 bg-gray-900/50 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between text-xs text-gray-400 mb-1.5">
              <span>المرحلة 6</span>
              <span id="badge-6" class="px-1.5 py-0.5 rounded text-[10px] bg-gray-800 text-gray-400">انتظار</span>
            </div>
            <div class="font-bold text-sm text-gray-200">النشر الشامل (3+2)</div>
            <p class="text-[11px] text-gray-400 mt-1">يوتيوب، لينكد إن، تويتر</p>
          </div>
          <div class="mt-3 pt-2 border-t border-gray-800/60 text-[10px] text-indigo-400 font-semibold flex items-center justify-between">
            <span>بوابة 5: إطلاق الحملة</span>
            <span id="gate-icon-5"><i class="fa-solid fa-clock"></i></span>
          </div>
        </div>
      </div>
    </section>

    <!-- 10 Agents Fleet Command -->
    <section>
      <div class="flex justify-between items-center mb-4">
        <div>
          <h3 class="text-xl font-bold text-white flex items-center gap-2">
            <i class="fa-solid fa-robot text-indigo-400"></i> أسطول الوكلاء الأذكياء (The 10 C-Suite & Execution Fleet)
          </h3>
          <p class="text-xs text-gray-400">مراقبة فورية لما يقوم به كل وكيل حالياً والنموذج المشغل له</p>
        </div>
        <span class="text-xs px-2.5 py-1 rounded-full bg-green-500/10 text-green-400 border border-green-500/20 font-semibold">
          10 وكلاء مفعلين بالكامل
        </span>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4" id="agents-grid">
        <!-- Populated via JavaScript -->
      </div>
    </section>

    <!-- Strategy & Analytics Cards -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Master Plan Highlights -->
      <div class="glass-card rounded-2xl p-5 shadow-lg lg:col-span-2">
        <h4 class="text-md font-bold text-white flex items-center gap-2 mb-3">
          <i class="fa-solid fa-compass text-amber-400"></i> استراتيجية السنة الأولى: المواسم الأربعة (100% شركات عالمية)
        </h4>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
          <div class="bg-gray-900/60 p-3 rounded-xl border border-gray-800">
            <span class="text-[10px] font-bold text-amber-400 uppercase">Q1 (الأسابيع 1-13)</span>
            <div class="font-bold text-gray-200 mt-1">حوكمة الشركات وفخاخ تخصيص رأس المال</div>
            <p class="text-gray-400 mt-1 text-[11px]">WeWork (الافتتاحية), Theranos, Enron, Wirecard, Credit Suisse, Boeing 737 MAX.</p>
          </div>
          <div class="bg-gray-900/60 p-3 rounded-xl border border-gray-800">
            <span class="text-[10px] font-bold text-blue-400 uppercase">Q2 (الأسابيع 14-26)</span>
            <div class="font-bold text-gray-200 mt-1">فخاخ التوسع واقتصاديات الوحدة</div>
            <p class="text-gray-400 mt-1 text-[11px]">Fast.co (حرق $102M), Peloton, DoorDash/Uber, Casper DTC, Gopuff/Gorillas.</p>
          </div>
          <div class="bg-gray-900/60 p-3 rounded-xl border border-gray-800">
            <span class="text-[10px] font-bold text-purple-400 uppercase">Q3 (الأسابيع 27-39)</span>
            <div class="font-bold text-gray-200 mt-1">الاندماجات وصراع الأجيال العالمي</div>
            <p class="text-gray-400 mt-1 text-[11px]">AOL Time Warner ($164B دمار), DaimlerChrysler, Kraft Heinz, Bayer & Monsanto.</p>
          </div>
          <div class="bg-gray-900/60 p-3 rounded-xl border border-gray-800">
            <span class="text-[10px] font-bold text-emerald-400 uppercase">Q4 (الأسابيع 40-52)</span>
            <div class="font-bold text-gray-200 mt-1">التحول الرقمي وخنادق الذكاء الاصطناعي</div>
            <p class="text-gray-400 mt-1 text-[11px]">Blockbuster vs Netflix, Kodak, GE Digital, Target Canada, Zara, Amazon AWS.</p>
          </div>
        </div>
      </div>

      <!-- Quick Actions & Telegram Info -->
      <div class="glass-card rounded-2xl p-5 shadow-lg flex flex-col justify-between">
        <div>
          <h4 class="text-md font-bold text-white flex items-center gap-2 mb-3">
            <i class="fa-brands fa-telegram text-sky-400"></i> قناة التواصل الشخصي (ديدا)
          </h4>
          <p class="text-xs text-gray-300 leading-relaxed mb-4">
            ديدا تستمع الآن على تيليجرام على حساب <strong>@Dida7bot</strong>. يمكنك إرسال فويس نوت بأي فكرة أو قرار وسيتم تفريغها وتنفيذها في المنظومة مباشرة.
          </p>
          <div class="space-y-2 text-xs">
            <div class="flex justify-between py-1 border-b border-gray-800">
              <span class="text-gray-400">حساب المؤسس:</span>
              <span class="font-mono text-gray-200 font-semibold">د. يحيى جابر</span>
            </div>
            <div class="flex justify-between py-1 border-b border-gray-800">
              <span class="text-gray-400">حالة الاستماع:</span>
              <span class="text-green-400 font-semibold">نشط (Polling مستمر)</span>
            </div>
            <div class="flex justify-between py-1">
              <span class="text-gray-400">الحماية والتحصين:</span>
              <span class="text-amber-400 font-semibold">حالات عالمية 100%</span>
            </div>
          </div>
        </div>

        <div class="mt-4 pt-3 border-t border-gray-800">
          <a href="https://t.me/Dida7bot" target="_blank" class="w-full py-2 rounded-xl bg-sky-600 hover:bg-sky-500 text-xs font-bold text-white flex items-center justify-center gap-2 transition shadow">
            <i class="fa-brands fa-telegram"></i> فتح شات ديدا على تيليجرام
          </a>
        </div>
      </div>
    </div>
  </main>

  <!-- Script for real-time live polling & actions -->
  <script>
    let currentData = null;

    async function fetchData() {
      try {
        const res = await fetch('/api/status');
        const data = await res.json();
        currentData = data;
        renderUI(data);
      } catch (err) {
        console.error('Error fetching status:', err);
      }
    }

    async function triggerGate(gateNum, action) {
      if (!confirm(`هل أنت متأكد من ${action === 'approve' ? 'اعتماد' : 'رفض/إعادة تعديل'} البوابة رقم ${gateNum}؟`)) return;
      try {
        const res = await fetch('/api/gate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ gate_number: gateNum, action: action })
        });
        const result = await res.json();
        alert(result.message);
        fetchData();
      } catch (err) {
        alert('حدث خطأ في تحديث البوابة: ' + err);
      }
    }

    function renderUI(data) {
      // 1. Render Agents
      const agentsContainer = document.getElementById('agents-grid');
      agentsContainer.innerHTML = '';
      data.agents.forEach(agent => {
        const card = document.createElement('div');
        card.className = 'glass-card agent-card p-4 rounded-xl flex flex-col justify-between';
        
        let colorClass = 'bg-green-500/10 text-green-400 border-green-500/20';
        if (agent.badge_color === 'yellow') colorClass = 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20';
        if (agent.badge_color === 'blue') colorClass = 'bg-blue-500/10 text-blue-400 border-blue-500/20';

        card.innerHTML = `
          <div>
            <div class="flex justify-between items-start mb-2">
              <span class="font-bold text-sm text-white">${agent.name}</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full border ${colorClass} font-semibold">${agent.status}</span>
            </div>
            <div class="text-[11px] text-gray-400 font-medium mb-2">${agent.role}</div>
            <div class="text-[11px] text-gray-300 bg-gray-900/80 p-2 rounded-lg border border-gray-800/80 font-mono leading-relaxed mb-3">
              ${agent.current_task}
            </div>
          </div>
          <div class="flex justify-between items-center text-[10px] text-gray-400 pt-2 border-t border-gray-800/50">
            <span class="text-indigo-400 font-semibold">${agent.model}</span>
            <span>${agent.channel}</span>
          </div>
        `;
        agentsContainer.appendChild(card);
      });

      // 2. Render Pipeline Stepper
      const state = data.pipeline_state || {};
      const epTitleEl = document.getElementById('active-episode-title');
      if (epTitleEl && state.current_episode_id) {
        epTitleEl.textContent = `الحلقة الحالية: ${state.current_episode_id} (${state.current_state || 'ACTIVE'})`;
      }
      const approvals = state.gate_approvals || {};

      updateStep(1, approvals.gate_1_pitch_approved, 'الفكرة معتمدة ✅');
      updateStep(2, approvals.gate_2_dossier_approved, 'الملف مدقق ✅');
      updateStep(3, approvals.gate_3_script_approved, 'جاهز للتصوير ✅');
      updateStep(4, approvals.gate_3_script_approved, 'موعد السبت 🎬');
      updateStep(5, approvals.gate_4_assembly_approved, 'المونتاج معتمد ✅');
      updateStep(6, approvals.gate_5_publish_approved, 'تم النشر 🎉');

      // 3. Render Gate Controls
      const controls = document.getElementById('gate-controls');
      controls.innerHTML = '';
      
      if (!approvals.gate_1_pitch_approved) {
        controls.innerHTML += `
          <button onclick="triggerGate(1, 'approve')" class="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-xs font-bold text-white shadow-lg shadow-emerald-600/20 transition flex items-center gap-1.5">
            <i class="fa-solid fa-check"></i> اعتماد البوابة 1 (فكرة الحلقة)
          </button>
        `;
      } else if (!approvals.gate_2_dossier_approved) {
        controls.innerHTML += `
          <button onclick="triggerGate(2, 'approve')" class="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-xs font-bold text-white shadow-lg shadow-emerald-600/20 transition flex items-center gap-1.5">
            <i class="fa-solid fa-check"></i> اعتماد البوابة 2 (ملف الـ SEC)
          </button>
        `;
      } else if (!approvals.gate_3_script_approved) {
        controls.innerHTML += `
          <button onclick="triggerGate(3, 'approve')" class="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-xs font-bold text-white shadow-lg shadow-emerald-600/20 transition flex items-center gap-1.5">
            <i class="fa-solid fa-check"></i> اعتماد البوابة 3 (السكريبت للتصوير)
          </button>
        `;
      } else {
        controls.innerHTML += `
          <span class="text-xs font-semibold px-3 py-1.5 rounded-xl bg-green-500/20 text-green-400 border border-green-500/30">
            <i class="fa-solid fa-circle-check"></i> جميع البوابات حتى التصوير معتمدة
          </span>
        `;
      }
    }

    function updateStep(stepNum, isApproved, approvedText) {
      const stepEl = document.getElementById(`step-${stepNum}`);
      const badgeEl = document.getElementById(`badge-${stepNum}`);
      const iconEl = document.getElementById(`gate-icon-${stepNum}`);

      if (isApproved) {
        stepEl.classList.remove('border-gray-800', 'bg-gray-900/50');
        stepEl.classList.add('border-emerald-500/40', 'bg-emerald-950/20');
        badgeEl.className = 'px-1.5 py-0.5 rounded text-[10px] bg-emerald-500/20 text-emerald-400 font-bold';
        badgeEl.textContent = approvedText;
        if (iconEl) iconEl.innerHTML = '<i class="fa-solid fa-check-circle text-emerald-400"></i>';
      }
    }

    // Auto-fetch every 3 seconds for real-time telemetry
    fetchData();
    setInterval(fetchData, 3000);
  </script>
</body>
</html>
"""


def run_server(port: int = 8085):
    server_address = ("", port)
    httpd = HTTPServer(server_address, MissionControlHandler)
    logger.info("Hawadeet Business Mission Control running at http://localhost:%d", port)
    print(f"\n=======================================================")
    print(f"[LIVE] Mission Control: http://localhost:{port}")
    print(f"=======================================================\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Mission Control server stopped.")


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8085
    run_server(port)

