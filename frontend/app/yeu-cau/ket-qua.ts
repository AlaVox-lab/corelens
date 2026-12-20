// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AlaVox-lab
//
// Hình dạng kết quả của hai thao tác ghi, tách khỏi `thao-tac.ts`.
//
// VÌ SAO PHẢI TÁCH RA MỘT TỆP RIÊNG: một tệp mang chỉ thị `"use server"` chỉ được
// xuất ra hàm bất đồng bộ, không được xuất hằng số hay đối tượng. Lý do là mọi thứ
// tệp đó xuất ra đều trở thành một điểm cuối gọi được từ trình duyệt, và một đối
// tượng thì không phải điểm cuối.
//
// Điều đáng nhớ: `next build` KHÔNG bắt lỗi này. Nó chỉ nổ ra lúc chạy, khi một
// thành phần phía trình duyệt nạp tệp đó — nghĩa là trang vẫn dựng xong, vẫn lên
// ảnh chứa, rồi trả 500 ngay lần đầu người dùng mở. Đây chính là loại lỗi mà chỉ
// việc chạy thử thật mới tìm ra.

export type KetQuaThaoTac = {
  /** Thông điệp lỗi để hiện cạnh biểu mẫu. Chuỗi rỗng nghĩa là chưa có lỗi nào. */
  loi: string;
  /** Mã hồ sơ vừa tạo (#80): biểu mẫu gửi tải tệp lên hồ sơ đó rồi mới chuyển trang. */
  id?: number;
  /**
   * Lỗi là do trang đã cũ — hồ sơ đổi từ lúc trang được dựng (#425): khung lỗi kèm nút "Tải lại trang", vì bấm lại
   * trên trang này sẽ nhận đúng lỗi đó.
   */
  canTaiLai?: boolean;
};

export const CHUA_CO_LOI: KetQuaThaoTac = { loi: "" };

/** Mã lỗi của dịch vụ khi `expected_version` lệch phiên bản hồ sơ (#425). */
export const MA_LECH_PHIEN_BAN = "case-version-conflict";

/**
 * Kết quả lỗi của một thao tác đi bước: thông điệp của dịch vụ, kèm cờ tải lại khi lỗi là lệch phiên bản. Dịch vụ
 * đã viết câu "Hồ sơ vừa được người khác cập nhật — tải lại trang…" — giao diện không chép lại câu đó.
 */
export function loiThaoTac(ma: string, thongDiep: string): KetQuaThaoTac {
  return ma === MA_LECH_PHIEN_BAN ? { loi: thongDiep, canTaiLai: true } : { loi: thongDiep };
}
