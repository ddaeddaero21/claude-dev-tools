#!/usr/bin/env python3
"""
Claude Code Report Server - 상시 리포트 뷰어 서버 (v2.2)

모든 리포트(dev-guardian, reviews-v2, workthrough-v2, pipeline 등)를
하나의 HTTP 서버에서 서빙합니다.

사용법:
    python report-server.py start    # 서버 시작
    python report-server.py stop     # 서버 중지
    python report-server.py status   # 서버 상태 확인
    python report-server.py restart  # 서버 재시작

기본 포트: 5500
접속 URL: http://localhost:5500
파이프라인 대시보드: http://localhost:5500/pipeline/
"""

import os
import sys
import socket
import signal
import subprocess
import http.server
import socketserver
import threading
import json
from pathlib import Path
from datetime import datetime
from functools import partial

# 설정
DEFAULT_PORT = 5500
HOME_DIR = Path(os.path.expanduser("~"))
REPORTS_ROOT = HOME_DIR / "reports"
# reviews-v2, workthrough-v2는 홈 디렉토리 바로 아래에 위치
REVIEWS_PATH = HOME_DIR / "reviews-v2"
WORKTHROUGH_PATH = HOME_DIR / "workthrough-v2"
PIPELINE_STATE_FILE = HOME_DIR / ".claude" / "pipeline-state.json"
PID_FILE = HOME_DIR / ".claude" / "report-server.pid"
LOG_FILE = HOME_DIR / ".claude" / "report-server.log"


