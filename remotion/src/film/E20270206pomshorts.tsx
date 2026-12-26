// 2027-02-06~08 '폼페이 최후의 하루' 쇼츠 3편 (세로, Three.js 실사)
import { mk } from "./E20270129rideshorts";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-02-06_lockedroom/cuts.json";
import B from "../../../film/episodes/2027-02-07_oldbread/cuts.json";
import C from "../../../film/episodes/2027-02-08_ashshape/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff";
export const E20270206lockedroom = mk(A, ["닫은 문이", "다시는", "열리지 않았다"], { 1: ["폼페이 · 79년", GOLD], 2: ["하늘에서 돌비", RED], 3: ["재현 그림", GOLD], 5: ["1시간에 약 15cm", RED], 7: ["다음 날 아침", RED], 8: ["2024년 발견", GOLD], 9: ["금화와 귀걸이", GOLD] }, [7]);
export const E20270207oldbread = mk(B, ["1700년 넘게", "화덕 속에", "있던 빵"], { 1: ["폼페이 · 79년", GOLD], 2: ["빵 81개", GOLD], 3: ["낮 12시", RED], 4: ["하늘에서 돌비", RED], 5: ["다음 날 아침", RED], 7: ["1860년대", GOLD], 8: ["숯이 된 빵", GOLD], 9: ["여덟 조각 칼집", ICE] }, [3]);
export const E20270208ashshape = mk(C, ["이건 조각상이", "아니다", "빈 공간이었다"], { 1: ["폼페이의 재 속", GOLD], 2: ["1863년 · 석고", ICE], 4: ["모양만 남았다", GOLD], 5: ["금팔찌", GOLD], 6: ["엄마와 아이?", ICE], 7: ["2024년 유전자", ICE], 8: ["남성 · 혈연 아님", RED] }, []);
export const ThumbLockedroom = thumb("house-push", 300, ["닫은 문이", "안 열린다", "폼페이의 마지막 방"], ["THE DOOR", "NEVER OPENED", "a room in Pompeii"]);
export const ThumbOldbread = thumb("house-burnt3", 300, ["1700년 된", "이것의 정체", "화덕 속 81개"], ["1,700 YEARS", "IN THE OVEN", "81 loaves from Pompeii"]);
export const ThumbAshshape = thumb("cast-figure", 300, ["조각상이", "아니다", "재 속의 빈 공간"], ["NOT A", "SCULPTURE", "a hollow in the ash"]);
