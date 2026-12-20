// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AlaVox-lab
//
// Khóa lạc quan theo phiên bản hồ sơ (#425), qua ĐĂNG NHẬP THẬT trong ba ngữ cảnh trình duyệt riêng — như ba cửa sổ
// ẩn danh — đúng chuỗi của issue:
//
//   1. Điều phối viên mở hồ sơ ở cửa sổ A rồi để đó — trang cũ.
//   2. Ở cửa sổ B, một điều phối viên khác hỏi bổ sung thông tin; hồ sơ sang Chờ bổ sung thông tin.
//   3. Người gửi trả lời; hồ sơ quay lại Đã gửi — đúng trạng thái trang A đang xem.
//   4. Ở cửa sổ A bấm Phân loại: bước VẪN hợp lệ từ trạng thái hiện tại, nhưng trang không còn là hồ sơ hiện tại
//      (người bấm chưa đọc câu trả lời). Dịch vụ từ chối 409; khung lỗi sẵn có của biểu mẫu hiện câu "tải lại
//      trang" kèm nút Tải lại trang, hồ sơ đứng nguyên.
//   5. Tải lại thì thấy câu trả lời của người gửi trong dòng thời gian; bấm Phân loại lại đi được.
//
// Cửa sổ A chặn luồng cập nhật trực tiếp (`/api/su-kien`). Bình thường trang tự làm mới trong chưa đầy một giây khi
// hồ sơ đổi, nên người dùng hiếm khi bấm trên trang cũ; khóa lạc quan là chốt chặn cuối khi tín hiệu tới chậm hay
// luồng đứt — bài dựng đúng tình huống đó. Cửa sổ B dùng cùng tài khoản điều phối viên (người hỏi thêm là "đồng
// nghiệp" — engine không phân biệt hai phiên của một tài khoản).

import AxeBuilder from "@axe-core/playwright";
import { type Page, expect, test } from "@playwright/test";

import { chup, guiYeuCauThu, tepPhien } from "./chung";

test.use({ storageState: tepPhien("nguoi-gui") });

const CAU_LECH_PHIEN_BAN = "Hồ sơ vừa được người khác cập nhật — tải lại trang để xem bản mới nhất.";

/** Bấm một thao tác trong khung `#thao-tac` rồi xác nhận; `ghiChu` điền vào ô ghi chú của bước (bước đòi lý do). */
async function buoc(trang: Page, nhan: string, ghiChu?: string) {
  const thaoTac = trang.locator("#thao-tac");
  await thaoTac.getByRole("button", { name: nhan, exact: true }).click();
  if (ghiChu !== undefined) await thaoTac.locator('textarea[name="note"]').fill(ghiChu);
  await thaoTac.getByRole("button", { name: new RegExp(`^Xác nhận · ${nhan}`) }).click();
}

test("điều phối viên bấm trên trang cũ sau khi hồ sơ được hỏi thêm rồi trả lời: lỗi kèm Tải lại trang, hồ sơ không đổi", async ({
  browser,
  page,
}) => {
  const dau = `KLQ425 ${test.info().project.name} ${Date.now()}`;
  const ma = await guiYeuCauThu(page, dau);

  // 1. Cửa sổ A — mở hồ sơ rồi để đó. Luồng cập nhật trực tiếp bị chặn để trang đứng yên như trang cũ.
  const nguA = await browser.newContext({ storageState: tepPhien("dieu-phoi") });
  const cu = await nguA.newPage();
  await cu.route("**/api/su-kien", (r) => r.abort());
  await cu.goto(`/dieu-phoi/${ma}`, { waitUntil: "networkidle" });
  const thaoTacCu = cu.locator("#thao-tac");
  await expect(thaoTacCu.getByRole("button", { name: "Phân loại yêu cầu", exact: true })).toBeVisible();

  // 2. Cửa sổ B — điều phối viên khác hỏi bổ sung thông tin
  const nguB = await browser.newContext({ storageState: tepPhien("dieu-phoi") });
  const khac = await nguB.newPage();
  await khac.goto(`/dieu-phoi/${ma}`, { waitUntil: "networkidle" });
  await buoc(khac, "Yêu cầu bổ sung thông tin", "Máy in nào, ở tầng mấy?");
  await expect(khac.locator("#thao-tac").getByRole("button", { name: "Phân loại yêu cầu", exact: true })).toHaveCount(0);
  await nguB.close();

  // 3. Người gửi trả lời — hồ sơ về lại Đã gửi
  const traLoi = `Máy in tầng ba, phòng kế toán ${Date.now()}`;
  await page.goto(`/yeu-cau/${ma}`, { waitUntil: "networkidle" });
  await buoc(page, "Bổ sung thông tin", traLoi);
  await expect(page.locator("#thao-tac").getByRole("button", { name: "Bổ sung thông tin", exact: true })).toHaveCount(0);

  // 4. Cửa sổ A, trang cũ — bấm Phân loại
  await buoc(cu, "Phân loại yêu cầu");
  const loi = thaoTacCu.locator('[role="alert"]');
  await expect(loi).toContainText(CAU_LECH_PHIEN_BAN);
  const nutTaiLai = loi.getByRole("button", { name: "Tải lại trang", exact: true });
  await expect(nutTaiLai).toBeVisible();
  expect(await cu.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)).toBe(false);
  const kq = await new AxeBuilder({ page: cu }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).include("#thao-tac").analyze();
  const nang = kq.violations.filter((v) => v.impact === "critical" || v.impact === "serious");
  expect(nang.map((v) => `${v.id}: ${v.nodes[0]?.target.join(" ")}`), "axe ở khung lỗi lệch phiên bản").toEqual([]);
  await chup(cu, test.info().project.name, "dieu-phoi-trang-cu-lech-phien-ban");

  // 5. Tải lại: khung lỗi hết, thấy câu trả lời của người gửi; hồ sơ vẫn ở Đã gửi nên Phân loại còn đó — bấm lại đi được
  await Promise.all([cu.waitForEvent("load"), nutTaiLai.click()]);
  await cu.waitForLoadState("networkidle");
  await expect(thaoTacCu.locator('[role="alert"]')).toHaveCount(0);
  await expect(cu.getByText(traLoi).first()).toBeVisible();
  const nutPhanLoai = thaoTacCu.getByRole("button", { name: "Phân loại yêu cầu", exact: true });
  await expect(nutPhanLoai).toBeVisible();
  await buoc(cu, "Phân loại yêu cầu");
  await expect(thaoTacCu.getByRole("button", { name: "Chuyển về phòng ban", exact: true })).toBeVisible();
  await expect(thaoTacCu.getByRole("button", { name: "Phân loại yêu cầu", exact: true })).toHaveCount(0);

  await nguA.close();
});
