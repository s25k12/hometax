"""분석 결과를 바탕으로 리포트에 들어갈 차트 이미지(PNG)를 만드는 tool.

standalone 실행: python tools/build_charts.py
입력: .tmp/video_stats.json (format_stats.py 결과물), .tmp/analysis.json (Agent가 작성한 주제 분석)
출력: .tmp/chart_topics.png, .tmp/chart_format.png
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

TMP_DIR = Path(__file__).resolve().parent.parent / ".tmp"
FONT_PATH = Path(__file__).resolve().parent / "assets" / "NanumGothic-Regular.ttf"

BLUE = "#2563EB"
ORANGE = "#F59E0B"


def _set_korean_font():
    fm.fontManager.addfont(str(FONT_PATH))
    font_name = fm.FontProperties(fname=str(FONT_PATH)).get_name()
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False


def chart_topic_frequency(topic_counts: dict, out_path: Path):
    """주제별 언급 빈도 막대 차트."""
    _set_korean_font()
    items = sorted(topic_counts.items(), key=lambda kv: kv[1], reverse=True)[:10]
    labels = [k for k, _ in items][::-1]
    values = [v for _, v in items][::-1]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(labels, values, color=BLUE)
    ax.set_xlabel("영상 수")
    ax.set_title("이번 주 인기 세무 주제")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def chart_format_engagement(format_summary: dict, out_path: Path):
    """쇼츠 vs 롱폼 평균 참여율 비교 막대 차트."""
    _set_korean_font()
    labels = ["쇼츠", "롱폼"]
    keys = ["shorts", "longform"]
    values = [format_summary.get(k, {}).get("avg_engagement_rate", 0) * 100 for k in keys]

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(labels, values, color=[ORANGE, BLUE])
    ax.set_ylabel("평균 참여율 (%)")
    ax.set_title("포맷별 평균 참여율")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    stats_path = TMP_DIR / "video_stats.json"
    analysis_path = TMP_DIR / "analysis.json"
    if not stats_path.exists() or not analysis_path.exists():
        print(
            "먼저 python tools/format_stats.py 실행 및 .tmp/analysis.json 작성이 필요합니다.",
            file=sys.stderr,
        )
        sys.exit(1)

    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))

    topics_out = TMP_DIR / "chart_topics.png"
    format_out = TMP_DIR / "chart_format.png"

    chart_topic_frequency(analysis["topic_counts"], topics_out)
    chart_format_engagement(stats["format_summary"], format_out)

    print(f"차트 생성 완료 -> {topics_out}, {format_out}", file=sys.stderr)
