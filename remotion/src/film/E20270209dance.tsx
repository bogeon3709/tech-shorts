// 2027-02-09 쇼츠 '춤을 멈추지 못한 도시' (세로, Three.js 실사)
import { mk } from "./E20270129rideshorts";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-02-09_dance/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff";
export const E20270209dance = mk(A, ["춤을", "멈추지 못한", "도시"], { 1: ["1518년 · 스트라스부르", GOLD], 2: ["7월 14일", GOLD], 5: ["일주일 · 30명 이상", RED], 6: ["50~400명 · 기록마다 다름", RED], 7: ["의사들의 처방", ICE], 8: ["무대와 악사", GOLD], 9: ["재현 그림", GOLD], 11: ["가장 널리 알려진 가설", ICE], 12: ["아직도 풀리지 않은 수수께끼", GOLD] }, [], "", true);
export const ThumbDance = thumb("dance-mass", 60, ["한 달 내내", "춤만 췄다", "1518년, 도시가 겪은 일"], ["THEY DANCED", "FOR A MONTH", "a real city in 1518"]);
