# -*- coding: utf-8 -*-
"""
AI+X 13주차 최종 보고서 (A4 1페이지) 생성 스크립트.
가이드(평가 기준 PDF)의 6절 구성을 그대로 따름:
1. 문제와 요구사항 2. 데이터 3. 방법 4. 결과 5. 해석과 한계 6. AI 활용과 재현 정보
"""
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

pdfmetrics.registerFont(UnicodeCIDFont("HYGothic-Medium"))
pdfmetrics.registerFont(UnicodeCIDFont("HYSMyeongJo-Medium"))

OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "final_report.pdf")

NAVY = colors.HexColor("#2b4a73")
ORANGE = colors.HexColor("#c4551a")
LIGHT = colors.HexColor("#f2f5f9")
TEXT = colors.HexColor("#1f1f1f")

MARGIN = 13 * mm

title_style = ParagraphStyle(
    "title", fontName="HYGothic-Medium", fontSize=13.3, leading=16.5,
    textColor=NAVY, spaceAfter=1.5 * mm,
)
meta_style = ParagraphStyle(
    "meta", fontName="HYSMyeongJo-Medium", fontSize=8.3, leading=11,
    textColor=colors.HexColor("#555555"), spaceAfter=3 * mm,
)
h_style = ParagraphStyle(
    "h", fontName="HYGothic-Medium", fontSize=9.6, leading=12,
    textColor=NAVY, spaceBefore=3.2 * mm, spaceAfter=1.3 * mm,
)
body_style = ParagraphStyle(
    "body", fontName="HYSMyeongJo-Medium", fontSize=8.3, leading=11.3,
    textColor=TEXT, spaceAfter=0.8 * mm,
)
cell_style = ParagraphStyle(
    "cell", fontName="HYSMyeongJo-Medium", fontSize=7.6, leading=10,
    textColor=TEXT,
)
cell_head_style = ParagraphStyle(
    "cellh", fontName="HYGothic-Medium", fontSize=7.6, leading=10,
    textColor=colors.white,
)

story = []

story.append(Paragraph(
    "공강 밥집 추천: 실측 보행 데이터와 혼잡도 시뮬레이션으로 "
    "“왕복 가능한 식당만” 걸러주는 추천 웹서비스 (대기시간 예측 MAE 0.27분, R<super>2</super> 0.94)",
    title_style,
))
story.append(Paragraph(
    "팀 “아이들” · 2026-2 AI+X 공학융합프로젝트 · 한양대학교 ERICA · "
    "배포 주소 https://ai-x-9gx2.onrender.com · 저장소 github.com/choigeonhee2025/AI-X",
    meta_style,
))

# ---------- 1. 문제와 요구사항 ----------
story.append(Paragraph("1. 문제와 요구사항", h_style))
story.append(Paragraph(
    "한양대 ERICA 학생은 공강 시간에 캠퍼스 밖 식당에 다녀오고 다음 수업에 늦지 않을지를 "
    "매번 감으로 판단한다. 기존 맛집 지도 앱은 “거리”는 보여줘도 “이 공강 시간 안에 "
    "왕복이 가능한지”는 알려주지 않는다는 점이 기존 사례와의 차별점이다. "
    "<b>요구사항</b>: 공강 시간(N분)·식사 시간·먹고 싶은 음식(선택)을 입력하면, "
    "왕복 이동시간 + 식사시간(+대기시간)이 공강 시간 이내인 식당만 걸러 여유시간 순으로 보여줄 것. "
    "<b>제약조건</b>: 캠퍼스 반경 3km 내 실존 음식점 데이터만 사용, 보행속도의 개인차를 반영, "
    "실제 서비스 환경(수업 전후 휴대폰)에서 수 초 내 응답.",
    body_style,
))

