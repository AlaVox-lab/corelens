// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AlaVox-lab
//
// Bố cục sơ đồ quy trình thực tế (#315): đặt các trạng thái vào lưới và vẽ đường cong cho từng cạnh,
// bằng `@dagrejs/dagre` (MIT). Hàm thuần — nhận mã trạng thái và các cạnh, trả toạ độ — nên không
// biết trạng thái nào, và chạy được ngoài trình duyệt.
//
// Dagre trả đường đi của cạnh dưới dạng dãy điểm, kể cả cạnh quay ngược (trả về làm lại, mở lại).
// Vẽ đường cong qua các điểm đó, thay vì để thư viện vẽ sơ đồ nối hai tay cầm, thì cạnh quay ngược
// đi vòng ngoài thay vì cuộn lại trên chính nút.

import dagre from "@dagrejs/dagre";

export type HuongBoCuc = "LR" | "TB";

/** Kích thước một nút trạng thái, điểm ảnh. Phải khớp CSS `.sdq-nut`. */
export const RONG_NUT = 144;
export const CAO_NUT = 88;
/** Cao của chip số trên cạnh; dagre chừa chỗ cho nó giữa hai hàng nút. */
export const CAO_NHAN_CANH = 26;

export type CanhDauVao = {
  tu: string;
  den: string;
  /** Bề rộng chip số đặt giữa cạnh, để dagre chừa chỗ. */
  rongNhan: number;
  /** Bề dày nét vẽ, để cạnh song song ngược chiều không đè lên nhau. */
  beDay: number;
};

export type NutBoCuc = { ma: string; x: number; y: number };

export type CanhBoCuc = {
  tu: string;
  den: string;
  /** Thuộc tính `d` của đường cong SVG. */
  d: string;
  nhanX: number;
  nhanY: number;
};

/** Hình chữ nhật trong toạ độ sơ đồ: góc trên trái và kích thước. */
export type KhungVe = { x: number; y: number; rong: number; cao: number };

export type KetQuaBoCuc = {
  /** Góc trên trái của nút, như React Flow đòi. */
  nut: NutBoCuc[];
  canh: CanhBoCuc[];
  rong: number;
  cao: number;
  /**
   * Khung bao MỌI thứ được vẽ — nút, đường cong, chip số, mũi tên. Đường quay ngược đi vòng ra ngoài hàng nút,
   * nên khung chỉ bao các nút (cách React Flow tự đưa sơ đồ về vừa khung) cắt mất phần vòng đó ở mép.
   */
  khung: KhungVe;
};

type Diem = { x: number; y: number };

/** Lề quanh khung vẽ: nửa nét dày nhất cộng mũi tên. */
const LE_KHUNG = 12;

/**
 * Đường cong mượt đi qua mọi điểm (Catmull–Rom đổi sang Bézier bậc ba), kèm các điểm định hình nó. Mỗi đoạn Bézier
 * nằm trọn trong bao lồi của bốn điểm điều khiển, nên khung bao các điểm này chứa trọn đường cong.
 */
function duongMem(p: Diem[]): { d: string; bao: Diem[] } {
  if (p.length < 2) return { d: "", bao: p };
  const r = (n: number) => Math.round(n * 10) / 10;
  let d = `M${r(p[0].x)},${r(p[0].y)}`;
  if (p.length === 2) return { d: `${d} L${r(p[1].x)},${r(p[1].y)}`, bao: p };
  const bao: Diem[] = [...p];
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[i - 1] ?? p[i];
    const p1 = p[i];
    const p2 = p[i + 1];
    const p3 = p[i + 2] ?? p2;
    const c1 = { x: p1.x + (p2.x - p0.x) / 6, y: p1.y + (p2.y - p0.y) / 6 };
    const c2 = { x: p2.x - (p3.x - p1.x) / 6, y: p2.y - (p3.y - p1.y) / 6 };
    bao.push(c1, c2);
    d += ` C${r(c1.x)},${r(c1.y)} ${r(c2.x)},${r(c2.y)} ${r(p2.x)},${r(p2.y)}`;
  }
  return { d, bao };
}

