// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AlaVox-lab
//
// Hình dạng dữ liệu mà dịch vụ ứng dụng trả về.
//
// Đây là bản dịch thủ công của `backend/app/workflow/schemas.py` sang TypeScript. Hai
// tệp phải khớp nhau, và không có gì tự động bắt được lúc chúng lệch — TypeScript
// không nhìn thấy mã Python.
//
// Vì sao không sinh tự động từ lược đồ OpenAPI: thêm một bước sinh mã vào chuỗi dựng
// là thêm một chỗ hỏng cho ban giám khảo khi họ dựng lại từ mã nguồn, mà đổi lại chỉ
// tiết kiệm được vài chục dòng. Khi số điểm cuối tăng lên đủ nhiều thì tính lại.
//
// KHI SỬA `schemas.py`, SỬA LUÔN TỆP NÀY. Bộ kiểm thử `backend/tests/test_routes.py`
// khẳng định hình dạng phía máy chủ, nên nó sẽ bắt được thay đổi ở đó — nhưng nó
// không biết gì về tệp này.

/** Một giá trị danh mục: mã để mã nguồn so sánh, nhãn để người đọc. */
export type NhanCoMa = {
  code: string;
  label: string;
};

/** Một trường thông tin riêng khai cho loại yêu cầu (#250). */
export type TruongRieng = {
  code: string;
  label: string;
  kind: "text" | "number" | "date" | "choice";
  required: boolean;
  help_text: string | null;
  unit: string | null;
  options: string[] | null;
};

/**
 * Một gợi ý của hệ thống cho một trường quyết định (#239). Hệ thống chỉ gợi ý: giá trị điền sẵn
 * ô chọn, người xác nhận bằng chính thao tác của quy trình. `confidence` chỉ có khi nguồn có con
 * số thật — bảng ánh xạ thì luôn `null`, và giao diện không bao giờ vẽ một độ tin cậy giả.
 */
export type GoiY = NhanCoMa & {
  /** Lý do ngắn, dịch vụ viết sẵn. */
  reason: string;
  /** Mã nguồn gợi ý — `routing` (bảng ánh xạ), `model` (mô hình ngôn ngữ, #317), `workload` (tải việc, #318). */
  source: string;
  /** Tên nguồn để hiện cho người đọc. */
  source_label: string;
  confidence: number | null;
};

export type LoaiYeuCau = NhanCoMa & {
  description: string | null;
  sla_hours: number;
  /** Phòng mặc định của loại theo bảng ánh xạ (#239); đổi loại thì thẻ gợi ý đổi theo. */
  suggested_department?: GoiY | null;
  /** Trường riêng của loại này, theo thứ tự hiển thị (#250). */
  fields?: TruongRieng[];
};

export type TrangThai = NhanCoMa & {
  is_terminal: boolean;
};

/**
 * Một thao tác người dùng thực hiện được từ trạng thái hiện tại.
 *
 * Danh sách này do engine sinh ra từ bảng `transitions` và ma trận phân quyền. Giao
 * diện dựng nút bấm **chỉ** từ đây, không bao giờ từ một bảng ánh xạ viết trong mã
 * nguồn giao diện — xem chú thích đầu `app/yeu-cau/[id]/page.tsx`.
 */
export type CanhDiDuoc = {
  to_state: string;
  to_state_label: string;
  /**
   * Trạng thái đích là trạng thái kết thúc: đi rồi không quay lại được. Giao diện hỏi
   * lại trước khi gửi, kèm ô lý do tùy chọn (#98).
   */
  to_state_is_terminal: boolean;
  /**
   * Trạng thái kết thúc đích còn cạnh mở lại: số giờ làm việc kể từ lúc vào đó mà người gửi
   * còn mở lại được (#102). `null` là kết thúc hẳn — chỉ còn cách tạo hồ sơ mới.
   */
  to_state_reopen_hours: number | null;
  activity_code: string;
  activity_label: string;
  requires_note: boolean;
  /**
   * Tên ô ghi chú của cạnh (#79). `null` thì gọi là "Lý do". Ở cạnh bổ sung thông tin,
   * ô ghi chú là chính câu trả lời của người gửi chứ không phải lời giải thích.
   */
  note_label: string | null;
  /**
   * Cạnh tự trỏ: đổi hồ sơ mà giữ nguyên trạng thái — nhận việc về mình, sửa nội dung
   * (ADR-0005). Giao diện nói "giữ nguyên trạng thái" thay cho "chuyển sang".
   */
  keeps_state: boolean;
  /** Bước chính đang chờ chính người xem (#227) — nút chính ở đáy ngăn xem nhanh (#233). */
  is_primary?: boolean;
  /**
   * Trường mà cạnh này cho đặt, từ ràng buộc gắn trên cạnh (#78). Giao diện dựng ô
   * nhập từ đây, cùng lý do nó dựng nút bấm từ danh sách cạnh. Cạnh của người gửi chỉ
   * có trường ở thao tác sửa nội dung (#127).
   */
  fields: string[];
  /**
   * Cạnh cho người gửi chấm mức hài lòng 1–5 kèm nhận xét, đều tùy chọn (#433) — cờ dữ liệu
   * `transitions.collects_feedback`. Chỉ cổng người gửi trả trường này.
   */
  collects_feedback?: boolean;
};