class ReportHandler(http.server.SimpleHTTPRequestHandler):
    """리포트 서버 핸들러"""

    def __init__(self, *args, directory=None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def log_message(self, format, *args):
        """로그 메시지 기록"""
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {format % args}\n")

    def end_headers(self):
        """CORS 헤더 추가"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_OPTIONS(self):
        """CORS preflight 요청 처리"""
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        """POST 요청 처리 - 파이프라인 상태 업데이트"""
        if self.path == '/api/pipeline/update':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                state = json.loads(post_data.decode('utf-8'))
                self.save_pipeline_state(state)
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode('utf-8'))
            except Exception as e:
                self.send_error(400, f"Invalid JSON: {e}")
        else:
            self.send_error(404, "Not Found")

    def do_GET(self):
        """GET 요청 처리"""
        # 루트 경로면 대시보드 표시
        if self.path == '/' or self.path == '/index.html':
            self.send_dashboard()
            return

        # 파이프라인 대시보드
        if self.path == '/pipeline/' or self.path == '/pipeline':
            self.send_pipeline_dashboard()
            return

        # API: 리포트 목록
        if self.path == '/api/reports':
            self.send_reports_list()
            return

        # API: 파이프라인 상태
        if self.path == '/api/pipeline/state':
            self.send_pipeline_state()
            return

        # reviews-v2 파일 서빙 (홈 디렉토리)
        if self.path.startswith('/__reviews__/'):
            self.serve_external_file(REVIEWS_PATH, self.path[13:])
            return

        # workthrough-v2 파일 서빙 (홈 디렉토리)
        if self.path.startswith('/__workthrough__/'):
            self.serve_external_file(WORKTHROUGH_PATH, self.path[17:])
            return

        # 일반 파일 서빙
        super().do_GET()

    def save_pipeline_state(self, state):
        """파이프라인 상태 저장"""
        state['updated_at'] = datetime.now().isoformat()
        PIPELINE_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(PIPELINE_STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_pipeline_state(self):
        """파이프라인 상태 로드"""
        if PIPELINE_STATE_FILE.exists():
            try:
                with open(PIPELINE_STATE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return None

    def send_pipeline_state(self):
        """파이프라인 상태 JSON 전송"""
        state = self.load_pipeline_state()
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(state or {}, ensure_ascii=False).encode('utf-8'))

    def serve_external_file(self, base_path, filename):
        """외부 경로의 파일 서빙"""
        import urllib.parse
        filename = urllib.parse.unquote(filename)
        file_path = base_path / filename

        if not file_path.exists():
            self.send_error(404, f"File not found: {filename}")
            return

        try:
            content = file_path.read_text(encoding='utf-8')

            # Markdown 파일이면 HTML로 변환
            if filename.endswith('.md'):
                html_content = self.render_markdown(content, filename)
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html_content.encode('utf-8'))
            else:
                self.send_response(200)
                self.send_header('Content-type', 'text/plain; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
        except Exception as e:
            self.send_error(500, f"Error reading file: {e}")

    def render_markdown(self, content, title):
        """Markdown을 HTML로 렌더링"""
        import html
        escaped = html.escape(content)

        # 코드 블록 처리
        import re
        escaped = re.sub(r'```(\w+)?\n(.*?)```', r'<pre><code>\2</code></pre>', escaped, flags=re.DOTALL)

        # 헤더 처리
        escaped = re.sub(r'^### (.+)$', r'<h3>\1</h3>', escaped, flags=re.MULTILINE)
        escaped = re.sub(r'^## (.+)$', r'<h2>\1</h2>', escaped, flags=re.MULTILINE)
        escaped = re.sub(r'^# (.+)$', r'<h1>\1</h1>', escaped, flags=re.MULTILINE)

        # 볼드/이탤릭
        escaped = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', escaped)
        escaped = re.sub(r'\*(.+?)\*', r'<em>\1</em>', escaped)

        # 줄바꿈
        escaped = escaped.replace('\n', '<br>\n')

        return f'''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 900px;
            margin: 40px auto;
            padding: 20px;
            background: #1a1a2e;
            color: #e0e0e0;
            line-height: 1.6;
        }}
        h1, h2, h3 {{ color: #fff; margin-top: 1.5em; }}
        pre {{
            background: #0d0d1a;
            padding: 15px;
            border-radius: 8px;
            overflow-x: auto;
        }}
        code {{ font-family: 'Consolas', monospace; }}
        a {{ color: #3498db; }}
        .back-link {{
            display: inline-block;
            margin-bottom: 20px;
            color: #3498db;
            text-decoration: none;
        }}
        .back-link:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <a href="/" class="back-link">← Back to Dashboard</a>
    {escaped}
</body>
</html>'''

    def send_dashboard(self):
        """대시보드 HTML 전송"""
        html = self.generate_dashboard_html()
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def send_pipeline_dashboard(self):
        """파이프라인 대시보드 HTML 전송"""
        html = self.generate_pipeline_dashboard_html()
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def send_reports_list(self):
        """리포트 목록 JSON 전송"""
        reports = self.scan_reports()
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(reports, ensure_ascii=False).encode('utf-8'))

    def extract_project_from_filename(self, filename):
        """파일명에서 프로젝트명 추출"""
        import re
        known_projects = ['django_project4', 'odin_serverless_project', 'project']
        skill_keywords = ['skill', 'report-system', 'report_system', 'pipeline', 'guardian', 'workthrough', 'changelog']

        filename_lower = filename.lower()
        for proj in known_projects:
            if proj in filename_lower:
                return ('project', proj)

        for keyword in skill_keywords:
            if keyword in filename_lower:
                return ('skill', 'SKILLS')

        patterns = [
            r'^\d{8}_([^_]+(?:_[^_]+)?)_',
            r'^\d{4}-\d{2}-\d{2}_([^_]+(?:_[^_]+)?)_',
        ]
        for pattern in patterns:
            match = re.match(pattern, filename)
            if match:
                extracted = match.group(1)
                for proj in known_projects:
                    if proj in extracted.lower():
                        return ('project', proj)
                for keyword in skill_keywords:
                    if keyword in extracted.lower():
                        return ('skill', 'SKILLS')
                return ('other', extracted)

        return ('other', None)

    def scan_reports(self):
        """리포트 디렉토리 스캔"""
        reports = {
            'guardian': [],
            'reviews': [],
            'workthrough': []
        }

        base_path = Path(self.directory)

        # guardian 리포트
        guardian_path = base_path / 'guardian'
        if guardian_path.exists():
            for project_dir in guardian_path.iterdir():
                if project_dir.is_dir():
                    index_file = project_dir / 'index.html'
                    if index_file.exists():
                        reports['guardian'].append({
                            'name': project_dir.name,
                            'project': project_dir.name,
                            'path': f'/guardian/{project_dir.name}/',
                            'modified': datetime.fromtimestamp(index_file.stat().st_mtime).isoformat()
                        })

        # reviews-v2 리포트
        if REVIEWS_PATH.exists():
            for md_file in REVIEWS_PATH.glob('*.md'):
                proj_type, proj_name = self.extract_project_from_filename(md_file.stem)
                reports['reviews'].append({
                    'name': md_file.stem,
                    'project_type': proj_type,
                    'project': proj_name,
                    'path': f'/__reviews__/{md_file.name}',
                    'modified': datetime.fromtimestamp(md_file.stat().st_mtime).isoformat()
                })

        # workthrough-v2 리포트
        if WORKTHROUGH_PATH.exists():
            for md_file in WORKTHROUGH_PATH.glob('*.md'):
                proj_type, proj_name = self.extract_project_from_filename(md_file.stem)
                reports['workthrough'].append({
                    'name': md_file.stem,
                    'project_type': proj_type,
                    'project': proj_name,
                    'path': f'/__workthrough__/{md_file.name}',
                    'modified': datetime.fromtimestamp(md_file.stat().st_mtime).isoformat()
                })

        return reports

    def extract_date_from_filename(self, filename):
        """파일명에서 날짜 추출"""
        import re
        match = re.match(r'^(\d{4})(\d{2})(\d{2})_', filename)
        if match:
            return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
        match = re.match(r'^(\d{4}-\d{2}-\d{2})_', filename)
        if match:
            return match.group(1)
        return None

    def generate_pipeline_dashboard_html(self):
        """파이프라인 실시간 대시보드 HTML 생성"""
        return '''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>dev-pipeline-v2 - 실시간 진행률</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            padding: 40px;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
        }
        h1 {
            font-size: 2em;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        .subtitle {
            color: #95a5a6;
            margin-bottom: 30px;
        }
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 10px;
        }
        .status-indicator.running {
            background: #2ecc71;
            animation: pulse 1.5s infinite;
        }
        .status-indicator.idle {
            background: #7f8c8d;
        }
        .status-indicator.error {
            background: #e74c3c;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.6; transform: scale(1.1); }
        }
        .pipeline-card {
            background: rgba(255,255,255,0.05);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        .pipeline-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        .pipeline-header h2 {
            font-size: 1.2em;
        }
        .pipeline-time {
            color: #95a5a6;
            font-size: 0.9em;
        }
        .phase-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .phase-item {
            display: flex;
            align-items: center;
            gap: 15px;
            padding: 15px;
            background: rgba(255,255,255,0.03);
            border-radius: 10px;
            transition: all 0.3s;
        }
        .phase-item.active {
            background: rgba(52, 152, 219, 0.2);
            border-left: 3px solid #3498db;
        }
        .phase-item.completed {
            background: rgba(46, 204, 113, 0.1);
        }
        .phase-item.error {
            background: rgba(231, 76, 60, 0.2);
            border-left: 3px solid #e74c3c;
        }
        .phase-icon {
            font-size: 1.5em;
            width: 40px;
            text-align: center;
        }
        .phase-content {
            flex: 1;
        }
        .phase-name {
            font-weight: 600;
            margin-bottom: 4px;
        }
        .phase-status {
            font-size: 0.85em;
            color: #95a5a6;
        }
        .phase-time {
            color: #7f8c8d;
            font-size: 0.8em;
        }
        .step-list {
            margin-top: 10px;
            padding-left: 20px;
            border-left: 2px solid rgba(255,255,255,0.1);
        }
        .step-item {
            padding: 5px 0;
            font-size: 0.9em;
            color: #bdc3c7;
        }
        .step-item.active {
            color: #3498db;
        }
        .step-item.completed {
            color: #2ecc71;
        }
        .review-results {
            background: rgba(255,255,255,0.05);
            border-radius: 10px;
            padding: 20px;
            margin-top: 20px;
        }
        .review-results h3 {
            margin-bottom: 15px;
            font-size: 1em;
        }
        .review-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid rgba(255,255,255,0.05);
        }
        .review-item:last-child {
            border-bottom: none;
        }
        .back-link {
            display: inline-block;
            margin-bottom: 20px;
            color: #3498db;
            text-decoration: none;
        }
        .back-link:hover { text-decoration: underline; }
        .no-pipeline {
            text-align: center;
            padding: 60px 20px;
            color: #7f8c8d;
        }
        .no-pipeline h2 {
            margin-bottom: 15px;
            color: #95a5a6;
        }
        .progress-bar {
            width: 100%;
            height: 6px;
            background: rgba(255,255,255,0.1);
            border-radius: 3px;
            margin-top: 15px;
            overflow: hidden;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #3498db, #2ecc71);
            border-radius: 3px;
            transition: width 0.5s;
        }
    </style>
</head>
<body>
    <div class="container">
        <a href="/" class="back-link">← Back to Dashboard</a>
        <h1>
            <span class="status-indicator idle" id="status-indicator"></span>
            dev-pipeline-v2
        </h1>
        <p class="subtitle">실시간 진행률 대시보드</p>

        <div id="pipeline-content">
            <div class="no-pipeline">
                <h2>🚀 파이프라인 대기 중</h2>
                <p>dev-pipeline-v2가 실행되면 여기에 실시간 진행률이 표시됩니다.</p>
                <p style="margin-top: 15px; font-size: 0.9em;">
                    사용법: <code>dev-pipeline-v2로 [기능] 만들어줘</code>
                </p>
            </div>
        </div>
    </div>

    <script>
        const PHASES = [
            { id: 'phase0', name: 'Phase 0: 사전 진단', icon: '🔍' },
            { id: 'phase1', name: 'Phase 1: 요구사항 분석', icon: '📋' },
            { id: 'phase2', name: 'Phase 2: 구현 루프', icon: '🔄' },
            { id: 'phase2_5', name: 'Phase 2.5: 체크포인트', icon: '⏸️' },
            { id: 'phase3', name: 'Phase 3: 변경 기록', icon: '📝' },
            { id: 'phase4', name: 'Phase 4: 작업 요약', icon: '📚' },
            { id: 'phase5', name: 'Phase 5: 롤백 안전망', icon: '🛡️' }
        ];

        function formatDuration(seconds) {
            if (!seconds) return '-';
            const mins = Math.floor(seconds / 60);
            const secs = seconds % 60;
            return mins > 0 ? `${mins}분 ${secs}초` : `${secs}초`;
        }

        function renderPipeline(state) {
            if (!state || !state.running) {
                document.getElementById('status-indicator').className = 'status-indicator idle';
                document.getElementById('pipeline-content').innerHTML = `
                    <div class="no-pipeline">
                        <h2>🚀 파이프라인 대기 중</h2>
                        <p>dev-pipeline-v2가 실행되면 여기에 실시간 진행률이 표시됩니다.</p>
                        <p style="margin-top: 15px; font-size: 0.9em;">
                            사용법: <code>dev-pipeline-v2로 [기능] 만들어줘</code>
                        </p>
                    </div>
                `;
                return;
            }

            document.getElementById('status-indicator').className = 'status-indicator running';

            const progress = state.completed_phases ? (state.completed_phases.length / PHASES.length * 100) : 0;

            let phasesHtml = PHASES.map(phase => {
                const isActive = state.current_phase === phase.id;
                const isCompleted = state.completed_phases?.includes(phase.id);
                const hasError = state.error_phase === phase.id;
                const phaseData = state.phases?.[phase.id] || {};

                let className = 'phase-item';
                if (hasError) className += ' error';
                else if (isActive) className += ' active';
                else if (isCompleted) className += ' completed';

                let statusIcon = '⏳';
                if (hasError) statusIcon = '❌';
                else if (isCompleted) statusIcon = '✅';
                else if (isActive) statusIcon = '🔄';

                let stepsHtml = '';
                if (isActive && phaseData.steps) {
                    stepsHtml = '<div class="step-list">' + phaseData.steps.map(step => {
                        let stepClass = 'step-item';
                        if (step.status === 'active') stepClass += ' active';
                        else if (step.status === 'completed') stepClass += ' completed';
                        const stepIcon = step.status === 'completed' ? '✅' : step.status === 'active' ? '🔄' : '⏳';
                        return `<div class="${stepClass}">${stepIcon} ${step.name}</div>`;
                    }).join('') + '</div>';
                }

                return `
                    <div class="${className}">
                        <div class="phase-icon">${phase.icon}</div>
                        <div class="phase-content">
                            <div class="phase-name">${statusIcon} ${phase.name}</div>
                            <div class="phase-status">${phaseData.status || (isActive ? '진행 중...' : '-')}</div>
                            ${stepsHtml}
                        </div>
                        <div class="phase-time">${formatDuration(phaseData.duration)}</div>
                    </div>
                `;
            }).join('');

            let reviewHtml = '';
            if (state.review_results) {
                reviewHtml = `
                    <div class="review-results">
                        <h3>🔍 Multi-Agent 리뷰 결과</h3>
                        <div class="review-item">
                            <span>Codex 리뷰</span>
                            <span>${state.review_results.codex || '-'}</span>
                        </div>
                        <div class="review-item">
                            <span>린트</span>
                            <span>${state.review_results.lint || '-'}</span>
                        </div>
                        <div class="review-item">
                            <span>타입 체크</span>
                            <span>${state.review_results.typecheck || '-'}</span>
                        </div>
                        <div class="review-item">
                            <span>단위 테스트</span>
                            <span>${state.review_results.test || '-'}</span>
                        </div>
                    </div>
                `;
            }

            document.getElementById('pipeline-content').innerHTML = `
                <div class="pipeline-card">
                    <div class="pipeline-header">
                        <h2>🚀 ${state.feature_name || '기능 구현'}</h2>
                        <div class="pipeline-time">총 소요: ${formatDuration(state.total_duration)}</div>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${progress}%"></div>
                    </div>
                    <div class="phase-list" style="margin-top: 20px;">
                        ${phasesHtml}
                    </div>
                    ${reviewHtml}
                </div>
            `;
        }

        async function fetchState() {
            try {
                const response = await fetch('/api/pipeline/state');
                const state = await response.json();
                renderPipeline(state);
            } catch (e) {
                console.error('Failed to fetch pipeline state:', e);
            }
        }

        // 초기 로드 및 2초마다 갱신
        fetchState();
        setInterval(fetchState, 2000);
    </script>
</body>
</html>'''

    def generate_dashboard_html(self):
        """대시보드 HTML 생성"""
        reports = self.scan_reports()

        def format_item(r, icon, category):
            proj_type = r.get("project_type", "other")
            proj_name = r.get("project")

            if proj_type == "project" and proj_name:
                project_badge = f'<span class="project-badge project-type">{proj_name}</span>'
            elif proj_type == "skill":
                project_badge = '<span class="project-badge skill-type">SKILLS</span>'
            elif proj_name:
                project_badge = f'<span class="project-badge other-type">{proj_name}</span>'
            else:
                project_badge = ''

            display_name = r["name"]
            file_date = self.extract_date_from_filename(display_name)
            date_badge = f'<span class="date-badge">{file_date}</span>' if file_date else ''

            import re
            clean_name = re.sub(r'^\d{8}_[^_]+_', '', display_name)
            clean_name = re.sub(r'^\d{4}-\d{2}-\d{2}_[^_]+_', '', clean_name)
            return f'<a href="{r["path"]}" class="report-item {category}">{date_badge}{project_badge}<span class="icon">{icon}</span><span class="name">{clean_name}</span></a>'

        guardian_items = ''.join([
            format_item(r, "🛡️", "guardian")
            for r in reports['guardian']
        ]) or '<div class="empty">No guardian reports</div>'

        reviews_items = ''.join([
            format_item(r, "📝", "reviews")
            for r in sorted(reports['reviews'], key=lambda x: x['modified'], reverse=True)[:15]
        ]) or '<div class="empty">No review reports</div>'

        workthrough_items = ''.join([
            format_item(r, "📋", "workthrough")
            for r in sorted(reports['workthrough'], key=lambda x: x['modified'], reverse=True)[:15]
        ]) or '<div class="empty">No workthrough reports</div>'

        return f'''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Claude Code Reports</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            padding: 40px;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 15px;
        }}
        .subtitle {{
            color: #95a5a6;
            margin-bottom: 20px;
        }}
        .nav-links {{
            display: flex;
            gap: 15px;
            margin-bottom: 30px;
        }}
        .nav-link {{
            padding: 10px 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
            color: #fff;
            text-decoration: none;
            transition: all 0.2s;
        }}
        .nav-link:hover {{
            background: rgba(255,255,255,0.2);
        }}
        .nav-link.active {{
            background: #3498db;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 25px;
        }}
        .card {{
            background: rgba(255,255,255,0.05);
            border-radius: 15px;
            padding: 25px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }}
        .card h2 {{
            font-size: 1.3em;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .card h2 .count {{
            background: rgba(255,255,255,0.2);
            padding: 2px 10px;
            border-radius: 10px;
            font-size: 0.7em;
        }}
        .report-list {{
            display: flex;
            flex-direction: column;
            gap: 10px;
            max-height: 400px;
            overflow-y: auto;
            overflow-x: auto;
        }}
        .report-item {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 12px 15px;
            background: rgba(255,255,255,0.08);
            border-radius: 8px;
            color: #fff;
            text-decoration: none;
            transition: all 0.2s;
            min-width: max-content;
            flex-shrink: 0;
        }}
        .report-item:hover {{
            background: rgba(255,255,255,0.15);
            transform: translateX(5px);
        }}
        .report-item .icon {{
            font-size: 1.2em;
        }}
        .report-item .name {{
            flex: 1;
            white-space: nowrap;
        }}
        .project-badge {{
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.7em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-right: 5px;
        }}
        .project-badge.project-type {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #fff;
        }}
        .project-badge.skill-type {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: #fff;
        }}
        .project-badge.other-type {{
            background: linear-gradient(135deg, #4b6cb7 0%, #182848 100%);
            color: #ccc;
        }}
        .date-badge {{
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.65em;
            font-weight: 500;
            margin-right: 5px;
            color: #000;
        }}
        .section-desc {{
            font-size: 0.7em;
            color: #95a5a6;
            font-weight: normal;
            margin-left: 10px;
        }}
        .report-item.guardian:hover {{ background: rgba(231, 76, 60, 0.3); }}
        .report-item.reviews:hover {{ background: rgba(52, 152, 219, 0.3); }}
        .report-item.workthrough:hover {{ background: rgba(46, 204, 113, 0.3); }}
        .empty {{
            color: #7f8c8d;
            padding: 20px;
            text-align: center;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        .status {{
            display: inline-block;
            width: 10px;
            height: 10px;
            background: #2ecc71;
            border-radius: 50%;
            margin-right: 8px;
            animation: pulse 2s infinite;
        }}
        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.5; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1><span class="status"></span> Claude Code Reports</h1>
        <p class="subtitle">All your development reports in one place</p>

        <div class="nav-links">
            <a href="/" class="nav-link active">📊 Dashboard</a>
            <a href="/pipeline/" class="nav-link">🚀 Pipeline</a>
            <a href="/guardian/" class="nav-link">🛡️ Guardian</a>
        </div>

        <div class="grid">
            <div class="card">
                <h2>🛡️ dev-guardian <span class="count">{len(reports['guardian'])}</span><span class="section-desc">코드 품질 및 보안 분석</span></h2>
                <div class="report-list">
                    {guardian_items}
                </div>
            </div>

            <div class="card">
                <h2>📝 Code Reviews <span class="count">{len(reports['reviews'])}</span><span class="section-desc">코드 변경사항 기록</span></h2>
                <div class="report-list">
                    {reviews_items}
                </div>
            </div>

            <div class="card">
                <h2>📋 Workthrough <span class="count">{len(reports['workthrough'])}</span><span class="section-desc">작업 요약 및 다음 단계 제안</span></h2>
                <div class="report-list">
                    {workthrough_items}
                </div>
            </div>
        </div>

        <div class="footer">
            Server running on port {DEFAULT_PORT} | Auto-refresh: F5<br>
            <a href="/api/reports" style="color: #3498db;">View JSON API</a> |
            <a href="/pipeline/" style="color: #3498db;">Pipeline Dashboard</a>
        </div>
    </div>

    <script>
        // 5분마다 자동 새로고침
        setTimeout(() => location.reload(), 5 * 60 * 1000);
    </script>
</body>
</html>'''


def is_port_in_use(port):
    """포트 사용 중인지 확인"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0


def get_pid():
    """저장된 PID 읽기"""
    if PID_FILE.exists():
        try:
            content = PID_FILE.read_text().strip()
            parts = content.split(':')
            pid = int(parts[0])
            port = int(parts[1]) if len(parts) > 1 else DEFAULT_PORT
            return pid, port
        except:
            pass
    return None, DEFAULT_PORT


def save_pid(pid, port=DEFAULT_PORT):
    """PID와 포트 저장"""
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(f"{pid}:{port}")


def remove_pid():
    """PID 파일 삭제"""
    if PID_FILE.exists():
        PID_FILE.unlink()


def is_process_running(pid):
    """프로세스 실행 중인지 확인"""
    if pid is None:
        return False
    try:
        if sys.platform == 'win32':
            output = subprocess.check_output(['tasklist', '/FI', f'PID eq {pid}'],
                                           stderr=subprocess.DEVNULL).decode()
            return str(pid) in output
        else:
            os.kill(pid, 0)
            return True
    except:
        return False


def find_running_server():
    """실행 중인 서버 찾기"""
    pid, port = get_pid()
    if pid and is_process_running(pid) and is_port_in_use(port):
        return pid, port

    for check_port in range(DEFAULT_PORT, DEFAULT_PORT + 10):
        if is_port_in_use(check_port):
            try:
                import urllib.request
                resp = urllib.request.urlopen(f'http://localhost:{check_port}/api/reports', timeout=2)
                if resp.status == 200:
                    return None, check_port
            except:
                pass
    return None, None


def start_server(port=DEFAULT_PORT, daemon=True):
    """서버 시작"""
    existing_pid, existing_port = get_pid()
    if existing_pid and is_process_running(existing_pid):
        print(f"[INFO] Server already running (PID: {existing_pid})")
        print(f"[INFO] Access: http://localhost:{existing_port}")
        return

    _, running_port = find_running_server()
    if running_port:
        print(f"[INFO] Report server already running on port {running_port}")
        print(f"[INFO] Access: http://localhost:{running_port}")
        return

    if is_port_in_use(port):
        print(f"[WARN] Port {port} is already in use")
        for alt_port in range(port + 1, port + 10):
            if not is_port_in_use(alt_port):
                port = alt_port
                print(f"[INFO] Using alternative port: {port}")
                break
        else:
            print(f"[ERROR] No available ports found")
            return

    REPORTS_ROOT.mkdir(parents=True, exist_ok=True)

    if daemon and sys.platform == 'win32':
        script_path = os.path.abspath(__file__)
        python_dir = os.path.dirname(sys.executable)
        pythonw = os.path.join(python_dir, 'pythonw.exe')
        if not os.path.exists(pythonw):
            pythonw = sys.executable

        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE

        process = subprocess.Popen(
            [pythonw, script_path, '_run', str(port)],
            startupinfo=startupinfo,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL
        )

        import time
        for _ in range(10):
            time.sleep(0.5)
            if is_port_in_use(port):
                save_pid(process.pid, port)
                print(f"[OK] Server started (PID: {process.pid})")
                print(f"[OK] Access: http://localhost:{port}")
                print(f"[OK] Dashboard: http://localhost:{port}/")
                print(f"[OK] Pipeline: http://localhost:{port}/pipeline/")
                print(f"[OK] Guardian: http://localhost:{port}/guardian/")
                return

        print(f"[WARN] Server may not have started properly")
    else:
        run_server(port)


def run_server(port):
    """실제 서버 실행"""
    save_pid(os.getpid(), port)

    handler = partial(ReportHandler, directory=str(REPORTS_ROOT))

    with socketserver.TCPServer(("", port), handler) as httpd:
        httpd.allow_reuse_address = True

        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"\n[{datetime.now()}] Server started on port {port}\n")

        print(f"[OK] Serving reports at http://localhost:{port}")
        print(f"[OK] Press Ctrl+C to stop")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            remove_pid()
            print("\n[OK] Server stopped")


