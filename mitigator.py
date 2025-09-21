import subprocess
import time

def run(cmd):
    subprocess.run(cmd, shell=True)

def block_ip(ip, mit_cfg):
    if not ip:
        return
    method = mit_cfg.get('method','iptables')
    duration = mit_cfg.get('block_duration',3600)
    if method == 'iptables':
        run(f"iptables -I INPUT -s {ip} -j DROP")
        time.sleep(duration)
        run(f"iptables -D INPUT -s {ip} -j DROP")
    elif method == 'nftables':
        run(f"nft add element inet filter blacklist {{ {ip} }}")
        time.sleep(duration)
        run(f"nft delete element inet filter blacklist {{ {ip} }}")
    else:
        pass
