import json
from common.utils import GetRootPath


print(type(GetRootPath()))

with open(r'F:\PUG\GAC\ant_auto_trade\config\user.json', 'r') as f:
    js = json.load(f)
    print(js)