// 2027-01-21~23 '자기 몸으로 실험한 미친 사람들' 쇼츠 3편 (30~40초, 끝이 첫 장면으로 이어짐). 틀은 E20270109geoshorts 의 make·thumb.
import { make, thumb } from "./E20270109geoshorts";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";
const full = "4분";
export const E20270121rocketsled = make({
  look: "select", full, hook: ["로켓에 묶인 채", "1.4초 만에", "급정지"], cut: ["brake", 60], open: ["run", 120], span: 100,
  rows: [["run", 120, 330], ["launch", 0, 150, "1954년 · 미국", GOLD], ["run", 330, 560, "직접 탄 군의관", GOLD], ["launch", 150, 320, "시속 1,017km", RED],
    ["brake", 0, 420, "몸무게의 46배", RED], ["eye", 200, 719, "한동안 실명", RED], ["run", 540, 719, "더 빠르게?", GOLD], ["belt", 200, 660, "안전벨트", GREEN],
    ["brake", 420, 719], ["run", 20, 120]],
});
export const E20270122hearttube = make({
  look: "select", full, hook: ["자기 심장에", "관을", "넣은 의사"], cut: ["vein", 200], open: ["tube", 330],
  rows: [["tube", 330, 560], ["ward", 60, 220, "1929년 · 독일", GOLD], ["ward", 220, 400, "상사의 반대", RED], ["ward", 400, 660, "자기 팔에", RED],
    ["body", 60, 560, "팔 → 심장 65cm", GOLD], ["vein", 60, 560, "관을 꽂은 채로", RED], ["xray", 120, 660, "심장 안의 관", ICE], ["medal", 0, 600, "27년 뒤 · 노벨상", GOLD],
    ["body", 560, 719], ["tube", 290, 330]],
});
export const E20270123drinkbug = make({
  look: "select", full, hook: ["세균을", "통째로", "마셨다"], cut: ["bugs", 300], open: ["drink", 500],
  rows: [["drink", 500, 700], ["bugs", 60, 260, "1984년 · 호주", GOLD], ["acid", 0, 560, "스트레스 탓?", GOLD], ["bugs", 260, 480, "범인은 세균", GREEN],
    ["drink", 60, 500, "세균 배양액", GREEN], ["churn", 100, 560, "며칠 뒤", RED], ["drill", 60, 640, "심한 위염", RED], ["die", 60, 600, "2005년 · 노벨상", GOLD],
    ["bugs", 480, 719], ["drink", 460, 500]],
});
export const ThumbRocketsled = thumb("run", 640, ["로켓을 타고", "1.4초 만에 정지", "1954년 실제 실험"], ["1,017 KM/H", "TO ZERO", "in 1.4 seconds"]);
export const ThumbHearttube = thumb("tube", 600, ["자기 심장에", "관을 넣었다", "1929년 실제 실험"], ["TUBE INTO", "HIS OWN HEART", "real story, 1929"]);
export const ThumbDrinkbug = thumb("bugs", 560, ["이 세균을", "마셔 버렸다", "1984년 실제 실험"], ["HE DRANK", "THESE BACTERIA", "real story, 1984"]);
