// film 자동 화면 검사 (12/11 사용자: "이런 실수 무조건 없게"): 줄마다 자리 잡은 뒤 + 줄 중간 프레임에서
//  ① 글자(HTML·SVG 모두)가 좌우 안전 여백(110px) 밖으로 나감  ② 글자가 화면 위·아래 밖  ③ 다른 그림·글자가 글자를 덮음
// 을 찾아 QA_OVERFLOW 로그를 남김 → pipeline/film.final 이 읽고 하나라도 있으면 업로드하지 않음.
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";


const isText = (h: Element) => h.tagName === "text" || h.tagName === "tspan";
const opaque = (h: Element) => {
  if (["IMG", "CANVAS", "VIDEO"].includes(h.tagName)) return false; // 배경 사진(3D)은 글자 아래가 정상
  if (h.tagName === "svg" || h.tagName === "g" || h.tagName === "defs") return false;
  if (h.closest("svg")) {
    const cs = getComputedStyle(h);
    if (Number(cs.opacity) < 0.3 || cs.visibility === "hidden") return false;
    const fill = cs.fill || "", stroke = cs.stroke || "";
    const vis = (c: string) => c && c !== "none" && !/rgba\([^)]*,\s*0(\.0*)?\)/.test(c);
    return vis(fill) || (vis(stroke) && parseFloat(cs.strokeWidth || "0") >= 6);
  }
  const cs = getComputedStyle(h);
  if (Number(cs.opacity) < 0.3 || cs.visibility === "hidden") return false;
  if (cs.backgroundImage && cs.backgroundImage !== "none" && !cs.backgroundImage.includes("gradient")) return true;
  const m = cs.backgroundColor.match(/rgba?\(([^)]+)\)/);
  const a = m ? (m[1].split(",")[3] === undefined ? 1 : Number(m[1].split(",")[3])) : 0;
  if (a > 0.5) return true;
  return [...h.childNodes].some((n) => n.nodeType === 3 && (n.textContent || "").trim());
};

const visibleChain = (el: Element) => {
  for (let e: Element | null = el; e; e = e.parentElement) {
    const cs = getComputedStyle(e);
    if (cs.visibility === "hidden" || cs.display === "none" || Number(cs.opacity) < 0.15) return false;
  }
  return true;
};

// 잘라 보이는 상자(overflow hidden, svg 바깥) 안에서 실제로 보이는 부분만 남김. 다 잘려 안 보이면 null
const clipRect = (el: Element, g: DOMRect): DOMRect | null => {
  let l = g.left, r = g.right, t = g.top, b = g.bottom;
  for (let e = el.parentElement; e; e = e.parentElement) {
    const cs = getComputedStyle(e);
    const clips = e.tagName === "svg" ? cs.overflow !== "visible" : cs.overflow === "hidden" || cs.overflowX === "hidden" || cs.overflowY === "hidden";
    if (!clips) continue;
    const c = e.getBoundingClientRect();
    l = Math.max(l, c.left); r = Math.min(r, c.right); t = Math.max(t, c.top); b = Math.min(b, c.bottom);
  }
  if (r - l < 4 || b - t < 4) return null;
  return new DOMRect(l, t, r - l, b - t);
};