/** Một lần người gửi chấm mức hài lòng khi xác nhận hoàn tất (#433). Chỉ đọc. */
export type DanhGia = {
  score: number;
  comment: string | null;
  created_at: string;
};

/**
 * Một trường quyết định mà lần chuyển đã đổi giá trị (#100). `before` rỗng khi trường
 * chưa có giá trị trước đó. Nhãn do dịch vụ tra, kể cả mục đã ngừng dùng.
 */
export type ThayDoiTruong = {
  field: string;
  before: NhanCoMa | null;
  after: NhanCoMa | null;
};

/** Một mốc trong dòng thời gian, dựng thẳng từ bảng `event_log`. */
export type SuKien = {
  /** Chuỗi ISO 8601 theo UTC. Đổi sang giờ Việt Nam lúc hiển thị, xem lib/dinh-dang.ts. */
  timestamp: string;
  activity: string;
  activity_label: string | null;
  actor: string;
  actor_label: string;
  /** Người vắng mà người bấm làm thay (#252); `null` khi người bấm dùng vai của chính mình. */
  on_behalf_of_label?: string | null;
  is_system: boolean;
  from_state: string;
  from_state_label: string;
  to_state: string;
  to_state_label: string;
  note: string | null;
  /** Tên của ghi chú, cùng tên với ô nhập lúc ghi (#79). `null` thì gọi là "Lý do". */
  note_label: string | null;
  /** Trường quyết định mà lần chuyển này đổi — nhật ký giữ trọn lịch sử thay đổi. */
  changes: ThayDoiTruong[];
  /** Mốc đi qua cạnh làm lại, khai trong dữ liệu (#153). */
  is_rework: boolean;
};

/** Cạnh hệ thống tự đi khi hồ sơ nằm im quá hạn chờ (#142). Nhãn lấy từ dữ liệu. */
export type TuDong = {
  activity_label: string;
  at: string | null;
  warn: boolean;
};

export type HoSoTomTat = {
  id: number;
  code: string;
  title: string;
  request_type: NhanCoMa | null;
  department: NhanCoMa | null;
  state: TrangThai;
  created_at: string;
  updated_at: string;

  sla_running_seconds: number;
  sla_paused_seconds: number;
  /** `null` khi hồ sơ chưa có loại yêu cầu, nên chưa biết áp ngưỡng nào. */
  sla_limit_seconds: number | null;
  sla_overdue: boolean;
  /** Đã dùng tới ngưỡng "sắp hết hạn" khai theo loại yêu cầu mà chưa quá hạn (#175). */
  sla_due_soon: boolean;
  /** Gia hạn xử lý (#101): `sla_limit_seconds` đã gồm số giờ này. */
  sla_extension_total_hours: number;
  sla_extension_count: number;
  sla_paused: boolean;
  /** Đồng hồ đã khởi động chưa — nó chỉ khởi động khi phòng ban nhận việc. */
  sla_started: boolean;
  /**
   * Hồ sơ quá hạn vừa được giao lại hay mở lại: còn chừng này giây trước khi bị leo
   * thang lần nữa. `null` khi không áp.
   */
  sla_grace_seconds: number | null;
  /**
   * Mốc hết hạn xử lý theo lịch làm việc, khi đồng hồ đang chạy (#199). `null` khi đồng hồ
   * đang dừng hay chưa chạy — lúc đó chưa biết hạn rơi vào đâu.
   */
  sla_due_at: string | null;
  /**
   * Hồ sơ đang ở trạng thái có hạn chờ: hết hạn thì hệ thống tự đi cạnh này (#142). `warn`
   * là đã vào khoảng báo trước. `null` khi trạng thái hiện tại không có hạn chờ.
   */
  auto_transition: TuDong | null;
  /**
   * Lời nhắn sau cùng là của người gửi hồ sơ (`true`), của nhân viên (`false`), hay chưa
   * có lời nhắn nào (`null`) — nguồn của dấu hiệu "đang chờ trả lời" trên danh sách (#128).
   */
  last_message_from_requester: boolean | null;
  /** Hồ sơ đang chờ chính người xem làm bước chính (#227); null ở trang chi tiết. */
  needs_my_action?: boolean | null;
  /** Nhãn bước chính đang chờ người xem, ví dụ "Phân loại yêu cầu" (#228). */
  next_step_label?: string | null;
};

