import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

const W = 1080;
const SAFE = 110;

// 시험용 검사: 장면이 자리 잡은 뒤 화면 밖으로 나가거나, 잘리거나, 가려진 글자를 로그로 알린다 (tech_render.py 가 읽음)
const opaque = (h: Element) => {
  if (h.closest("svg") || ["IMG", "CANVAS", "VIDEO"].includes(h.tagName)) return true;
  const cs = getComputedStyle(h);
  if (Number(cs.opacity) < 0.3 || cs.visibility === "hidden") return false;
  if (cs.backgroundImage && cs.backgroundImage !== "none") return true;
  const m = cs.backgroundColor.match(/rgba?\(([^)]+)\)/);
  const a = m ? (m[1].split(",")[3] === undefined ? 1 : Number(m[1].split(",")[3])) : 0;
  if (a > 0.3) return true;
  return [...h.childNodes].some((n) => n.nodeType === 3 && (n.textContent || "").trim());
};

// 시험용 검사: 장면이 자리 잡은 뒤 화면 밖으로 나가거나 잘린 글자를 찾아 로그로 알린다 (render_remotion.py 가 읽음)
export const QAScan: React.FC<{ scenes: { start: number }[] }> = ({ scenes }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ref = React.useRef<HTMLDivElement>(null);
  React.useEffect(() => {
    // 각 장면이 자리 잡은 뒤 몇 프레임을 검사 (렌더러가 화면 밖에 미리 그리는 프레임도 있어 여러 번 본다)
    const checks = scenes.flatMap((s, i) => {
      const a = Math.round(s.start * fps), b = Math.round((scenes[i + 1]?.start ?? 1e9) * fps) - 3;
      return [36, 39, 42, 45].map((d) => a + d).filter((x) => x < b); // 등장·전환 동작이 끝난 뒤, 다음 장면 전까지만
    });
    if (!checks.includes(f) || !ref.current) return;
    const root = ref.current.closest("[data-qa-root]") as HTMLElement | null;
    if (!root) return;
    const o = root.getBoundingClientRect();
    const onscreen = Math.abs(o.left) < 1 && Math.abs(o.top) < 1; // 가려짐 검사는 실제 화면에 있을 때만 정확
    const bad: string[] = [];
    // 글자 자체가 차지하는 영역(Range)으로 잰다. 가운데 정렬용 전체 폭 상자는 무시된다.
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const txt = (n.textContent || "").trim();
      const el = n.parentElement;
      if (!txt || !el || el.closest("svg")) continue;
      const cs = getComputedStyle(el);
      if (cs.visibility === "hidden" || Number(cs.opacity) === 0) continue;
      range.selectNodeContents(n);
      const g = range.getBoundingClientRect();
      if (g.width === 0) continue;
      const left = g.left - o.left, right = g.right - o.left;
      if (left < SAFE - 12 || right > W - SAFE + 12) bad.push(`${txt} (휴대폰에서 잘림: 가로 ${Math.round(left)}~${Math.round(right)}, 안전 범위 ${SAFE}~${W - SAFE})`);
      else if (cs.overflow === "hidden" && el.scrollWidth > el.clientWidth + 2) bad.push(`${txt} (칸보다 김)`);
      else if (onscreen) {
        // 다른 그림·글자·말풍선이 이 글자 위를 덮고 있는지 (글자 위 15군데를 찍어 본다)
        let hit = false;
        for (const fy of [0.3, 0.5, 0.75]) for (const fx of [0.06, 0.3, 0.5, 0.7, 0.94]) {
          if (hit) break;
          const x = g.left + g.width * fx, y = g.top + g.height * fy;
          if (x < 0 || x > W || y < 0 || y > 1920) continue;
          let cover: Element | null = null;
          for (const h of document.elementsFromPoint(x, y)) {
            if (h === el || el.contains(h) || h.contains(el)) break;
            if (opaque(h)) { cover = h; break; }
          }
          if (cover) { bad.push(`${txt} (가려짐: ${(cover.textContent || cover.tagName).trim().slice(0, 12)})`); hit = true; }
        }
      }
    }
    console.log("QA_CHECK " + JSON.stringify({ frame: f, onscreen }));
    if (bad.length) console.log("QA_OVERFLOW " + JSON.stringify({ frame: f, bad }));
  }, [f]);
  return <div ref={ref} style={{ display: "none" }} />;
};

