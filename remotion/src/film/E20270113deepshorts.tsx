// 2027-01-13~15 '땅을 잘못 팠더니' 쇼츠 3편 (30~40초, 밝은 첫 화면, 끝이 첫 장면으로 이어짐). 틀은 E20270109geoshorts 의 make·thumb.
import { make, thumb } from "./E20270109geoshorts";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";
export const E20270113lakehole = make({
  look: "select", hook: ["구멍 하나에", "호수가", "사라졌다"], cut: ["vortex", 60], open: ["vortex", 540],
  rows: [["vortex", 540, 640], ["rig", 0, 170, "1980년 · 깊이 3m 호수", GOLD], ["section", 180, 470, "호수 밑 소금 광산", RED], ["rig", 280, 560, "시추탑 45m", GOLD],
    ["vortex", 100, 270, "지름 400m", RED], ["vortex", 270, 470, "바지선 11척", RED], ["falls", 400, 680, "폭포 50m", ICE], ["lift", 60, 640, "전원 생존", GREEN],
    ["section", 480, 719], ["vortex", 500, 540]],
});
export const E20270114hellgate = make({
  look: "select", hook: ["수십 년째", "꺼지지 않는", "구멍"], cut: ["crater", 520], open: ["collapse", 600],
  rows: [["collapse", 600, 690], ["crater", 60, 380, "지름 70m", RED], ["collapse", 20, 250, "1971년? 기록 없음", GOLD], ["collapse", 490, 600, "불을 붙임", RED],
    ["crater", 380, 660, "50년 넘게", RED], ["descent", 0, 300, "2013년", GOLD], ["descent", 330, 640, "살아 있는 세균", GREEN], ["dying", 60, 640, "약해지는 불", ICE],
    ["crater", 200, 400], ["collapse", 560, 600]],
});
export const E20270115deepest = make({
  look: "select", hook: ["12km를 팠더니", "돌이", "물러졌다"], cut: ["snap", 236], open: ["shaft", 620],
  rows: [["shaft", 620, 719], ["tower", 0, 430, "1970년 · 소련", GOLD], ["depth", 120, 640, "에베레스트보다 깊게", ICE], ["snap", 120, 420, "파이프 5km 끊어짐", RED],
    ["shaft", 180, 560, "12,262m", GOLD], ["plastic", 0, 90, "180도", RED], ["plastic", 70, 560, "저절로 메워지는 구멍", RED], ["cap", 80, 680, "지금 남은 것", GOLD],
    ["tower", 430, 719], ["shaft", 580, 620]],
});
export const ThumbLakehole = thumb("vortex", 300, ["구멍 하나에", "호수가 사라졌다", "1980년 실제 사고"], ["ONE HOLE", "ATE A LAKE", "real accident, 1980"]);
export const ThumbHellgate = thumb("collapse", 610, ["수십 년째", "안 꺼지는 불", "지옥의 문"], ["BURNING", "FOR DECADES", "the Gates of Hell"]);
export const ThumbDeepest = thumb("shaft", 660, ["땅을", "12km 팠더니", "세계에서 가장 깊은 구멍"], ["DRILLING", "12 KM DOWN", "deepest hole on Earth"]);
