import copy

g_amount_prop: dict[int, list[float]] = {i: [] for i in range(2, 21, 2)}
g_amount_prop[2]  = [0.2100] + [0.2100] * 2
g_amount_prop[4]  = [0.1050] + [0.1050] * 2 + [0.15750] * 2
g_amount_prop[6]  = [0.0700] + [0.0700] * 2 + [0.10500] * 4
g_amount_prop[8]  = [0.0420] + [0.0420] * 2 + [0.06300] * 4 + [0.1260] * 2
g_amount_prop[10] = [0.0300] + [0.0300] * 2 + [0.04500] * 4 + [0.0900] * 4
g_amount_prop[12] = [0.0230] + [0.0230] * 2 + [0.03450] * 4 + [0.0690] * 6
g_amount_prop[14] = [0.0175] + [0.0175] * 2 + [0.02625] * 4 + [0.0525] * 6 + [0.07875] * 2
g_amount_prop[16] = [0.0140] + [0.0140] * 2 + [0.02100] * 4 + [0.0420] * 6 + [0.06300] * 4
g_amount_prop[18] = [0.0115] + [0.0115] * 2 + [0.01725] * 4 + [0.0345] * 6 + [0.05175] * 6
g_amount_prop[20] = [0.0100] + [0.0100] * 2 + [0.01500] * 4 + [0.0300] * 6 + [0.04500] * 8

g_offset_prop: dict[float, list[float]] = {round(i / 10000, 4): [] for i in range(30, 71, 5)}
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

        
def GetAmountProps(sid: int) -> None:
    return copy.deepcopy(g_amount_prop[sid])

def GetOffsetProps(sid: int) -> None:
    offset_prop = [offsets[:sid + 1] for offsets in g_offset_prop.values()]
    return copy.deepcopy(offset_prop)