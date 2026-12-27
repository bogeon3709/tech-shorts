// 2027-02-11~13 '니오스 호수' 쇼츠 3편 (세로, Three.js 실사)
import { mk } from "./E20270129rideshorts";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-02-11_redlake/cuts.json";
import B from "../../../film/episodes/2027-02-12_heavygas/cuts.json";
import C from "../../../film/episodes/2027-02-13_lakefountain/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff";
export const E20270211redlake = mk(A, ["하룻밤 만에", "빨개진", "호수"], { 1: ["니오스 호수", ICE], 2: ["1986년 · 카메룬", GOLD], 3: ["높이 약 100m", RED], 4: ["설명용 그림", GOLD], 5: ["200m 아래의 물", ICE], 6: ["녹아 있던 철분", RED], 7: ["공기를 만나 녹슬다", RED], 8: ["숨진 사람 1,746명", RED], 9: ["오늘의 니오스", ICE] }, [3]);
export const E20270212heavygas = mk(B, ["촛불이", "아래부터", "꺼지는 이유"], { 1: ["설명용 그림", GOLD], 2: ["공기의 1.5배 무게", RED], 3: ["1986년 · 카메룬", GOLD], 4: ["땅에 깔려 흐른다", RED], 5: ["두께 약 50m", RED], 6: ["전기가 없던 마을", ICE], 7: ["1,746명", RED], 8: ["높은 곳의 생존자", GOLD] }, []);
export const E20270213lakefountain = mk(C, ["전기 없이", "솟는", "분수"], { 1: ["높이 약 50m", ICE], 2: ["2001년 설치", GOLD], 3: ["바닥에 쌓인 가스", RED], 4: ["1986년 8월 21일", RED], 5: ["길이 200m 이상", ICE], 6: ["처음에만 펌프", GOLD], 7: ["거품이 밀어 올린다", ICE], 9: ["2019년 연구", GOLD] }, [4]);
export const ThumbRedlake = thumb("nyos-redlake", 50, ["하룻밤 만에", "빨개졌다", "1986년, 카메룬의 호수"], ["TURNED RED", "OVERNIGHT", "a real lake in Cameroon"]);
export const ThumbHeavygas = thumb("deep-heavy", 104, ["왜 아래부터", "꺼질까", "범인은 보이지 않는 가스"], ["THE LOWEST", "GOES FIRST", "an invisible heavy gas"]);
export const ThumbLakefountain = thumb("nyos-fount", 60, ["전기 없이", "50m", "이 분수의 진짜 정체"], ["50 METERS", "NO POWER", "why this fountain exists"]);
