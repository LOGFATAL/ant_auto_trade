def a():
    
    for i in range(0, 10):
        if i > -1: continue
        
        close_order = i
        close_type = '限价止盈'
        break
    else:
        return None, ''
    
    return close_order, close_type


print(a())