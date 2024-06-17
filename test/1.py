from datetime import datetime, timedelta

# 服务器开服时间
server_start_date = datetime(2024, 4, 1)
# 给定的当前时间
current_date = datetime(2024, 5, 6)

def is_event_active(server_start, current, start_offset_days=7, event_duration_days=7, cycle_days=21):
    # 计算初次活动的起始和结束时间
    first_event_start = server_start + timedelta(days=start_offset_days)

    # 如果当前日期在首次活动周期后
    offset_days = (current - first_event_start).days
    if offset_days < 0:
        return False

    # 计算当前所在的周期
    cycle_length = event_duration_days + cycle_days
    cycles_passed = offset_days // cycle_length

    # 计算当前周期的起始和结束时间
    current_cycle_start = first_event_start + timedelta(days=cycles_passed * cycle_length)
    current_cycle_end = current_cycle_start + timedelta(days=event_duration_days - 1)

    return current_cycle_start <= current <= current_cycle_end

# 检查活动是否在给定当前时间处于开启状态
is_active = is_event_active(server_start_date, current_date)
print("活动开启状态:", is_active)
