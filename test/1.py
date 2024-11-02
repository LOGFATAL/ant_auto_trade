import copy

g_offset_prop: dict[float, list[float]] = {round(i / 10000, 4): [] for i in range(10, 71, 5)}
g_offset_prop_keys = list(g_offset_prop.keys())
for base_offset in g_offset_prop.keys():
    prop_list = g_offset_prop[base_offset]
    prop_list += [0.0, base_offset]
    
    for i in range(len(prop_list), 21):
        pre1 = prop_list[i - 2]
        pre2 = prop_list[i - 1]
        
        prop = pre2 + (pre2 - pre1)
        if i in [3, 7, 13]: prop += 0.0005
        prop_list.append(round(prop, 4))


def GetOffsetProps(sid: int, offset: float) -> None:
    offset_prop = g_offset_prop[offset][:sid + 1]
    return copy.deepcopy(offset_prop)

print(GetOffsetProps(14, 0.006))