/**
 * Một lời nhắn trên hồ sơ (#128). Không phải mốc chuyển trạng thái: dòng thời gian trộn
 * nó với `history`, nhưng số lần đổi trạng thái chỉ đếm `history`.
 */
export type LoiNhan = {
  id: number;
  kind: string;
  kind_label: string;
  author: string;
  author_label: string;
  /** Tác giả là người gửi của chính hồ sơ. */
  from_requester: boolean;
  /** Của chính người đang xem. */
  mine: boolean;
  /** Lời nhắn nội bộ giữa nhân viên (#156) — người gửi hồ sơ không bao giờ nhận được. */
  internal: boolean;
  /** Trống được ở loại không bắt buộc nội dung, như "Hỏi tiến độ". */
  body: string | null;
  /** Chuỗi ISO 8601 theo UTC. */
  created_at: string;
};

/**
 * Một loại lời nhắn người đang xem gửi được lúc này. Giao diện dựng nút từ đây, cùng lý
 * do nó dựng nút chuyển trạng thái từ `allowed_transitions`.
 */
export type LoaiLoiNhan = NhanCoMa & {
  description: string | null;
  body_required: boolean;
  /** Loại nội bộ (#156): nút gửi nằm ở cuộc nội bộ, không ở cuộc với người gửi. */
  internal: boolean;
  /** Có giá trị thì loại này đang chờ luật hỏi lại: nút mờ tới mốc đó, hoặc tới khi có trả lời. */
  retry_at: string | null;
};

/** Hồ sơ nối với hồ sơ đang xem bằng `parent_request_id`: bản gốc hay bản tạo lại (#102). */
export type HoSoLienQuan = {
  id: number;
  code: string;
  title: string;
  state: TrangThai;
};

/** Một tệp đính kèm trên hồ sơ (#80). Tải về bằng `/api/tep/<id>`, không có khóa kho. */
export type TepDinhKem = {
  id: number;
  filename: string;
  content_type: string;
  size_bytes: number;
  uploaded_by_label: string;
  /** Chuỗi ISO 8601 theo UTC. */
  created_at: string;
  /** Tệp mang macro (#248): nhận nhưng phải cảnh báo ở mọi nơi liệt kê tệp. */
  has_macro: boolean;
  /** `disabled` (quét tắt), `clean`, hay `unscanned` (quét bật mà chưa quét được) — #248. */
  scan_status: string;
};

/** Tùy chọn thông báo thư của người đang đăng nhập (#251). */
export type TuyChonThongBao = {
  /** Máy chủ thư có được cấu hình không — tắt thì chưa thư nào được gửi. */
  email_enabled: boolean;
  types: { code: string; label: string; description: string | null; enabled: boolean }[];
};

/** Giới hạn tệp đính kèm. Giao diện hỏi dịch vụ thay vì tự giữ bản sao (#80). */
export type ChinhSachTep = {
  allowed_extensions: string[];
  max_mb: number;
  max_files: number;
  max_files_per_case: number;
};

