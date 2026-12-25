// 2027-02-02~04 '공룡이 멸종한 그날' 쇼츠 3편 (세로, Three.js 실사)
import { mk } from "./E20270129rideshorts";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-02-02_glassrain/cuts.json";
import B from "../../../film/episodes/2027-02-03_megawave/cuts.json";
import C from "../../../film/episodes/2027-02-04_survivor/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
export const E20270202glassrain = mk(A, ["하늘에서", "유리가", "쏟아졌다"], { 1: ["6,600만 년 전", GOLD], 2: ["소행성 충돌", RED], 3: ["녹은 바위 → 유리", ICE], 4: ["충돌 15분 뒤", RED], 5: ["3,000km 밖의 강", GOLD], 6: ["재현 장면", GOLD], 8: ["미국 노스다코타", GOLD], 9: ["아가미 속 유리구슬", ICE] }, [2]);
export const E20270203megawave = mk(B, ["파도 높이", "1.5km", "실화다"], { 1: ["555m 탑과 비교", ICE], 2: ["6,600만 년 전", GOLD], 3: ["초속 20km", RED], 4: ["깊이 30km", RED], 5: ["높이 1.5km", RED], 6: ["해일의 3만 배", RED], 7: ["하루 만에", GOLD], 8: ["2016년 시추", ICE], 9: ["숯", GOLD] }, [4]);
export const E20270204survivor = mk(C, ["당신은 어제", "공룡을", "먹었다"], { 1: ["6,600만 년 전", GOLD], 2: ["티라노사우루스", RED], 3: ["약 2년", RED], 4: ["살아남은 공룡", GREEN], 5: ["작고 땅에 사는", ICE], 6: ["흙 속의 씨앗", GOLD], 7: ["새 = 공룡", GREEN], 9: ["공룡의 후손", GREEN] }, []);
export const ThumbGlassrain = thumb("creek-glassup", 540, ["하늘에서", "유리가 쏟아졌다", "공룡이 멸종한 날"], ["IT RAINED", "GLASS", "the day the dinosaurs died"]);
export const ThumbMegawave = thumb("gulf-under", 540, ["파도 높이", "1.5km", "실제로 있었다"], ["A WAVE", "1.5 KM HIGH", "it really happened"]);
export const ThumbSurvivor = thumb("now-heneye", 540, ["이 닭은", "공룡이다", "그날 살아남은 후손"], ["THIS IS", "A DINOSAUR", "the ones that survived"]);
