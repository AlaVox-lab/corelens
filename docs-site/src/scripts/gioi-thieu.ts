// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AlaVox-lab
//
// Chuyển động của trang giới thiệu và trang Tải về. Mọi thứ đọc được khi chưa chạy mã và khi người xem bật giảm
// chuyển động; mã chỉ thêm vào:
//   1. vào trang một lần: tiêu đề trồi lên, chữ và nút hiện dần, cụm ảnh đứng yên dần;
//   2. cụm mảnh giao diện ở đầu trang đổi bộ mỗi 2,8 giây (một hồ sơ đi từ lúc gửi tới lúc khai phá), có nút dừng;
//   3. câu chốt "Quy trình là dữ liệu" ráp từng chữ cái lại khi cuộn tới, ráp xong trước giữa màn;
//   4. chọn sáng/tối, lưu cùng khóa với Starlight; menu một màn trên điện thoại.

const goc = document.documentElement;
const giam = matchMedia("(prefers-reduced-motion: reduce)").matches;
const dienThoai = matchMedia("(max-width: 639px)").matches;

// 1. Vào trang
const hero = document.querySelector<HTMLElement>("[data-enter]");
if (hero && !giam) {
  const h1 = hero.querySelector("h1");
  if (h1 && !h1.querySelector(".enter-mask")) {
    h1.innerHTML = `<span class="enter-mask"><span class="enter-line">${h1.innerHTML}</span></span>`;
  }
  hero.querySelectorAll<HTMLElement>(".hero__lead, .hero__note, .hero__act > *, .release").forEach((el, i) => {
    el.classList.add("enter-up");
    el.style.transitionDelay = `${360 + i * 60}ms`;
  });
  hero.querySelector(".collage")?.classList.add("enter-media");
  requestAnimationFrame(() => requestAnimationFrame(() => goc.classList.remove("m-enter")));
} else {
  goc.classList.remove("m-enter");
}

// 2. Cụm mảnh giao diện
const cum = document.querySelector<HTMLElement>(".collage");
if (cum) {
  const bo = [...cum.querySelectorAll<HTMLElement>(".set")];
  const nut = cum.querySelector<HTMLButtonElement>(".collage__pause");
  let i = 0;
  let hen: number | null = null;
  const hien = (n: number) =>
    bo.forEach((b, k) => {
      b.classList.toggle("is-on", k === n);
      b.setAttribute("aria-hidden", k === n ? "false" : "true");
    });
  const chay = () => {
    hen = window.setInterval(() => {
      i = (i + 1) % bo.length;
      hien(i);
    }, 2800);
    if (nut) {
      nut.setAttribute("aria-pressed", "false");
      nut.setAttribute("aria-label", "Dừng đổi ảnh");
      nut.dataset.dang = "chay";
    }
  };
  const dung = () => {
    if (hen !== null) clearInterval(hen);
    hen = null;
    if (nut) {
      nut.setAttribute("aria-pressed", "true");
      nut.setAttribute("aria-label", "Tiếp tục đổi ảnh");
      nut.dataset.dang = "dung";
    }
  };
  cum.classList.add("is-live");
  hien(0);
  nut?.addEventListener("click", () => (hen !== null ? dung() : chay()));
  if (giam || dienThoai) {
    if (nut) nut.hidden = true;
  } else {
    chay();
    document.addEventListener("visibilitychange", () => {
      if (document.hidden && hen !== null) {
        clearInterval(hen);
        hen = null;
      } else if (!document.hidden && nut?.dataset.dang === "chay" && hen === null) chay();
    });
  }
}

// 3. Câu chốt ráp chữ
const cau = document.querySelector<HTMLElement>("[data-assemble]");
if (cau && !giam) {
  const ngauNhien = (a: number, b: number) => a + Math.random() * (b - a);
  const chu: HTMLElement[] = [];
  cau.querySelectorAll<HTMLElement>(".w").forEach((w) => {
    const tu = w.textContent ?? "";
    w.textContent = "";
    for (const c of tu) {
      const s = document.createElement("span");
      s.className = "ch";
      s.textContent = c;
      s.dataset.x = String(ngauNhien(-160, 160));
      s.dataset.y = String(ngauNhien(80, 260));
      s.dataset.r = String(ngauNhien(-40, 40));
      w.appendChild(s);
      chu.push(s);
    }
  });
  const muc = cau.closest("section")!;
  const em = (t: number) => 1 - Math.pow(1 - t, 3);
  let cho = false;
  const ve = () => {
    cho = false;
    const r = muc.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, (innerHeight - r.top) / (innerHeight * 0.55)));
    chu.forEach((c, k) => {
      const t = em(Math.min(1, Math.max(0, p * 1.6 - (k / chu.length) * 0.6)));
      const q = 1 - t;
      c.style.transform = q
        ? `translate(${Number(c.dataset.x) * q}px, ${Number(c.dataset.y) * q}px) rotate(${Number(c.dataset.r) * q}deg)`
        : "none";
      c.style.opacity = String(0.15 + 0.85 * t);
    });
  };
  addEventListener("scroll", () => {
    if (!cho) {
      cho = true;
      requestAnimationFrame(ve);
    }
  }, { passive: true });
  addEventListener("resize", ve);
  ve();
}