export type HoSoChiTiet = HoSoTomTat & {
  /**
   * Phiên bản hồ sơ (#425), tăng 1 ở mỗi lần hồ sơ đổi. Biểu mẫu đi bước gửi lại số này (`expected_version`):
   * hồ sơ đã sang phiên bản khác từ lúc trang được dựng thì dịch vụ từ chối 409 thay vì cho đi trên trang cũ.
   */
  version: number;
  /** Trường riêng (#250): giá trị đang lưu và khai báo của loại hiện tại. */
  details?: Record<string, unknown>;
  detail_fields?: TruongRieng[];
  /** Tệp đính kèm, và người đang xem đính kèm thêm được lúc này không (#80). */
  attachments: TepDinhKem[];
  can_attach: boolean;
  /** Hồ sơ này được tạo lại từ hồ sơ nào (#102). */
  parent: HoSoLienQuan | null;
  /** Các hồ sơ đã tạo lại từ hồ sơ này (#102). */
  children: HoSoLienQuan[];
  /** Đã mở lại mấy lần, và loại yêu cầu cho mở lại tối đa mấy lần (#102). */
  reopen_count: number;
  reopen_max_count: number | null;
  description: string | null;
  requester_id: string;
  assignee_id: string | null;
  history: SuKien[];
  allowed_transitions: CanhDiDuoc[];
  messages: LoiNhan[];
  message_kinds: LoaiLoiNhan[];
  /** Người đang xem đọc được cuộc nội bộ của hồ sơ này (#156). */
  sees_internal: boolean;
  /**
   * Đánh giá của người gửi (#433), mỗi lần xác nhận có chấm một mục, theo thời gian. Chỉ chi tiết ở cổng
   * người gửi, buồng lái điều phối và phòng ban trả.
   */
  feedback?: DanhGia[];
  /** Trần độ dài nhận xét (#433) — chỉ cổng người gửi trả, ô nhận xét đếm theo số này. */
  feedback_comment_max_chars?: number;
};

// ---------------------------------------------------------------------------
// Danh mục cho ô chọn
// ---------------------------------------------------------------------------

export type MucUuTien = NhanCoMa & { is_default: boolean };

export type PhongBan = NhanCoMa & { description: string | null };

// ---------------------------------------------------------------------------
// Buồng lái điều phối viên (#82)
// ---------------------------------------------------------------------------

/** Một trạng thái trong hàng đợi, kèm số hồ sơ. Danh sách suy từ bộ quy tắc. */
export type NhomHangDoi = NhanCoMa & {
  count: number;
  /**
   * Nhóm chỉ để theo dõi: hồ sơ của phòng đang ở lượt người gửi và sẽ quay về (#99).
   * Dịch vụ suy từ bộ quy tắc; hàng đợi điều phối luôn `false`.
   */
  watch_only: boolean;
  /** Trạng thái kết thúc — chỉ "Hồ sơ của tôi" có (#232). */
  is_terminal?: boolean;
  /** Số hồ sơ quá hạn, sắp hạn trong nhóm — hàng đợi điều phối (#232). */
  overdue?: number;
  due_soon?: number;
};

export type MucHangDoi = HoSoTomTat & {
  requester_label: string | null;
  priority: NhanCoMa | null;
  /** Lúc hồ sơ vào trạng thái hiện tại — mốc để tính thời gian chờ. */
  state_entered_at: string;
  /** Hồ sơ do chính người đang xem gửi — chỉ hàng đợi điều phối đặt (#154). */
  requested_by_me?: boolean;
};

/**
 * Phần chung của mọi danh sách có phân trang (#232): tổng số dòng khớp bộ lọc và trang đang trả.
 * Số đếm nhóm đi kèm luôn tính trên cả tập đã lọc, không chỉ trên trang này.
 */
export type Trang = {
  total: number;
  offset: number;
  limit: number;
};

/** Số đếm cho thanh bên và trang chủ, tính trên cả danh sách — không phải tải hết để đếm. */
export type DemViec = {
  /** Hồ sơ đang chờ chính người xem (needs_my_action). */
  waiting_me: number;
  /** Có hồ sơ chờ mình đã quá hạn, hay hệ thống sắp tự đi thay. */
  urgent: boolean;
};

export type HangDoi = Trang &
  DemViec & {
    groups: NhomHangDoi[];
    items: MucHangDoi[];
  };

