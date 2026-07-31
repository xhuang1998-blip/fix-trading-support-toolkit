import sys
from collections import defaultdict

# Core FIX Tag Definitions
TAG_MSG_TYPE = "35"
TAG_SYMBOL = "55"
TAG_ORDER_QTY = "38"
TAG_PRICE = "44"
TAG_ORD_STATUS = "39"
TAG_EXEC_TYPE = "150"

# Key FIX Value Mappings
MSG_TYPES = {
    "D": "New Order Single",
    "8": "Execution Report",
    "F": "Order Cancel Request",
    "G": "Order Cancel/Replace Request",
    "9": "Order Cancel Reject",
}

ORD_STATUSES = {
    "0": "New",
    "1": "Partially Filled",
    "2": "Filled",
    "4": "Canceled",
    "8": "Rejected",
}


def parse_fix_message(raw_msg):
    """Converts a raw FIX string into a dictionary of key-value tag pairs."""
    # Handle standard SOH delimiter (\x01) or log visualizers using '|'
    delimiter = "\x01" if "\x01" in raw_msg else "|"
    fields = raw_msg.strip().split(delimiter)

    fix_dict = {}
    for field in fields:
        if "=" in field:
            tag, val = field.split("=", 1)
            fix_dict[tag] = val
    return fix_dict


def analyze_fix_log(file_path):
    msg_type_counts = defaultdict(int)
    symbol_counts = defaultdict(int)
    execution_statuses = defaultdict(int)
    total_new_orders = 0
    total_filled_orders = 0

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "35=" not in line:
                continue  # Skip non-FIX log lines

            fix_fields = parse_fix_message(line)
            msg_type = fix_fields.get(TAG_MSG_TYPE)

            if not msg_type:
                continue

            msg_type_name = MSG_TYPES.get(msg_type, f"Other ({msg_type})")
            msg_type_counts[msg_type_name] += 1

            # Track Symbols on New Orders & Executions
            symbol = fix_fields.get(TAG_SYMBOL)
            if symbol:
                symbol_counts[symbol] += 1

            # Analyze Execution Reports (Tag 35 = 8)
            if msg_type == "8":
                ord_status = fix_fields.get(TAG_ORD_STATUS)
                if ord_status:
                    status_name = ORD_STATUSES.get(
                        ord_status, f"Status {ord_status}"
                    )
                    execution_statuses[status_name] += 1
                    if ord_status == "2":  # Filled
                        total_filled_orders += 1

            elif msg_type == "D":  # New Order Single
                total_new_orders += 1

    # Print Report
    print("=" * 50)
    print("           FIX LOG ANALYSIS REPORT")
    print("=" * 50)

    print("\n[1] Message Breakdown:")
    for msg, count in msg_type_counts.items():
        print(f"  - {msg:<28}: {count}")

    print("\n[2] Execution Status Breakdown (Tag 35=8):")
    for status, count in execution_statuses.items():
        print(f"  - {status:<28}: {count}")

    print("\n[3] Top Traded Symbols:")
    sorted_symbols = sorted(
        symbol_counts.items(), key=lambda x: x[1], reverse=True
    )
    for sym, count in sorted_symbols[:10]:
        print(f"  - {sym:<28}: {count} messages")

    print("\n[4] Summary Metrics:")
    print(f"  - Total New Orders (35=D) : {total_new_orders}")
    print(f"  - Total Fills (35=8, 39=2): {total_filled_orders}")
    if total_new_orders > 0:
        fill_rate = (total_filled_orders / total_new_orders) * 100
        print(f"  - Approx. Fill Rate       : {fill_rate:.2f}%")
    print("=" * 50)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fix_parser.py <path_to_fix_log_file>")
        sys.exit(1)

    analyze_fix_log(sys.argv[1])