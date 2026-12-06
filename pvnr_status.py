#!/opt/pytvt-env/bin/python
# pvnr_status.py — статус каналов NVR для Zabbix (внешняя проверка).
# usage: pvnr_status.py <host> <user> <password>
# Возвращает JSON: {"total", "offline", "channels": [{num, name, ip, online}]}
# Частота опроса в шаблоне — раз в минуту.

import sys, json
from pytvt import NvrClient

# Аргументы приходят от Zabbix из ключа элемента:
# pvnr_status.py[{$PVNR_IP},{$PVNR_USER},{$PVNR_PASS}]
host, user, password = sys.argv[1], sys.argv[2], sys.argv[3]

c = NvrClient(host, user, password)
c.login()  # аутентификация на API-сервере регистратора (TCP 6036)

chs = c.query_channels()  # список каналов с их состоянием

out = {"total": 0, "offline": 0, "channels": []}
for ch in chs:
    on = 1 if ch.online else 0
    if not on:
        out["offline"] += 1
    out["total"] += 1
    out["channels"].append({
        "num": ch.chl_num,   # номер канала — источник {#NUM} в LLD
        "name": ch.name,     # имя канала   — источник {#NAME} в LLD
        "ip": ch.ip,         # IP камеры    — источник {#IP} в LLD
        "online": on,        # 1 = камера онлайн, 0 = офлайн
    })

# JSON забирает мастер-элемент; зависимые элементы и LLD разбирают его через JSONPATH
print(json.dumps(out))