/** Một bước làm được cho nhiều hồ sơ một lần (#440), tra từ bộ quy tắc ở dịch vụ. */
export type ThaoTacHangLoat = {
  activity_code: string;
  activity_label: string;
  /** Trạng thái đi được bước này; hồ sơ đang chọn ở trạng thái khác thì bỏ qua. */
  from_states: NhanCoMa[];
  /** `required` false: để trống được — mỗi hồ sơ giữ giá trị đang có. */
  fields: { code: string; required: boolean }[];
  requires_note: boolean;
  note_label: string | null;
};

export type DanhSachThaoTacHangLoat = {
  max_cases: number;
  actions: ThaoTacHangLoat[];
};

export type MucHangLoat = {
  case_id: number;
  /** Mã hiển thị; `null` khi không có hồ sơ mang định danh này. */
  code: string | null;
  ok: boolean;
  to_state: string | null;
  to_state_label: string | null;
  error: { code: string; message: string; guard: string | null } | null;
};

export type KetQuaHangLoat = {
  activity_code: string;
  total: number;
  succeeded: number;
  /** Đúng thứ tự gửi lên. */
  items: MucHangLoat[];
};

/** Hồ sơ của người gửi, có phân trang (#232). */
export type DanhSachHoSo = Trang &
  DemViec & {
    items: HoSoTomTat[];
    /** Số hồ sơ theo trạng thái trên cả tập đã lọc. */
    groups: NhomHangDoi[];
    /** Hồ sơ chưa kết thúc, không tính bộ lọc. */
    open_count: number;
  };

export type HoSoDieuPhoi = HoSoChiTiet & {
  requester_label: string | null;
  priority: NhanCoMa | null;
  state_entered_at: string;
  /** Gợi ý phòng ban để ô chọn điền sẵn: từ mô hình nếu có, không thì từ bảng ánh xạ loại. */
  suggested_department: GoiY | null;
  /** Gợi ý loại yêu cầu và mức ưu tiên của mô hình ngôn ngữ (#317); trống khi mô hình tắt. */
  suggested_request_type?: GoiY | null;
  suggested_priority?: GoiY | null;
  /** Hồ sơ do chính người đang xem gửi: người khác phải điều phối nó (#154). */
  requested_by_me: boolean;
};

// ---------------------------------------------------------------------------
// Buồng lái phòng ban (#83)
// ---------------------------------------------------------------------------

export type MucHangDoiPhongBan = MucHangDoi & {
  /** Định danh Keycloak — để so. Tên bên dưới ghi lúc giao việc — để đọc. */
  assignee_id: string | null;
  assignee_label: string | null;
  assigned_to_me: boolean;
  /** Nhóm độ gấp của hồ sơ — mã trong `urgency_groups` (#232). */
  urgency: string | null;
};

/** Một nhóm độ gấp của hàng đợi phòng ban, dịch vụ chia trên cả hàng đợi (#232). */
export type NhomDoGap = NhanCoMa & { count: number; overdue: number; due_soon: number };

export type HangDoiPhongBan = Trang &
  DemViec & {
    /** Phòng của người đang xem. */
    departments: NhanCoMa[];
    groups: NhomHangDoi[];
    urgency_groups: NhomDoGap[];
    items: MucHangDoiPhongBan[];
  };

export type HoSoPhongBan = HoSoChiTiet & {
  requester_label: string | null;
  priority: NhanCoMa | null;
  state_entered_at: string;
  assignee_label: string | null;
  assigned_to_me: boolean;
  /** Gợi ý người xử lý đã lưu (#318), chỉ khi hồ sơ đang chờ giao việc. */
  suggested_assignee?: GoiY | null;
};

/** Một người nhận được việc trong phòng, tra từ danh bạ Keycloak (#84). */
export type NguoiNhanViec = {
  /** `sub` của Keycloak — đúng giá trị gửi lên trong `assignee_id`. */
  id: string;
  name: string;
  username: string;
};

export type NguoiNhanViecTrongPhong = {
  department: PhongBan;
  people: NguoiNhanViec[];
  /** Gợi ý người xử lý tính lại lúc tra, khi gửi kèm `case_id` (#318). Luôn là một người trong `people`. */
  suggestion?: GoiY | null;
};

/**
 * Cách liên hệ người gửi, tra từ danh bạ Keycloak lúc mở trang (#131). Hai trường liên
 * hệ trống nghĩa là người gửi chưa điền; `found` sai nghĩa là tài khoản không còn.
 */
