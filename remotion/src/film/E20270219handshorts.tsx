// 2027-02-19~21 '손이 나를 꽉 잡았다' 쇼츠 3편 (세로, Three.js 실사)
import { mk } from "./E20270129rideshorts";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-02-19_toilet/cuts.json";
import B from "../../../film/episodes/2027-02-20_cantrise/cuts.json";
import C from "../../../film/episodes/2027-02-21_newjob/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
export const E20270219toilet = mk(A, ["화장실", "간 사람만", "살았다"], { 1: ["2013년 · 나이지리아", GOLD], 2: ["새벽 5시쯤", GOLD], 3: ["잠긴 선실", ICE], 4: ["해적 때문에 잠금", RED], 5: ["전복", RED], 6: ["잠긴 문이 벽이 됐다", RED], 7: ["남아 있던 공기", ICE], 8: ["약 60시간", GOLD], 9: ["재현 그림", ICE] }, [5, 9]);
export const E20270220cantrise = mk(B, ["물 밖으로", "나오면", "죽는다"], { 1: ["바다 밑 60시간", GOLD], 2: ["수심 30m = 압력 4배", ICE], 3: ["녹아든 질소", GOLD], 4: ["갑자기 압력이 풀리면", RED], 5: ["핏속 거품", RED], 6: ["잠수종", ICE], 7: ["아직 못 나온다", RED], 8: ["감압 약 60시간", GOLD] }, [4]);
export const E20270221newjob = mk(C, ["죽다 살아난", "남자의", "새 직업"], { 1: ["바다 밑 60시간", GOLD], 2: ["재현 그림", ICE], 3: ["다시는 안 간다", RED], 4: ["가라앉는 꿈", RED], 5: ["2015년", GOLD], 6: ["직업 잠수부", GREEN], 7: ["증서를 건넨 사람은?", GOLD], 8: ["그 손을 잡아 준", ICE], 9: ["바로 그 잠수부", GREEN] }, [2]);
export const ThumbToilet = thumb("hint-wc", 420, ["화장실", "간 사람만", "12명 중 1명이 살았다"], ["HE WENT TO", "THE TOILET", "1 of 12 survived"]);
export const ThumbCantrise = thumb("hund-stop", 420, ["물 밖으로", "나오면 죽는다", "살아서 발견됐는데 왜?"], ["ALIVE, BUT", "CAN'T GO UP", "surfacing would kill him"]);
export const ThumbNewjob = thumb("hmac-grab2", 420, ["죽다 살아난 뒤", "고른 직업", "바다 밑 60시간 생존자"], ["HE SURVIVED", "THEN DID THIS", "60 hours under the sea"]);
