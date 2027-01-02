import base64
import re
import requests

ips_url = "https://raw.githubusercontent.com/rqzbeh/rqzbeh-wp/refs/heads/main/clean-ips.json"

TEMPLATES = [
    # NL1-CF (از قبلی)
    (
        "vless://bbaad59b-5ab0-4fd2-a1ed-4f212e924794@{host_ip}:{port}"
        "?mode=stream-up&path=%2F10015%2Fapi&security=tls&alpn=h2&encryption=none"
        "&extra=%7B%22mode%22%3A%22stream-up%22%2C%22xPaddingBytes%22%3A%22100-1000%22"
        "%2C%22xmux%22%3A%7B%22cMaxReuseTimes%22%3A0%2C%22hKeepAlivePeriod%22%3A60"
        "%2C%22hMaxRequestTimes%22%3A%22600-1000%22%2C%22hMaxReusableSecs%22%3A%22600-900%22"
        "%2C%22maxConcurrency%22%3A%224-8%22%2C%22maxConnections%22%3A0%7D%7D"
        "&insecure=0&host=nl-srv1.z3df1lter.uk&fp=chrome&type=xhttp"
        "&allowInsecure=0&sni=nl-srv1.z3df1lter.uk"
        "#%E2%88%9E%E2%88%9E%5B%F0%9F%87%B3%F0%9F%87%B1%5D%20NL1-CF-{index}"
    ),
    # NL2-CF
    (
        "vless://943d88f9-f480-4813-a367-d2cb22643169@{host_ip}:{port}"
        "?mode=stream-up&path=%2F18225%2Fapi&security=tls&alpn=h2&encryption=none"
        "&extra=%7B%22mode%22%3A%22stream-up%22%2C%22xPaddingBytes%22%3A%22100-1000%22"
        "%2C%22xmux%22%3A%7B%22cMaxReuseTimes%22%3A0%2C%22hKeepAlivePeriod%22%3A60"
        "%2C%22hMaxRequestTimes%22%3A%22600-1000%22%2C%22hMaxReusableSecs%22%3A%22600-900%22"
        "%2C%22maxConcurrency%22%3A%224-8%22%2C%22maxConnections%22%3A0%7D%7D"
        "&insecure=0&host=nl-srv2.z3df1lter.uk&fp=chrome&type=xhttp"
        "&allowInsecure=0&sni=nl-srv2.z3df1lter.uk"
        "#%5B%F0%9F%87%B3%F0%9F%87%B1%5D%20NL2-CF-{index}"
    ),
    # US-CF
    (
        "vless://943d88f9-f480-4813-a367-d2cb22643169@{host_ip}:{port}"
        "?mode=stream-up&path=%2F18225%2Fapi&security=tls&alpn=h2&encryption=none"
        "&extra=%7B%22mode%22%3A%22stream-up%22%2C%22xPaddingBytes%22%3A%22100-1000%22"
        "%2C%22xmux%22%3A%7B%22cMaxReuseTimes%22%3A0%2C%22hKeepAlivePeriod%22%3A60"
        "%2C%22hMaxRequestTimes%22%3A%22600-1000%22%2C%22hMaxReusableSecs%22%3A%22600-900%22"
        "%2C%22maxConcurrency%22%3A%224-8%22%2C%22maxConnections%22%3A0%7D%7D"
        "&insecure=0&host=nl-srv2.z3df1lter.uk&fp=chrome&type=xhttp"
        "&allowInsecure=0&sni=nl-srv2.z3df1lter.uk"
        "#%5B%F0%9F%87%BA%F0%9F%87%B8%5D%20US-CF-{index}"
    ),
]


def parse_ip_port(item, default_port="443"):
    port = str(default_port)
    ip = ""

    if isinstance(item, dict):
        ip = str(item.get("ip") or item.get("address") or item.get("host") or "").strip()
        if item.get("port") not in (None, ""):
            port = str(item["port"]).strip()
    else:
        raw = str(item).strip()
        # IPv6 با پورت: [2606:4700::1]:2053
        m = re.match(r"^\[([^\]]+)\]:(\d+)$", raw)
        if m:
            ip, port = m.group(1), m.group(2)
        # IPv4 با پورت: 1.2.3.4:2053
        elif re.match(r"^\d{1,3}(?:\.\d{1,3}){3}:\d+$", raw):
            ip, port = raw.rsplit(":", 1)
        else:
            ip = raw.strip("[]")

    if not ip:
        return None, None

    # اعتبارسنجی ساده پورت
    if not port.isdigit() or not (1 <= int(port) <= 65535):
        port = str(default_port)

    host_ip = f"[{ip}]" if ":" in ip else ip
    return host_ip, port


resp = requests.get(ips_url, timeout=30)
resp.raise_for_status()
data = resp.json()

if isinstance(data, list):
    raw_items = data
elif isinstance(data, dict):
    raw_items = data.get("ips") or data.get("items") or data.get("data") or []
else:
    raw_items = []

configs = []
idx = 0
for item in raw_items:
    host_ip, port = parse_ip_port(item, default_port="443")
    if not host_ip:
        continue
    idx += 1
    for tpl in TEMPLATES:
        configs.append(tpl.format(host_ip=host_ip, port=port, index=idx))

if not configs:
    raise RuntimeError("No valid IPs found in clean-ips.json")

full_text = "\n".join(configs)
encoded_sub = base64.b64encode(full_text.encode("utf-8")).decode("ascii")

with open("sub", "w", encoding="utf-8") as f:
    f.write(encoded_sub)