export type LienHeNguoiGui = {
  name: string | null;
  email: string | null;
  phone: string | null;
  found: boolean;
};

// ---------------------------------------------------------------------------
// Hộp thư chung (#155)
// ---------------------------------------------------------------------------

/** Cửa người đang xem mở hồ sơ — quyết điểm cuối đọc chi tiết và gửi lời nhắn. */
export type CuaMoHoSo = "portal" | "department" | "coordination";

export type LoiNhanCuoi = {
  author_label: string;
  kind_label: string;
  body: string | null;
  created_at: string;
  /** Của chính người đang xem. */
  mine: boolean;
  from_requester: boolean;
};

/** Một cuộc trò chuyện: lời nhắn của MỘT hồ sơ, với người gửi hoặc nội bộ (#156). */
export type CuocTroChuyen = {
  case_id: number;
  code: string;
  title: string;
  state: TrangThai;
  requester_id: string;
  requester_label: string | null;
  workspace: CuaMoHoSo;
  /** Cuộc nội bộ giữa nhân viên — một hồ sơ có thể có cả hai cuộc. */
  internal: boolean;
  last_message: LoiNhanCuoi;
  unread: number;
  /** Phía bên kia nhắn sau cùng: đang chờ người đang xem trả lời. */
  waiting_on_me: boolean;
};

export type HopThu = Trang & {
  items: CuocTroChuyen[];
  unread: number;
  /** Số cuộc còn tin chưa đọc, số cuộc nội bộ — trên các cuộc khớp ô tìm (#232). */
  unread_conversations: number;
  internal_conversations: number;
};

/** Token khách cho bảng điều khiển nhúng ở mục Báo cáo (#305). */
export type TokenBaoCao = {
  token: string;
  /** Mã nhúng của dashboard bên Superset, không phải số id. */
  dashboard_id: string;
  /** Địa chỉ công khai của Superset, trình duyệt tải khung nhúng từ đây. */
  superset_url: string;
  /** Phạm vi số liệu người xem thấy: toàn công ty, hay các phòng của mình. */
  scope: { all: boolean; departments: NhanCoMa[] };
};

// ---------------------------------------------------------------------------
// Quy trình thực tế (#314, #315) — hợp đồng JSON ở ARCHITECTURE.md mục 6.4
// ---------------------------------------------------------------------------

/** Số hồ sơ của một nhóm. `code` rỗng là nhóm chưa có mã — hồ sơ chưa chuyển phòng. */
export type NhomDemKhaiPha = { code: string | null; cases_count: number; ratio?: number };

/** Thời gian chờ trung vị của một trạng thái trong một nhóm (loại yêu cầu hay phòng). */
export type NhomChoKhaiPha = { code: string | null; visits: number; median_wait_seconds: number };

/** Một hồ sơ chờ lâu ở một trạng thái: tổng giây làm việc mọi lượt của hồ sơ ở đó. */
export type HoSoChoLau = { case: number; seconds: number; visits: number; current: boolean };

export type TrangThaiKhaiPha = {
  code: string;
  label: string;
  is_initial: boolean;
  is_terminal: boolean;
  visits: number;
  cases: number;
  /** Rỗng với trạng thái kết thúc: hồ sơ không chờ ở đó. */
  median_wait_seconds: number | null;
  is_bottleneck: boolean;
  longest_waits: HoSoChoLau[];
  by_request_type: NhomChoKhaiPha[];
  by_department: NhomChoKhaiPha[];
};

export type CanhKhaiPha = {
  from: string;
  to: string;
  /** Số lần đi qua cạnh. */
  count: number;
  /** Số hồ sơ khác nhau đã đi qua. */
  cases: number;
  is_main: boolean;
  /** Số lần theo loại: `main`, `rework`, `escalation`, `wait_expiry`, `reopen`. */
  kinds: Record<string, number>;
};

export type NhanhLechKhaiPha = {
  kind: string;
  cases_count: number;
  ratio: number;
  cases: number[];
  by_request_type: NhomDemKhaiPha[];
  by_department: NhomDemKhaiPha[];
};

export type XepHangNghen = {
  code: string;
  label: string;
  median_wait_seconds: number;
  visits: number;
  is_bottleneck: boolean;
};

export type BienTheKhaiPha = {
  sequence: string[];
  cases_count: number;
  ratio: number;
  cases: number[];
};

