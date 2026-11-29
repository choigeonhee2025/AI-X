const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  HeadingLevel, AlignmentType, WidthType, ShadingType, BorderStyle, VerticalAlign,
} = require("docx");

const FONT = "맑은 고딕";
const NAVY = "2B4A73";
const HEAD_BG = "2B4A73";
const ROW_BG = "F2F5F9";

function body(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120, line: 276 },
    children: parseRuns(text, 20),
    ...opts,
  });
}

// "**bold**" 구간만 굵게 처리하는 아주 단순한 파서
function parseRuns(text, size) {
  const parts = text.split(/\*\*(.+?)\*\*/g);
  return parts.map((t, i) => new TextRun({ text: t, bold: i % 2 === 1, font: FONT, size }));
}

function heading(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [new TextRun({ text, font: FONT, size: 22, bold: true, color: NAVY })],
    spacing: { before: 160, after: 60 },
    keepNext: true,
  });
}

function cell(text, { header = false, width, colSpan = 1 } = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    columnSpan: colSpan,
    shading: header
      ? { type: ShadingType.CLEAR, fill: HEAD_BG }
      : { type: ShadingType.CLEAR, fill: "FFFFFF" },
    verticalAlign: VerticalAlign.TOP,
    margins: { top: 60, bottom: 60, left: 80, right: 80 },
    children: [
      new Paragraph({
        children: [
          new TextRun({
            text,
            font: FONT,
            size: 16,
            bold: header,
            color: header ? "FFFFFF" : "000000",
          }),
        ],
      }),
    ],
  });
}

const methodWidths = [900, 1500, 2000, 1700, 3600];
const methodTable = new Table({
  width: { size: 9700, type: WidthType.DXA },
  columnWidths: methodWidths,
  rows: [
    new TableRow({
      children: ["과제", "예측 대상(y)", "입력 특징(X)", "베이스라인", "모델"].map((t, i) =>
        cell(t, { header: true, width: methodWidths[i] })
      ),
    }),
    new TableRow({
      children: [
        cell("① 이동시간", { width: methodWidths[0] }),
        cell("편도 도보시간(분)", { width: methodWidths[1] }),
        cell("직선거리·시간대·요일·회원", { width: methodWidths[2] }),
        cell("고정 평균속도 67m/분", { width: methodWidths[3] }),
        cell("실측 3건↑ 개인평균 → 5건↑ RandomForest(회원 원-핫, 3단계 개인화)", { width: methodWidths[4] }),
      ],
    }),
    new TableRow({
      children: [
        cell("② 대기시간", { width: methodWidths[0] }),
        cell("음식점 예상 대기시간(분)", { width: methodWidths[1] }),
        cell("음식점·요일·분단위 시각", { width: methodWidths[2] }),
        cell("전체 평균(global mean)", { width: methodWidths[3] }),
        cell("RandomForest, restaurant_id 직접 매칭이라 원-핫 폭주 없이 3,647개 전부 커버", { width: methodWidths[4] }),
      ],
    }),
  ],
});

const resultWidths = [2600, 2500, 1800, 1800];
const resultTable = new Table({
  width: { size: 8700, type: WidthType.DXA },
  columnWidths: resultWidths,
  rows: [
    new TableRow({
      children: ["구간", "베이스라인 MAE", "모델 MAE", "R²(모델)"].map((t, i) =>
        cell(t, { header: true, width: resultWidths[i] })
      ),
    }),
    new TableRow({
      children: [
        cell("대기시간 - 전체 영업시간", { width: resultWidths[0] }),
        cell("1.66분", { width: resultWidths[1] }),
        cell("0.27분", { width: resultWidths[2] }),
        cell("0.94", { width: resultWidths[3] }),
      ],
    }),
    new TableRow({
      children: [
        cell("대기시간 - 점심(12~13시)", { width: resultWidths[0] }),
        cell("5.70분", { width: resultWidths[1] }),
        cell("1.09분", { width: resultWidths[2] }),
        cell("0.88", { width: resultWidths[3] }),
      ],
    }),
    new TableRow({
      children: [
        cell("이동시간 - 전체", { width: resultWidths[0] }),
        cell("고정 속도 베이스라인 단계 (실측 trips가 개인화 기준 5건 미만)", {
          width: resultWidths[1] + resultWidths[2] + resultWidths[3],
          colSpan: 3,
        }),
      ],
    }),
  ],
});

