// 2027-01-17~19 '우주에서 죽을 뻔한 사람들' 쇼츠 3편 (30~40초, 끝이 첫 장면으로 이어짐). 틀은 E20270109geoshorts 의 make·thumb.
import { make, thumb } from "./E20270109geoshorts";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";
const full = "4분 30초";
export const E20270117leonov = make({
  look: "select", full, hook: ["우주복이", "부풀어서", "못 들어간다"], cut: ["stuck", 300], open: ["puff", 130],
  rows: [["puff", 130, 300], ["eva65", 0, 330, "1965년 · 첫 우주유영", GOLD], ["eva65", 330, 560, "단 12분", ICE], ["puff", 0, 220, "풍선처럼 부푼 옷", RED],
    ["puff", 220, 330, "손발이 빠짐", RED], ["stuck", 60, 560, "통로에 못 들어감", RED], ["puff", 330, 640, "공기 빼는 중", ICE], ["lock", 60, 600, "머리부터", GREEN],
    ["eva65", 560, 719], ["puff", 90, 130]],
});
export const E20270118gemini8 = make({
  look: "select", full, hook: ["1초에 거의", "한 바퀴", "도는 우주선"], cut: ["cockpit", 300], open: ["spin", 180], span: 180,
  rows: [["spin", 180, 400], ["dock", 120, 290, "1966년 · 제미니 8호", GOLD], ["dock", 290, 470, "세계 첫 도킹", GREEN], ["pair", 0, 400, "저절로 도는 우주선", RED],
    ["spin", 400, 560, "더 빨라짐", RED], ["spin", 560, 719, "안 꺼지는 분사기", RED], ["cockpit", 150, 420, "기절 직전", RED], ["moon", 0, 500, "3년 뒤 · 1969년", GOLD],
    ["cockpit", 420, 640], ["spin", 0, 180]],
});
export const E20270119helmetwater = make({
  look: "select", full, hook: ["우주에서", "익사할", "뻔했다"], cut: ["iss", 300], open: ["drown", 220],
  rows: [["drown", 220, 400], ["iss", 0, 300, "2013년 실제 사고", GOLD], ["iss", 470, 719, "나온 지 44분", GOLD], ["pov", 60, 330, "헬멧 안에 물", RED],
    ["pov", 330, 640, "안 흘러내리는 물", ICE], ["drown", 400, 600, "눈·귀·코까지", RED], ["night", 240, 600, "줄 하나", GREEN], ["pump", 60, 600, "물 약 1.5리터", ICE],
    ["night", 0, 240], ["drown", 180, 220]],
});
export const ThumbLeonov = thumb("puff", 240, ["우주복이 부풀어", "못 돌아올 뻔", "1965년 실제 사고"], ["HIS SUIT", "SWELLED UP", "real accident, 1965"]);
export const ThumbGemini8 = thumb("spin", 300, ["달에 가기 전", "죽을 뻔한 날", "닐 암스트롱 · 1966년"], ["SPINNING", "OUT OF CONTROL", "Neil Armstrong, 1966"]);
export const ThumbHelmetwater = thumb("drown", 90, ["우주에서", "익사할 뻔했다", "2013년 실제 사고"], ["DROWNING", "IN SPACE", "real accident, 2013"]);