/** Một hồ sơ đã giải quyết tương tự nội dung đang soạn (#319) — đã ẩn tên người và liên hệ. */
export type HoSoTuongTu = {
  title: string;
  request_type: string | null;
  resolution: string;
  closed_at: string;
  score: number;
};

/** Một hồ sơ đã giải quyết tương tự, làm căn cứ cho thẻ gợi ý của điều phối viên (#450). */
export type HoSoCanCu = {
  case_id: number;
  code: string;
  title: string;
  request_type: string | null;
  resolution: string;
  closed_at: string;
  score: number;
};

/** `GET /similar-cases/for-case/{id}` — `enabled: false` khi mô hình nhúng tắt. */
export type KetQuaCanCu = { items: HoSoCanCu[]; enabled: boolean };

/** Một bước hồ sơ đi lệch quy trình thiết kế (#448). `kind` là mã nhánh lệch của màn Quy trình thực tế;
 * nhãn trạng thái tra từ bộ quy tắc của hồ sơ; `at` theo UTC. `actor_label` là tên lúc thao tác. */
export type BuocLech = {
  kind: string;
  activity: string;
  from: string | null;
  to: string;
  from_label: string | null;
  to_label: string;
  at: string;
  actor: string | null;
  actor_label: string | null;
};

/** `GET /analytics/process-mining/cases/{id}` — chỉ `ready` mới có bước; mọi trạng thái khác là "không có". */
export type KetQuaTuanThu = {
  status: "ready" | "disabled" | "unavailable";
  case_id: number;
  deviates: boolean;
  steps: BuocLech[];
};

/** Một bài của kho tri thức gần với nội dung đang soạn (#321), mở trên wiki bằng `url`. */
export type BaiTriThuc = {
  title: string;
  description: string | null;
  excerpt: string | null;
  url: string;
  score: number;
};

export type KetQuaTuongTu = {
  items: HoSoTuongTu[];
  /** Bài kho tri thức (#321); rỗng hay vắng khi kho tri thức tắt. */
  articles?: BaiTriThuc[];
  /** Mã nguồn của nền tảng kho tri thức (AGPL-3.0) — ghi cạnh bài gợi ý. */
  articles_source_url?: string | null;
  /** Mô hình nhúng tắt — biểu mẫu thôi hỏi trong phiên này. */
  enabled: boolean;
};

/**
 * Khuyến nghị cải tiến bằng câu chữ (#320) — `GET /analytics/process-mining/recommendation`. `pending`:
 * đang sinh ở nền, hỏi lại sau; chỉ `ready` mang câu, đã qua phép kiểm số của dịch vụ.
 */
export type KhuyenNghiQuyTrinh = {
  status: "ready" | "pending" | "disabled" | "unavailable" | "no-data";
  sentences: string[];
  dropped_wrong_number?: number;
  dropped_no_number?: number;
  /** Câu khuôn dựng từ dữ liệu cho điểm nghẽn không còn câu nào của mô hình (#559), đã nằm trong `sentences`. */
  template_sentences?: number;
  model?: string | null;
  generated_at?: string | null;
  cached?: boolean;
};

/** Kết quả `GET /analytics/process-mining` — dịch vụ ứng dụng đã gắn `scope`, `labels` và `case_codes`. */
export type QuyTrinhThucTe = {
  range: { from: string; to: string };
  departments: string[] | null;
  engine: string;
  cases_count: number;
  events_count: number;
  groups: { request_types: NhomDemKhaiPha[]; departments: NhomDemKhaiPha[] };
  states: TrangThaiKhaiPha[];
  edges: CanhKhaiPha[];
  /** Bước của luồng chính theo thiết kế, kèm nhãn — bước chưa ai đi có thể chạm trạng thái không có trong `states`. */
  designed_main_flow: { from: string; to: string; from_label: string; to_label: string }[];
  deviations: NhanhLechKhaiPha[];
  bottlenecks: {
    overall_median_wait_seconds: number | null;
    factor: number;
    threshold_seconds: number | null;
    ranking: XepHangNghen[];
  };
  variants: BienTheKhaiPha[];
  other_variants_cases: number;
  scope: { all: boolean; departments: NhanCoMa[] };
  /** Mã → nhãn của loại yêu cầu và phòng ban, đọc từ bảng danh mục. */
  labels: { request_types: Record<string, string>; departments: Record<string, string> };
  /** Mã hồ sơ (chuỗi số) → mã hiển thị `YC-2026-0184`, cho mọi hồ sơ kết quả nêu tên. */
  case_codes: Record<string, string>;
};

