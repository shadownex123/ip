import base64
import requests

ips_url = "https://raw.githubusercontent.com/rqzbeh/rqzbeh-wp/refs/heads/main/clean-ips.json"

base_config = (
    "vless://bbaad59b-5ab0-4fd2-a1ed-4f212e924794@{host_ip}:443"
    "?mode=stream-up&path=%2F10015%2Fapi&security=tls&alpn=h2&encryption=none"
    "&extra=%7B%22mode%22%3A%22stream-up%22%2C%22xPaddingBytes%22%3A%22100-1000%22"
    "%2C%22xmux%22%3A%7B%22cMaxReuseTimes%22%3A0%2C%22hKeepAlivePeriod%22%3A60"
    "%2C%22hMaxRequestTimes%22%3A%22600-1000%22%2C%22hMaxReusableSecs%22%3A%22600-900%22"
    "%2C%22maxConcurrency%22%3A%224-8%22%2C%22maxConnections%22%3A0%7D%7D"
    "&insecure=0&host=nl-srv1.z3df1lter.uk&fp=chrome&type=xhttp"
    "&allowInsecure=0&sni=nl-srv1.z3df1lter.uk"
    "#%E2%88%9E%E2%88%9E%5B%F0%9F%87%B3%F0%9F%87%B1%5D%20NL1-CF-{index}"
)

resp = requests.get(ips_url, timeout=30)
resp.raise_for_status()
data = resp.json()

raw_ips = data if isinstance(data, list) else data.get("ips", [])

configs = []
for i, item in enumerate(raw_ips, start=1):
    ip = item.get("ip") if isinstance(item, dict) else item
    if not ip:
        continue
    ip = str(ip).strip()
    host_ip = f"[{ip}]" if ":" in ip else ip
    configs.append(base_config.format(host_ip=host_ip, index=i))

if not configs:
    raise RuntimeError("No valid IPs found in clean-ips.json")

full_text = "\n".join(configs)
encoded_sub = base64.b64encode(full_text.encode("utf-8")).decode("ascii")

with open("sub", "w", encoding="utf-8") as f:
    f.write(encoded_sub)
