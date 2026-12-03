# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab

"""Lược đồ dữ liệu dùng chung.

Gom mọi mô hình về một chỗ vì chúng được đọc từ nhiều không gian kiến trúc: `P` đổi
trạng thái, `D` truy vấn chỉ số từ nhật ký sự kiện, `I` đọc nhật ký để khai phá quy
trình. Logic của từng không gian nằm trong thư mục riêng của nó.

Hai nhóm bảng, hai chủ sở hữu khác nhau:

- `workflow_config` — các bảng cấu hình, do bản sửa Alembic tạo bằng SQL viết tay (gốc 0000 từ
  #254; `processes` ở 0028, `transition_conditions` ở 0032) và nạp dữ liệu từ `infra/seed/` lúc khởi
  động đầu (`app/cau_hinh/khoi_tao.py`). Phép so tự động của Alembic bỏ qua các bảng viết tay đó
  (`alembic/env.py`)
- `case` — hồ sơ yêu cầu, nhật ký sự kiện và lời nhắn trên hồ sơ, do Alembic sở hữu
- `van_hanh` — nhịp bộ quét nền, bộ đếm giới hạn tốc độ và khóa trùng lặp (#243, #253, #426), do Alembic sở hữu
- `quan_tri` — nhật ký thay đổi cấu hình (#255), ủy quyền khi vắng mặt (#252) và nhật ký truy cập dữ liệu cá
  nhân (#431), do Alembic sở hữu
- `luu_tru` — sổ các bản lưu trữ lạnh đã xuất ra kho đối tượng (#378), do Alembic sở hữu

Nhập tệp này là đủ để `Base.metadata` biết toàn bộ bảng, nên `alembic/env.py` chỉ cần
một dòng import.
"""

from app.models.case import AttachmentFileType, CaseAttachment, CaseMessage, EventLog, Request
from app.models.luu_tru import ColdArchive
from app.models.quan_tri import AccessAuditLog, AccessKind, ConfigChange, Delegation
from app.models.thong_bao import (
    NotificationDelivery,
    NotificationOutbox,
    NotificationPreference,
    NotificationType,
)
from app.models.van_hanh import IdempotencyKey, RateLimitHit, ScannerHeartbeat
from app.models.webhook import WebhookDelivery, WebhookSubscription
from app.models.workflow_config import (
    Department,
    Guard,
    MessageKind,
    MessageKindRole,
    Priority,
    Process,
    RequestType,
    RequestTypeRouting,
    Role,
    RuleSet,
    State,
    Transition,
    TransitionCondition,
    TransitionGuard,
    TransitionRole,
)

__all__ = [
    "AccessAuditLog",
    "AccessKind",
    "AttachmentFileType",
    "CaseAttachment",
    "CaseMessage",
    "ColdArchive",
    "ConfigChange",
    "Delegation",
    "Department",
    "EventLog",
    "Guard",
    "IdempotencyKey",
    "MessageKind",
    "MessageKindRole",
    "NotificationDelivery",
    "NotificationOutbox",
    "NotificationPreference",
    "NotificationType",
    "Priority",
    "Process",
    "RateLimitHit",
    "Request",
    "RequestType",
    "RequestTypeRouting",
    "Role",
    "RuleSet",
    "ScannerHeartbeat",
    "WebhookDelivery",
    "WebhookSubscription",
    "State",
    "Transition",
    "TransitionCondition",
    "TransitionGuard",
    "TransitionRole",
]
