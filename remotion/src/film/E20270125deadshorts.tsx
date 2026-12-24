// 2027-01-25~27 '인간이 만든 가장 위험한 물질 5가지' 쇼츠 3편 (30~40초, 끝이 첫 장면으로 이어짐). 틀은 E20270109geoshorts 의 make·thumb.
import { make, thumb } from "./E20270109geoshorts";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";
const full = "3분 30초";
export const E20270125firestuff = make({
  look: "select", full, hook: ["유리도", "콘크리트도", "태운다"], cut: ["spill", 420], open: ["burn", 100], span: 28,
  rows: [["burn", 100, 230], ["burn", 420, 540, "삼불화염소", RED], ["burn", 230, 420, "석면까지", RED], ["ash", 60, 560, "잿더미에도 불", GOLD],
    ["water", 140, 560, "물을 부으면 폭발", RED], ["spill", 0, 200, "1톤 유출", GOLD], ["spill", 200, 719, "콘크리트 30cm + 자갈 90cm", RED], ["chip", 60, 660, "반도체 공장", ICE],
    ["burn", 540, 719], ["burn", 72, 100]],
});
export const E20270126elephantfoot = make({
  look: "select", full, hook: ["옆에 5분만", "서 있어도", "위험하다"], cut: ["cool", 200], open: ["stand", 200],
  rows: [["stand", 200, 470], ["reactor", 60, 560, "1986년 · 체르노빌", GOLD], ["lava", 60, 640, "녹은 핵연료", RED], ["cool", 60, 660, "코끼리 발", RED],
    ["cart", 0, 560, "카메라 투입", ICE], ["stand", 470, 719, "드릴도 실패", GOLD], ["shot", 160, 640, "철갑탄", RED], ["cart", 560, 719, "지금도 지하에", GOLD],
    ["shot", 640, 719], ["stand", 160, 200]],
});
export const E20270127antitruck = make({
  look: "select", full, hook: ["반 그램에", "도시 하나가", "사라진다"], cut: ["anni", 200], open: ["city", 110],
  rows: [["city", 110, 400], ["anni", 30, 330, "반물질", GOLD], ["anni", 316, 470, "무게가 모두 에너지로", GOLD], ["trap", 60, 660, "자석으로 띄움", ICE],
    ["truck", 0, 330, "2026년 3월", GOLD], ["truck", 330, 719, "세계 최초 배달", GREEN], ["count", 0, 600, "반양성자 92개", ICE], ["years", 40, 660, "5억 년", RED],
    ["count", 600, 719], ["city", 70, 110]],
});
export const ThumbFirestuff = thumb("burn", 480, ["유리도", "불태운다", "1950년대 실제 사고"], ["IT BURNS", "GLASS", "real spill, 1950s"]);
export const ThumbElephantfoot = thumb("stand", 420, ["옆에 5분만", "있어도 위험", "체르노빌 지하"], ["5 MINUTES", "COULD KILL", "Chernobyl, 1986"]);
export const ThumbAntitruck = thumb("city", 330, ["반 그램에", "도시가 사라진다", "트럭으로 옮긴 반물질"], ["HALF A GRAM", "ONE CITY", "antimatter, by truck"]);
