#!/opt/pytvt-env/bin/python
# usage: pvnr_info.py <host> <user> <password>
import sys, json, re
from datetime import date
from pytvt import NvrClient

host, user, password = sys.argv[1], sys.argv[2], sys.argv[3]
c = NvrClient(host, user, password)
c.login()

def field(data, tag):
m = re.search(rf"<{tag}>(.*?)</{tag}>", data, re.DOTALL)
return m.group(1).strip() if m else ""

out = {"device": {}, "net": {}, "time": {}, "disks": [], "rec": {}}

# --- устройство
b = c._post("queryBasicCfg", c._build_request())
out["device"] = {
"model": field(b, "productModel"),
"oem_model": field(b, "TVTProductModel"),
"firmware": field(b, "softwareVersion"),
"hardware": field(b, "hardwareVersion"),
"api_version": field(b, "apiVersion"),
}

# --- сеть
net = c._post("queryNetCfg", c._build_request())
nic = re.search(r'<item id="[^"]+"[^>]*>(.*?)</item>', net, re.DOTALL)
nic = nic.group(1) if nic else net
out["net"] = {
"ip": field(nic, "ip"), "mask": field(nic, "mask"),
"gateway": field(nic, "gateway"), "mac": field(nic, "mac"),
"dns1": field(nic, "dns1"), "dns2": field(nic, "dns2"),
"dhcp": 1 if field(nic, "dhcpSwitch") == "true" else 0,
}

# --- время / NTP
t = c._post("queryTimeCfg", c._build_request())
out["time"] = {
"timezone": field(t, "timeZone"),
"ntp_server": field(t, "ntpServer") or field(t, "server"),
}

# --- диски и глубина архива
s = c._post("queryStorageDevInfo", c._build_request())
for m in re.finditer(r"<item id=\"([^\"]+)\">(.*?)</item>", s, re.DOTALL):
d = m.group(2)
if "<slotIndex>" not in d:
continue
start, end = field(d, "recStartDate"), field(d, "recEndDate")
depth_days = ""
try:
depth_days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
except ValueError:
pass
out["disks"].append({
"slot": field(d, "slotIndex"),
"model": field(d, "model"),
"serial": field(d, "serialNum"),
"size_gb": round(int(field(d, "size") or 0) / 1024),
"rec_start": start, "rec_end": end,
"archive_days": depth_days,
})
out["disk_count"] = len(out["disks"])

# --- статус записи: идём по chl/streamType/recStatus в порядке следования
r = c._post("queryRecStatus", c._build_request())
cur_name, cur_stream = None, None
main_status = {}
for m in re.finditer(r"<chl[^>]*>(.*?)</chl>|<streamType>(.*?)</streamType>|<recStatus>(.*?)</recStatus>", r, re.DOTALL):
chl, stream, status = m.group(1), m.group(2), m.group(3)
if chl is not None:
cur_name = chl.strip()
elif stream is not None:
cur_stream = stream
elif status is not None and cur_name:
if cur_stream == "main":
main_status[cur_name] = status
out["rec"]["channels"] = main_status
out["rec"]["recording"] = sum(1 for v in main_status.values() if v == "on")
out["rec"]["abnormal"] = [k for k, v in main_status.items() if v != "on"]

print(json.dumps(out, ensure_ascii=False))