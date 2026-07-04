"""분석 결과를 깔끔한 디자인의 PDF 리포트로 만드는 tool.

standalone 실행: python tools/generate_pdf_report.py
입력: .tmp/analysis.json, .tmp/video_stats.json, .tmp/chart_topics.png, .tmp/chart_format.png
출력: .tmp/weekly_report.pdf
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from fpdf import FPDF

TMP_DIR = Path(__file__).resolve().parent.parent / ".tmp"
FONT_PATH = Path(__file__).resolve().parent / "assets" / "NanumGothic-Regular.ttf"

NAVY = (30, 41, 59)
BLUE = (37, 99, 235)
GRAY = (100, 116, 139)
LIGHT_BG = (241, 245, 249)


class Report(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("Nanum", "", str(FONT_PATH))
        self.set_font("Nanum", size=11)
        self.set_auto_page_break(auto=True, margin=18)

    def section_title(self, text):
        self.set_font("Nanum", size=14)
        self.set_text_color(*NAVY)
        self.ln(4)
        self.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*BLUE)
        self.set_line_width(0.8)
        y = self.get_y()
        self.line(self.l_margin, y, self.l_margin + 30, y)
        self.ln(4)
        self.set_font("Nanum", size=11)
        self.set_text_color(0, 0, 0)

    def body_text(self, text):
        self.set_font("Nanum", size=10.5)
        self.multi_cell(0, 6.5, text)
        self.ln(2)


def build_report(data: dict, chart_paths: dict, out_path: Path):
    pdf = Report()
    pdf.add_page()

    # 헤더
    pdf.set_font("Nanum", size=20)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 12, "세무 유튜브 주간 트렌드 리포트", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Nanum", size=11)
    pdf.set_text_color(*GRAY)
    pdf.cell(0, 7, data.get("week_label", ""), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)
    pdf.set_draw_color(*LIGHT_BG)
    pdf.set_line_width(2)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(6)

    # 이번 주 핫토픽 요약
    pdf.section_title("이번 주 핫토픽 요약")
    pdf.body_text(data.get("hot_topics_summary", ""))

    # 인기 주제 차트
    pdf.section_title("인기 세무 주제")
    if chart_paths.get("topics") and Path(chart_paths["topics"]).exists():
        pdf.image(str(chart_paths["topics"]), w=170)
    pdf.ln(2)

    # 포맷별 참여율 차트
    pdf.section_title("포맷별 참여율 (쇼츠 vs 롱폼)")
    if chart_paths.get("format") and Path(chart_paths["format"]).exists():
        pdf.image(str(chart_paths["format"]), w=110)
    pdf.ln(2)

    # 이번 주 콘텐츠 주제 추천
    pdf.section_title("이번 주 콘텐츠 주제 추천")
    for i, topic in enumerate(data.get("recommended_topics", []), start=1):
        pdf.set_font("Nanum", size=11)
        pdf.set_text_color(*BLUE)
        pdf.cell(0, 7, f"{i}. {topic.get('title', '')}  [{topic.get('suggested_format', '')}]", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Nanum", size=10)
        pdf.multi_cell(0, 6, topic.get("reason", ""))
        pdf.ln(1)

    # 상위 영상 Top 10 표
    pdf.add_page()
    pdf.section_title("이번 주 상위 영상 Top 10")
    videos = data.get("top_videos", [])
    col_widths = [75, 35, 25, 20, 25]
    headers = ["제목", "채널", "조회수", "포맷", "참여율"]
    pdf.set_font("Nanum", size=9.5)
    pdf.set_fill_color(*LIGHT_BG)
    for w, h in zip(col_widths, headers):
        pdf.cell(w, 8, h, border=0, fill=True)
    pdf.ln()
    for v in videos[:10]:
        pdf.set_font("Nanum", size=9)
        title = v.get("title", "")
        title = title if len(title) <= 28 else title[:27] + "…"
        pdf.cell(col_widths[0], 7, title, border="B")
        channel = v.get("channel_title", "")
        channel = channel if len(channel) <= 14 else channel[:13] + "…"
        pdf.cell(col_widths[1], 7, channel, border="B")
        pdf.cell(col_widths[2], 7, f"{v.get('view_count', 0):,}", border="B")
        pdf.cell(col_widths[3], 7, "쇼츠" if v.get("format") == "shorts" else "롱폼", border="B")
        pdf.cell(col_widths[4], 7, f"{v.get('engagement_rate', 0) * 100:.2f}%", border="B")
        pdf.ln()

    out_path.parent.mkdir(exist_ok=True)
    pdf.output(str(out_path))


if __name__ == "__main__":
    analysis_path = TMP_DIR / "analysis.json"
    stats_path = TMP_DIR / "video_stats.json"
    if not analysis_path.exists() or not stats_path.exists():
        print("먼저 analysis.json과 video_stats.json을 준비하세요.", file=sys.stderr)
        sys.exit(1)

    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    stats = json.loads(stats_path.read_text(encoding="utf-8"))

    data = {
        "week_label": analysis.get("week_label", ""),
        "hot_topics_summary": analysis.get("hot_topics_summary", ""),
        "recommended_topics": analysis.get("recommended_topics", []),
        "top_videos": stats.get("videos", []),
    }
    chart_paths = {
        "topics": TMP_DIR / "chart_topics.png",
        "format": TMP_DIR / "chart_format.png",
    }
    out_path = TMP_DIR / "weekly_report.pdf"
    build_report(data, chart_paths, out_path)
    print(f"PDF 리포트 생성 완료 -> {out_path}", file=sys.stderr)