export const FilmQA: React.FC<{ starts: number[]; end: number }> = ({ starts, end }) => {
  const f = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const SAFE = W > H ? 60 : 110; // 가로 영상은 좌우가 안 잘리므로 여백을 조금만
  const ref = React.useRef<HTMLDivElement>(null);
  React.useEffect(() => {
    // 5프레임마다 검사 (움직이는 그림이 글자를 지나가는 것도 잡게). 장면 시작 직후 등장 동작 18프레임과 다음 장면 직전 4프레임은 뺌
    const i = starts.findIndex((s0, k) => f >= Math.round(s0 * fps) && f < Math.round((starts[k + 1] ?? end) * fps));
    const a = i >= 0 ? Math.round(starts[i] * fps) : 0, b = i >= 0 ? Math.round((starts[i + 1] ?? end) * fps) : 0;
    const checks = i >= 0 && f % 5 === 0 && f >= a + 18 && f <= b - 4 ? [f] : [];
    if (!checks.includes(f) || !ref.current) return;
    // FilmStyle 로 감싸지 않은 편(12/20 이후 대부분)은 화면 크기만 한 가장 바깥 상자를 뿌리로 씀 (12/26: 여기서 조용히 빠져나가 검사가 한 번도 안 돌았음)
    let root = ref.current.closest("[data-qa-root]") as HTMLElement | null;
    if (!root) for (let e = ref.current.parentElement; e; e = e.parentElement) if (e.offsetWidth === W && e.offsetHeight === H) root = e;
    if (!root) { console.log("QA_OVERFLOW " + JSON.stringify({ frame: f, bad: ["검사할 화면 뿌리를 못 찾음"] })); return; }
    const o = root.getBoundingClientRect();
    const onscreen = Math.abs(o.left) < 1 && Math.abs(o.top) < 1;
    const bad: string[] = [];
    const items: { el: Element; txt: string; g: DOMRect }[] = [];
    // HTML 글자
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const txt = (n.textContent || "").trim();
      const el = n.parentElement;
      if (!txt || !el || el.closest("svg") || el.closest("[data-qa-skip]")) continue;
      if (!visibleChain(el)) continue;
      range.selectNodeContents(n);
      const g0 = range.getBoundingClientRect();
      if (g0.width === 0) continue;
      const g = clipRect(el, g0);
      if (!g) continue;
      items.push({ el, txt, g });
    }
    // SVG 글자
    root.querySelectorAll("svg text").forEach((el) => {
      const txt = (el.textContent || "").trim();
      if (!txt || el.closest("[data-qa-skip]") || !visibleChain(el)) return;
      const g0 = el.getBoundingClientRect();
      if (g0.width === 0) return;
      const g = clipRect(el, g0);
      if (!g) return;
      items.push({ el, txt, g });
    });
    for (const { el, txt, g } of items) {
      const left = g.left - o.left, right = g.right - o.left, top = g.top - o.top, bottom = g.bottom - o.top;
      if (left < SAFE - 14 || right > W - SAFE + 14) { bad.push(`${txt} (휴대폰에서 잘림: 가로 ${Math.round(left)}~${Math.round(right)})`); continue; }
      if (top < 40 || bottom > H - 40) { bad.push(`${txt} (위·아래 화면 밖)`); continue; }
      if (!onscreen) continue;
      let hit = false;
      for (const fy of [0.35, 0.6]) for (const fx of [0.08, 0.3, 0.5, 0.7, 0.92]) {
        if (hit) break;
        const x = g.left + g.width * fx, y = g.top + g.height * fy;
        const pe = el.closest("svg") ? null : el.parentElement; // SVG 글자는 부모가 그림 전체라 묶음 예외를 쓰지 않음
        // (가) 글자 아래에 깔린 다른 그림이 글자를 반쯤 걸치면 겹침 (받침 상자처럼 글자를 다 감싸면 정상)
        let below = false;
        for (const h of document.elementsFromPoint(x, y)) {
          if (h === el || el.contains(h)) { below = true; continue; }
          if (!below || h.contains(el)) continue;
          if (pe && pe !== root && pe.contains(h)) continue;
          if (h.closest("[data-qa-skip]")) continue;
          const hr = h.getBoundingClientRect();
          if (hr.width * hr.height > 0.6 * W * H) continue;
          if (!opaque(h) || isText(h)) continue;
          const inside = hr.left <= g.left + 4 && hr.right >= g.right - 4 && hr.top <= g.top + 4 && hr.bottom >= g.bottom - 4;
          if (!inside) { bad.push(`${txt} (그림과 겹침: ${h.tagName})`); hit = true; break; }
        }
        if (hit) break;
        for (const h of document.elementsFromPoint(x, y)) {
          if (h === el || el.contains(h) || h.contains(el)) break;
          if (pe && pe !== root && pe.contains(h)) continue; // 같은 글자 묶음 안의 강조 칠·겹친 글자 (스타일 장식)
          if (h.closest("[data-qa-skip]")) continue;
          const hr = h.getBoundingClientRect();
          if (hr.width * hr.height > 0.6 * W * H) continue; // 화면 전체 덮개 (그림자·결·빛 효과)
          if (isText(h) && h !== el) { bad.push(`${txt} (다른 글자와 겹침: ${(h.textContent || "").trim().slice(0, 12)})`); hit = true; break; }
          if (opaque(h)) { bad.push(`${txt} (가려짐: ${(h.textContent || h.tagName).trim().slice(0, 12)})`); hit = true; break; }
        }
      }
    }
    // (다) 글자끼리 세로로 살짝만 물린 것 (점 검사로는 안 잡힘): 글자 상자에서 실제 획이 있는 가운데 부분끼리 겹치면 겹침
    if (onscreen) for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const p = items[i], q = items[j];
      if (p.el.closest("svg") || q.el.closest("svg") || p.el === q.el || p.el.contains(q.el) || q.el.contains(p.el)) continue;
      if (p.el.parentElement === q.el.parentElement) continue; // 같은 글자 묶음 (강조용으로 겹쳐 쓴 글자)
      const ox = Math.min(p.g.right, q.g.right) - Math.max(p.g.left, q.g.left);
      const oy = Math.min(p.g.bottom - p.g.height * 0.2, q.g.bottom - q.g.height * 0.2) - Math.max(p.g.top + p.g.height * 0.22, q.g.top + q.g.height * 0.22);
      if (ox > 8 && oy > 2) bad.push(`${p.txt} (글자끼리 물림 ${Math.round(oy)}px: ${q.txt.slice(0, 12)})`);
    }
    console.log("QA_CHECK " + JSON.stringify({ frame: f, onscreen, n: items.length }));
    if (bad.length) console.log("QA_OVERFLOW " + JSON.stringify({ frame: f, bad }));
  }, [f]);
  return <div ref={ref} style={{ display: "none" }} />;
};