# ---------- 2. 데이터 ----------
story.append(Paragraph("2. 데이터", h_style))
story.append(Paragraph(
    "<b>음식점(실측)</b> — 행정안전부 “일반음식점 조회서비스” 공공API로 안산시 전체 "
    "32,776건 중 캠퍼스 반경 3km·영업중(SALS_STTS_CD=01) 3,647건을 수집. 좌표는 Bessel 중부원점 "
    "TM(EPSG:5174)으로 내려와 pyproj로 WGS84 변환, 주소·업종(BZSTAT_SE_NM)도 함께 저장. "
    "<b>이동시간(y, 실측)</b> — 팀원이 앱의 출발/도착 버튼 또는 GPS 자동감지(이동 구간 추정)로 직접 "
    "측정한 왕복 보행 기록(회원·직선거리·시간대·요일·소요시간). "
    "<b>혼잡도·대기시간(가상)</b> — 토스페이먼츠 등 실결제 데이터는 접근 권한이 없어, 팀원이 대학가 "
    "이용 패턴(점심 12–13시·저녁 18–19시 피크, 주말 감소, 분당 결제건수는 포아송분포)을 반영해 "
    "생성한 시뮬레이션 데이터이며 data_type=SIMULATED로 명시해 실측과 구분했다. 1차로 42개 식당·이름 "
    "매칭 방식(15개만 일치)을 썼다가, 2차에서 우리 DB 3,647개 전체에 restaurant_id로 직접 매칭되는 "
    "2,100만 행을 받아 교체했다. 상호명이 완전히 같은 식당이 65쌍 있어 (이름, 주소) 조합으로 재식별했다.",
    body_style,
))

# ---------- 3. 방법 ----------
story.append(Paragraph("3. 방법 — ML 과제 정의", h_style))
method_data = [
    [Paragraph("과제", cell_head_style), Paragraph("예측 대상 (y)", cell_head_style),
     Paragraph("입력 특징 (X)", cell_head_style), Paragraph("베이스라인", cell_head_style),
     Paragraph("모델", cell_head_style)],
    [Paragraph("① 이동시간", cell_style), Paragraph("편도 도보시간(분)", cell_style),
     Paragraph("직선거리·시간대·요일·회원", cell_style), Paragraph("고정 평균속도 67m/분", cell_style),
     Paragraph("실측 3건↑ 개인평균 → 5건↑ RandomForest(회원 원-핫, 3단계 개인화)", cell_style)],
    [Paragraph("② 대기시간", cell_style), Paragraph("음식점 예상 대기시간(분)", cell_style),
     Paragraph("음식점·요일·분단위 시각", cell_style), Paragraph("전체 평균(global mean)", cell_style),
     Paragraph("RandomForest, restaurant_id 직접 매칭이라 원-핫 폭주 없이 3,647개 전부 커버", cell_style)],
]
method_table = Table(method_data, colWidths=[16 * mm, 24 * mm, 34 * mm, 30 * mm, 65 * mm])
method_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
]))
story.append(method_table)
story.append(Spacer(1, 1.3 * mm))
story.append(Paragraph(
    "평가 지표는 두 과제 모두 <b>MAE(분)</b>, 베이스라인 대비 개선폭으로 비교. "
    "대기시간 모델은 처음에 날짜로 통째로 분할(평일=학습, 주말=테스트)했다가 데이터가 1주일뿐이라 "
    "학습이 주말 패턴을 한 번도 보지 못해 베이스라인보다 나쁜 결과가 나왔다 — "
    "하루 안에서 분 단위로 60/20/20을 섞어 모든 요일이 세 분할에 고르게 들어가도록 고쳐 누수를 막았다.",
    body_style,
))