/** Màn quản trị cấu hình (#255) — `GET /admin/config`, chỉ quản trị viên. */
export type CauHinhQuanTri = {
  rule_set: { version: string; label: string; effective_from: string };
  states: {
    code: string;
    label: string;
    description: string | null;
    is_initial: boolean;
    is_terminal: boolean;
    sla_running: boolean;
  }[];
  transitions: {
    from_state: string;
    from_label: string;
    to_state: string;
    to_label: string;
    activity_label: string;
    is_system: boolean;
    is_rework: boolean;
    roles: string[];
    guards: string[];
    auto_after_hours: number | null;
    reopen_window_hours: number | null;
  }[];
  request_types: (DongCauHinh & {
    description: string | null;
    sla_hours: number;
    sla_grace_hours: number;
    sla_warn_percent: number;
    is_active: boolean;
    default_department: string | null;
  })[];
  priorities: (DongCauHinh & { is_default: boolean; sla_factor_percent: number })[];
  departments: (DongCauHinh & { description: string | null; is_active: boolean })[];
  calendar: {
    label: string;
    time_zone: string;
    hours: { weekday: number; start: string; end: string }[];
    holidays: { day: string; label: string }[];
  } | null;
  /** Danh mục → trường sửa được → nhãn, và đổi trường đó có đổi hạn hồ sơ đang mở không. */
  fields: Record<string, Record<string, { label: string; affects_deadlines: boolean }>>;
  changes: {
    changed_at: string;
    actor_label: string;
    entity: string;
    entity_label: string;
    entity_code: string;
    field: string;
    field_label: string;
    old_value: unknown;
    new_value: unknown;
  }[];
};

/** Một dòng danh mục trên màn quản trị: mã, tên, số hồ sơ đang mở trỏ tới nó. */
export type DongCauHinh = { code: string; label: string; open_cases: number };

/** Kết quả một lần sửa cấu hình, chạy thử hay lưu thật. */
export type KetQuaSuaCauHinh = {
  applied: boolean;
  changes: { field: string; field_label: string; old_value: unknown; new_value: unknown }[];
  open_cases: number;
  affects_deadlines: boolean;
};

/** Một đăng ký webhook của nền tảng lõi (#390), như `GET /core/v1/webhooks` trả về (#401). */
export type DangKyWebhook = {
  id: number;
  url: string;
  description: string | null;
  activities: string[] | null;
  process: string | null;
  is_active: boolean;
  owner_id: string;
  created_at: string;
};

/** Đăng ký vừa tạo — kèm bí mật ký HMAC, chỉ trả đúng một lần. */
export type DangKyWebhookMoi = DangKyWebhook & { secret: string };

/** Một lần gửi sự kiện tới một đăng ký: `pending` đang chờ hay thử lại, `delivered`, `failed` hỏng hẳn. */
export type LanGuiWebhook = {
  event_id: number;
  status: "pending" | "delivered" | "failed";
  attempts: number;
  next_attempt_at: string;
  last_status_code: number | null;
  last_error: string | null;
  delivered_at: string | null;
};

/** Một dòng nhật ký truy cập dữ liệu cá nhân (#431), như `GET /admin/access-audit` trả về. */
export type DongTruyCap = {
  id: number;
  /** UTC, ISO 8601 — giao diện đổi sang giờ địa phương. */
  at: string;
  actor: string;
  actor_label: string | null;
  access_kind: string;
  access_kind_label: string;
  case_id: number | null;
  /** Mã hiển thị, ví dụ `YC-2026-0184`; `null` khi lần truy cập không gắn hồ sơ hay hồ sơ đã bị xóa. */
  case_code: string | null;
  attachment_id: number | null;
  attachment_filename: string | null;
  /** `ung-dung` — các màn của cổng; `loi` — API `/core/v1`. */
  channel: string;
  details: Record<string, unknown> | null;
};

export type DanhSachTruyCap = {
  items: DongTruyCap[];
  total: number;
  offset: number;
  limit: number;
};
