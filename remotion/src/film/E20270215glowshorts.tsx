// 2027-02-15~17 '파란 가루' 쇼츠 3편 (세로, Three.js 실사)
import { mk } from "./E20270129rideshorts";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-02-15_bluepowder/cuts.json";
import B from "../../../film/episodes/2027-02-16_brokenmeter/cuts.json";
import C from "../../../film/episodes/2027-02-17_twohills/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff";
export const E20270215bluepowder = mk(A, ["빛나는 가루를", "피부에", "발랐더니"], { 1: ["재현 그림", ICE], 2: ["1987년 · 브라질", GOLD], 3: ["버려진 병원", GOLD], 4: ["집으로 가져왔다", ICE], 5: ["선물로 나눴다", ICE], 6: ["며칠 뒤", RED], 7: ["세슘", RED], 8: ["93그램", RED], 9: ["재현 그림", ICE] }, [7]);
export const E20270216brokenmeter = mk(B, ["고장 난 줄", "알았던", "측정기"], { 1: ["바늘이 안 내려온다", RED], 2: ["1987년 · 브라질", GOLD], 3: ["어디로 돌려도 최대", RED], 4: ["두 번째 측정기", ICE], 5: ["이것도 끝까지", RED], 6: ["문제의 가방", RED], 7: ["강에 버릴 뻔했다", RED], 8: ["직전에 막았다", ICE], 9: ["검사 11만 명 이상", GOLD] }, [5]);
export const E20270217twohills = mk(C, ["평범한", "언덕 속에", "묻힌 것"], { 1: ["설명용 단면", ICE], 2: ["오염된 쓰레기", RED], 3: ["1987년 · 브라질", GOLD], 4: ["집 7채 철거", RED], 5: ["사진과 인형까지", GOLD], 6: ["93그램", ICE], 7: ["트럭 275대 이상", RED], 8: ["30년마다 절반", ICE], 9: ["약 300년", RED] }, [1]);
export const ThumbBluepowder = thumb("glo-palm", 560, ["피부에", "발랐더니", "1987년, 파란 가루의 정체"], ["THEY RUBBED", "IT ON SKIN", "a true story, 1987"]);
export const ThumbBrokenmeter = thumb("glo-needle", 620, ["고장인 줄", "알았다", "두 번째 측정기도 끝까지"], ["NOT", "BROKEN", "the second one maxed out too"]);
export const ThumbTwohills = thumb("goi-hillcut", 660, ["이 언덕 속", "300년", "평범한 언덕이 아니다"], ["BURIED FOR", "300 YEARS", "not an ordinary hill"]);