def stop_server():
    """서버 중지"""
    pid, port = get_pid()

    if not pid:
        print("[INFO] No server PID found")
        return

    if not is_process_running(pid):
        print("[INFO] Server is not running")
        remove_pid()
        return

    try:
        if sys.platform == 'win32':
            subprocess.run(['taskkill', '/F', '/PID', str(pid)],
                         capture_output=True)
        else:
            os.kill(pid, signal.SIGTERM)

        remove_pid()
        print(f"[OK] Server stopped (PID: {pid}, Port: {port})")
    except Exception as e:
        print(f"[ERROR] Failed to stop server: {e}")


def show_status():
    """서버 상태 확인"""
    pid, port = get_pid()

    if pid and is_process_running(pid):
        print(f"[STATUS] Server is RUNNING (PID: {pid})")
        if is_port_in_use(port):
            print(f"[STATUS] Listening on http://localhost:{port}")
            print(f"[STATUS] Dashboard: http://localhost:{port}/")
            print(f"[STATUS] Pipeline: http://localhost:{port}/pipeline/")
            print(f"[STATUS] Guardian: http://localhost:{port}/guardian/")
        return

    _, running_port = find_running_server()
    if running_port:
        print(f"[STATUS] Server is RUNNING on port {running_port}")
        print(f"[STATUS] Listening on http://localhost:{running_port}")
        return

    print("[STATUS] Server is STOPPED")
    if pid:
        remove_pid()
    print("[INFO] Run 'python report-server.py start' to start the server")


def main():
    if len(sys.argv) < 2:
        print("Usage: python report-server.py <command>")
        print("Commands: start, stop, status, restart")
        print(f"\nDefault port: {DEFAULT_PORT}")
        print(f"Reports directory: {REPORTS_ROOT}")
        print(f"\nDashboards:")
        print(f"  Main: http://localhost:{DEFAULT_PORT}/")
        print(f"  Pipeline: http://localhost:{DEFAULT_PORT}/pipeline/")
        print(f"  Guardian: http://localhost:{DEFAULT_PORT}/guardian/")
        return

    command = sys.argv[1].lower()

    if command == 'start':
        start_server()
    elif command == 'stop':
        stop_server()
    elif command == 'status':
        show_status()
    elif command == 'restart':
        stop_server()
        import time
        time.sleep(1)
        start_server()
    elif command == '_run':
        port = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PORT
        run_server(port)
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