# ---------- 4. 결과 ----------
story.append(Paragraph("4. 결과", h_style))
result_data = [
    [Paragraph("구간", cell_head_style), Paragraph("베이스라인 MAE", cell_head_style),
     Paragraph("모델 MAE", cell_head_style), Paragraph("R<super>2</super> (모델)", cell_head_style)],
    [Paragraph("대기시간 — 전체 영업시간", cell_style), Paragraph("1.66분", cell_style),
     Paragraph("0.27분", cell_style), Paragraph("0.94", cell_style)],
    [Paragraph("대기시간 — 점심(12–13시)", cell_style), Paragraph("5.70분", cell_style),
     Paragraph("1.09분", cell_style), Paragraph("0.88", cell_style)],
    [Paragraph("이동시간 — 전체", cell_style),
     Paragraph("고정 속도 베이스라인 단계 (실측 trips가 개인화 기준 5건 미만)", cell_style, ),
     Paragraph("—", cell_style), Paragraph("—", cell_style)],
]
result_table = Table(result_data, colWidths=[42 * mm, 55 * mm, 22 * mm, 22 * mm])
result_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
    ("SPAN", (1, 3), (3, 3)),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
]))
story.append(result_table)
story.append(Spacer(1, 1.3 * mm))
story.append(Paragraph(
    "대기시간 예측은 베이스라인 대비 MAE가 전체 영업시간 기준 약 6배(1.66→0.27분), 혼잡이 가장 "
    "심한 점심시간대만 보면 약 5배(5.70→1.09분) 개선됐다. 음식점 커버리지도 15개→ 3,647개 "
    "전체로 넓어져, 추천 결과 전원이 실제 추정 대기시간을 받는다(2026-11-25 기준 확인).",
    body_style,
))

# ---------- 5. 해석과 한계 ----------
story.append(Paragraph("5. 해석과 한계", h_style))
story.append(Paragraph(
    "<b>의미</b> — 단순 거리 추천이 아니라 “왕복 후 식사까지 마치고 복귀 가능한가”를 분 단위로 "
    "계산해 지각 위험을 줄이고, 혼잡도·예상 대기시간까지 더해 더 현실적인 의사결정을 돕는다. "
    "<b>한계 ①</b> 이동시간 개인화 모델은 실측 trips가 아직 적어 베이스라인(고정 속도) 단계에 머물러 "
    "있다 — 팀원 실측이 쌓여야 실제 성능을 검증할 수 있다. "
    "<b>한계 ②</b> 혼잡도·대기시간은 실제 결제 데이터가 아닌 가상 시뮬레이션이라, 실제 상권 변동(공휴일, "
    "행사 등)은 반영하지 못한다. <b>한계 ③</b> 서비스 범위가 안산시·캠퍼스 반경 3km로 한정되어 있다. "
    "<b>개선 방향</b>: 실사용 trips 누적 후 이동시간 모델 재평가, 신고 기능으로 수집되는 사용자 피드백을 "
    "데이터 정합성 개선에 반영, 고빈도(≥5건) 음식점부터 대기시간 모델을 restaurant_id 평균 인코딩 방식 "
    "회귀모델로 고도화.",
    body_style,
))

# ---------- 6. AI 활용과 재현 정보 ----------
story.append(Paragraph("6. AI 활용과 재현 정보", h_style))
story.append(Paragraph(
    "Claude Code(Claude Sonnet/Opus)를 페어 프로그래밍 도구로 활용해 Flask 백엔드·PostgreSQL 스키마 "
    "설계, 두 ML 파이프라인(학습·평가·분할 전략 수정 포함) 구현, 프론트엔드(지도·공유·관리자 페이지 "
    "포함), Render/Neon 배포까지 전 과정을 팀과 함께 진행했다. 모델 선정 기준과 한계 판단, 데이터 "
    "출처 확인은 팀이 직접 검토한 뒤 AI로 코드화했다(원칙: 숫자는 실행 결과와 대조, 수집한 공공데이터 "
    "출처는 data.go.kr에서 직접 확인). "
    "<b>코드/데이터</b>: github.com/choigeonhee2025/AI-X (backend/ 폴더, requirements.txt로 재현 가능). "
    "<b>배포본</b>: https://ai-x-9gx2.onrender.com. <b>AI 작업 로그</b>: 본 보고서 작성에 사용한 대화 "
    "세션 전체(별도 제출 파일로 요약 가능, 선택 제출).",
    body_style,
))

doc = SimpleDocTemplate(
    OUT_PATH, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=MARGIN,
    title="공강 밥집 추천 최종보고서",
)
doc.build(story)
print("saved:", OUT_PATH)