/**
 * Véc-tơ dịch sang bên phải hướng đi của đường, dài `doi` điểm ảnh — để hai cạnh ngược chiều giữa
 * cùng hai trạng thái nằm cạnh nhau thay vì đè lên nhau.
 */
function dichSangPhai(p: Diem[], doi: number): Diem {
  const dau = p[0];
  const cuoi = p[p.length - 1];
  const dx = cuoi.x - dau.x;
  const dy = cuoi.y - dau.y;
  const dai = Math.hypot(dx, dy) || 1;
  // Pháp tuyến bên phải hướng đi, trong hệ toạ độ màn hình (trục y hướng xuống)
  return { x: (-dy / dai) * doi, y: (dx / dai) * doi };
}

export function boCucSoDo(ma: string[], canh: CanhDauVao[], huong: HuongBoCuc): KetQuaBoCuc {
  const g = new dagre.graphlib.Graph();
  g.setGraph({ rankdir: huong, nodesep: 36, ranksep: 40, edgesep: 18, marginx: 24, marginy: 28 });
  g.setDefaultEdgeLabel(() => ({}));
  for (const m of ma) g.setNode(m, { width: RONG_NUT, height: CAO_NUT });
  for (const c of canh) {
    // Chip số là một nút giả giữa cạnh trong dagre: kích thước nó khai theo chiều của hàng
    g.setEdge(c.tu, c.den, { width: c.rongNhan, height: CAO_NHAN_CANH, labelpos: "c" });
  }
  dagre.layout(g);

  const nut: NutBoCuc[] = ma.map((m) => {
    const n = g.node(m);
    return { ma: m, x: n.x - RONG_NUT / 2, y: n.y - CAO_NUT / 2 };
  });

  // Khung vẽ thật: bắt đầu từ các nút, nới ra theo từng đường cong và chip số
  let trai = Infinity;
  let tren = Infinity;
  let phai = -Infinity;
  let duoi = -Infinity;
  const noi = (x1: number, y1: number, x2: number, y2: number) => {
    trai = Math.min(trai, x1);
    tren = Math.min(tren, y1);
    phai = Math.max(phai, x2);
    duoi = Math.max(duoi, y2);
  };
  for (const n of nut) noi(n.x, n.y, n.x + RONG_NUT, n.y + CAO_NUT);

  const coNguoc = new Set(canh.map((c) => `${c.tu}\u0000${c.den}`));
  const ketQuaCanh: CanhBoCuc[] = canh.map((c) => {
    const e = g.edge(c.tu, c.den);
    let diem: Diem[] = e.points ?? [];
    const giua = diem[Math.floor(diem.length / 2)];
    let nhan: Diem = { x: e.x ?? giua?.x ?? 0, y: e.y ?? giua?.y ?? 0 };
    // Có cạnh ngược chiều giữa cùng hai trạng thái: mỗi cạnh lệch sang bên phải hướng đi của nó
    if (diem.length >= 2 && coNguoc.has(`${c.den}\u0000${c.tu}`)) {
      const dich = dichSangPhai(diem, c.beDay / 2 + 7);
      diem = diem.map((d) => ({ x: d.x + dich.x, y: d.y + dich.y }));
      nhan = { x: nhan.x + dich.x, y: nhan.y + dich.y };
    }
    const duong = duongMem(diem);
    for (const p of duong.bao) noi(p.x, p.y, p.x, p.y);
    noi(nhan.x - c.rongNhan / 2, nhan.y - CAO_NHAN_CANH / 2, nhan.x + c.rongNhan / 2, nhan.y + CAO_NHAN_CANH / 2);
    return { tu: c.tu, den: c.den, d: duong.d, nhanX: nhan.x, nhanY: nhan.y };
  });

  const dd = g.graph();
  const khung: KhungVe =
    trai === Infinity
      ? { x: 0, y: 0, rong: 0, cao: 0 }
      : { x: trai - LE_KHUNG, y: tren - LE_KHUNG, rong: phai - trai + 2 * LE_KHUNG, cao: duoi - tren + 2 * LE_KHUNG };
  return { nut, canh: ketQuaCanh, rong: dd.width ?? 0, cao: dd.height ?? 0, khung };
}