const doc = new Document({
  styles: {
    default: {
      document: { run: { font: FONT, size: 20 }, paragraph: { spacing: { line: 276 } } },
      heading1: {
        run: { font: FONT, size: 30, bold: true, color: NAVY },
        paragraph: { spacing: { before: 0, after: 80 }, keepNext: true },
      },
      heading2: {
        run: { font: FONT, size: 22, bold: true, color: NAVY },
        paragraph: { spacing: { before: 160, after: 60 }, keepNext: true },
      },
    },
  },
  sections: [
    {
      properties: {
        page: {
          size: { width: 11906, height: 16838 }, // A4
          margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 }, // 0.75in
        },
      },
      children: [
        new Paragraph({
          heading: HeadingLevel.HEADING_1,
          children: [
            new TextRun({
              text: "공강 밥집 추천: 실측 보행 데이터와 혼잡도 시뮬레이션으로 “왕복 가능한 식당만” 걸러주는 추천 웹서비스 (대기시간 예측 MAE 0.27분, R² 0.94)",
              font: FONT, size: 30, bold: true, color: NAVY,
            }),
          ],
          spacing: { after: 80 },
        }),
        new Paragraph({
          spacing: { after: 160 },
          children: [
            new TextRun({
              text: "팀 “아이들” · 2026-2 AI+X 공학융합프로젝트 · 한양대학교 ERICA · 배포 https://ai-x-9gx2.onrender.com · 저장소 github.com/choigeonhee2025/AI-X",
              font: FONT, size: 16, color: "555555",
            }),
          ],
        }),

        heading("1. 문제와 요구사항"),
        body(
          "한양대 ERICA 학생은 공강 시간에 캠퍼스 밖 식당에 다녀오고 다음 수업에 늦지 않을지 매번 감으로 " +
          "판단한다. 기존 맛집 지도 앱은 “거리”는 보여줘도 “이 공강 시간 안에 왕복이 가능한지”는 " +
          "알려주지 않는다는 점이 차별점이다. **요구사항**: 공강 시간·식사 시간·먹고 싶은 음식을 입력하면 " +
          "왕복 이동시간+식사시간(+대기시간)이 공강 시간 이내인 식당만 걸러 여유시간 순으로 보여줄 것. " +
          "**제약조건**: 캠퍼스 반경 3km 내 실존 음식점만 사용, 보행속도의 개인차 반영, 수 초 내 응답."
        ),

        heading("2. 데이터"),
        body(
          "**음식점(실측)** - 행정안전부 일반음식점 조회서비스 공공API로 안산시 전체 32,776건 중 캠퍼스 " +
          "반경 3km·영업중 3,647건 수집(Bessel TM 좌표를 WGS84로 변환). **이동시간(y, 실측)** - 팀원이 앱의 " +
          "출발/도착 버튼 또는 GPS 자동감지로 직접 측정한 왕복 보행 기록(회원·직선거리·시간대·요일·소요시간). " +
          "**혼잡도·대기시간(가상)** - 실결제 데이터 접근 권한이 없어 대학가 이용 패턴(점심·저녁 피크, 주말 " +
          "감소, 포아송분포 결제량)을 반영해 만든 시뮬레이션 데이터이며 data_type=SIMULATED로 명시해 실측과 " +
          "구분했다. 1차 42개 식당 중 이름 매칭 15개 → 2차에 DB 3,647개 전체에 restaurant_id로 직접 매칭된 " +
          "2,100만 행으로 교체했고, 상호명이 완전히 같은 식당 65쌍은 (이름, 주소) 조합으로 재식별했다."
        ),

        heading("3. 방법 — ML 과제 정의"),
        methodTable,
        body(
          "평가 지표는 두 과제 모두 **MAE(분)**, 베이스라인 대비 개선폭으로 비교. 대기시간 모델은 날짜로 " +
          "통째로 분할(평일=학습, 주말=테스트)했다가 데이터가 1주일뿐이라 학습이 주말 패턴을 한 번도 못 봐 " +
          "베이스라인보다 나쁜 결과가 나왔다 — 하루 안에서 분 단위로 60/20/20을 섞어 모든 요일이 고르게 " +
          "들어가도록 고쳐 누수를 막았다.",
          { spacing: { before: 120, after: 120, line: 276 } }
        ),

        heading("4. 결과"),
        resultTable,
        body(
          "대기시간 예측은 베이스라인 대비 MAE가 전체 영업시간 기준 약 6배(1.66→0.27분), 혼잡이 가장 " +
          "심한 점심시간대만 보면 약 5배(5.70→1.09분) 개선됐다. 음식점 커버리지도 15개 → 3,647개 " +
          "전체로 넓어져, 추천 결과 전원이 실제 추정 대기시간을 받는다(2026-11-25 기준 확인).",
          { spacing: { before: 120, after: 120, line: 276 } }
        ),

        heading("5. 해석과 한계"),
        body(
          "**의미** — 단순 거리 추천이 아니라 “왕복 후 식사까지 마치고 복귀 가능한가”를 분 단위로 " +
          "계산해 지각 위험을 줄이고, 혼잡도·예상 대기시간까지 더해 더 현실적인 의사결정을 돕는다. " +
          "**한계** — ① 이동시간 개인화 모델은 실측 trips가 아직 적어 베이스라인(고정 속도) 단계에 " +
          "머물러 있다. ② 혼잡도·대기시간은 실제 결제 데이터가 아닌 가상 시뮬레이션이라 공휴일·행사 등 " +
          "실제 상권 변동은 반영하지 못한다. ③ 서비스 범위가 안산시·캠퍼스 반경 3km로 한정되어 있다. " +
          "**개선 방향** — 실사용 trips 누적 후 이동시간 모델 재평가, 신고 기능으로 모인 사용자 피드백을 " +
          "데이터 정합성 개선에 반영, 대기시간 모델을 restaurant_id 평균 인코딩 회귀모델로 고도화."
        ),

        heading("6. AI 활용과 재현 정보"),
        body(
          "Claude Code(Claude Sonnet/Opus)를 페어 프로그래밍 도구로 활용해 Flask 백엔드·PostgreSQL 스키마 " +
          "설계, 두 ML 파이프라인(학습·평가·분할 전략 수정 포함), 프론트엔드(지도·공유·관리자 페이지 포함), " +
          "Render/Neon 배포까지 전 과정을 팀과 함께 진행했다. 모델 선정 기준과 한계 판단, 데이터 출처 확인은 " +
          "팀이 직접 검토한 뒤 AI로 코드화했다. **코드/데이터**: github.com/choigeonhee2025/AI-X (backend/ " +
          "폴더, requirements.txt로 재현 가능). **배포본**: https://ai-x-9gx2.onrender.com. **AI 작업 로그**: " +
          "본 보고서 작성에 사용한 대화 세션 전체(선택 제출)."
        ),
      ],
    },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(__dirname + "/final_report.docx", buf);
  console.log("saved");
});
