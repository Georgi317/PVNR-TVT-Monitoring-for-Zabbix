GNU nano 7.2 /usr/lib/zabbix/externalscripts/pvnr_status.py
#!/opt/pytvt-env/bin/python
# usage: pvnr_status.py <host> <user> <password>
import sys, json
from pytvt import NvrClient

host, user, password = sys.argv[1], sys.argv[2], sys.argv[3]
c = NvrClient(host, user, password)
c.login()
chs = c.query_channels()
out = {"total": 0, "offline": 0, "channels": []}
for ch in chs:
on = 1 if ch.online else 0
if not on:
out["offline"] += 1
out["total"] += 1
out["channels"].append({
"num": ch.chl_num, "name": ch.name, "ip": ch.ip, "online": on
})
print(json.dumps(out))