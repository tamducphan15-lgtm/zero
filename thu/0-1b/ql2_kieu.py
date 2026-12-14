"""Các kiểu managed settings dùng để thử."""
import vong as v
KIEU = {
 "cho hết + bypass": v.MO_HET,
 "chỉ nhận luật managed": {"allowManagedPermissionRulesOnly": True},
 "chỉ nhận móc managed": {"allowManagedHooksOnly": True},
 "tắt mọi móc": {"disableAllHooks": True},
 "cả ba": {"allowManagedPermissionRulesOnly": True, "allowManagedHooksOnly": True, "disableAllHooks": True, **v.MO_HET},
}
