"use client";

// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AlaVox-lab
//
// Nút "Tải lại trang" trong khung lỗi của biểu mẫu đi bước (#425).
//
// Hiện khi dịch vụ từ chối vì hồ sơ đã đổi từ lúc trang được dựng (`case-version-conflict`): bước người dùng bấm
// có thể vẫn hợp lệ, nhưng họ chưa thấy thứ vừa đổi. Bấm lại trên trang cũ sẽ nhận đúng lỗi đó, nên khung lỗi
// kèm đường ra duy nhất đúng — tải lại để đọc bản mới nhất rồi quyết định.
//
// Tải lại cả trang chứ không chỉ làm mới phần dữ liệu: trang dựng lại từ đầu, ô ghi chú dở dang không còn
// mang sang một hồ sơ đã khác. Đặt trong khung `role="alert"` của chính biểu mẫu, không thêm vùng nào mới.

export function NutTaiLai() {
  return (
    <button type="button" className="nut-tai-lai" onClick={() => window.location.reload()}>
      Tải lại trang
    </button>
  );
}