// 3b. Video giới thiệu: không tiếng, tự chạy lặp khi cuộn tới, dừng khi ra khỏi màn để khỏi tốn máy. Người xem
// bật giảm chuyển động thì không tự chạy: hiện ảnh bìa và thanh điều khiển để tự bấm.
const phim = document.querySelector<HTMLVideoElement>("[data-phim]");
if (phim) {
  if (giam) {
    phim.controls = true;
    phim.loop = false;
  } else {
    const thu = () => phim.play().catch(() => {
      phim.controls = true; // trình duyệt chặn tự chạy: để người xem tự bấm
    });
    new IntersectionObserver(
      ([muc]) => (muc.isIntersecting ? thu() : phim.pause()),
      { threshold: 0.35 },
    ).observe(phim);
  }
}

// 3c. Hiện dần khi cuộn tới: tiêu đề, đoạn chữ, ảnh, thẻ của mỗi mục trồi lên 18px và rõ dần, nối đuôi nhau 70ms,
// mỗi phần tử một lần. Dùng Web Animations với thuộc tính `translate` riêng, để không đụng `transform` mà hiệu
// ứng rê chuột của thẻ và nút đang dùng.
(window as unknown as { __corelensHien?: boolean }).__corelensHien = true;
if (goc.classList.contains("cuon")) {
  const CHON = [
    ".h2:not(.statement__h)", ".lead", ".facts li", ".feature__text .link", ".feature__visual", ".statement__facts li",
    ".phim__vien", ".dai-man__bang", ".code", ".tile", ".steps > li", ".need li", ".close__h", ".close__body", ".footer",
  ].join(",");
  const muc = document.querySelectorAll<HTMLElement>("main > section:not(.hero), .closing");
  const quan = new IntersectionObserver(
    (ds) =>
      ds.forEach((d) => {
        if (!d.isIntersecting) return;
        const el = d.target as HTMLElement;
        quan.unobserve(el);
        el.classList.add("da-hien");
        el.animate(
          [
            { opacity: 0, translate: "0 18px" },
            { opacity: 1, translate: "0 0" },
          ],
          { duration: 650, delay: Number(el.dataset.hien) || 0, easing: "cubic-bezier(.22,1,.36,1)", fill: "backwards" },
        );
      }),
    { threshold: 0.12, rootMargin: "0px 0px -6% 0px" },
  );
  muc.forEach((m) => {
    let thu = 0;
    m.querySelectorAll<HTMLElement>(CHON).forEach((el) => {
      if (el.parentElement?.closest("[data-hien]")) return; // khối lồng trong khối đã hiện dần thì đi cùng khối cha
      el.dataset.hien = String(Math.min(thu++, 6) * 70);
      quan.observe(el);
    });
  });
}

// 3d. Dải màn giao diện: nút dừng / chạy lại hai hàng ảnh trôi
const dai = document.querySelector<HTMLElement>(".dai-man");
const nutDai = dai?.querySelector<HTMLButtonElement>(".dai-man__dung");
nutDai?.addEventListener("click", () => {
  const dung = dai!.classList.toggle("is-dung");
  nutDai.dataset.dang = dung ? "dung" : "chay";
  nutDai.setAttribute("aria-pressed", String(dung));
  nutDai.setAttribute("aria-label", dung ? "Cho ảnh trôi tiếp" : "Dừng ảnh trôi");
});

// 4a. Chọn sáng/tối — cùng khóa và cùng cách lưu với ThemeSelect của Starlight ("" là tự động)
const KHOA = "starlight-theme";
const chon = document.querySelector<HTMLSelectElement>("[data-chon-nen]");
const heThong = () => (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
const ap = (nen: string) => {
  goc.dataset.theme = nen === "auto" ? heThong() : nen;
  try {
    localStorage.setItem(KHOA, nen === "light" || nen === "dark" ? nen : "");
  } catch {
    /* trình duyệt chặn lưu: vẫn đổi màu cho lần xem này */
  }
};
if (chon) {
  let daLuu = "";
  try {
    daLuu = localStorage.getItem(KHOA) ?? "";
  } catch {
    daLuu = "";
  }
  chon.value = daLuu === "light" || daLuu === "dark" ? daLuu : "auto";
  chon.addEventListener("change", () => ap(chon.value));
  matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => {
    if (chon.value === "auto") ap("auto");
  });
}

// 4b. Menu điện thoại: một màn, nút nói trạng thái mở hay đóng
const nav = document.querySelector<HTMLElement>(".nav");
const menu = document.querySelector<HTMLButtonElement>(".nav__menu");
menu?.addEventListener("click", () => {
  const mo = nav!.classList.toggle("is-open");
  menu.setAttribute("aria-expanded", String(mo));
  menu.setAttribute("aria-label", mo ? "Đóng menu" : "Mở menu");
});
