"""feature_extractor.py
Extracts simple per-flow features from a pcap file using scapy.
Features: duration, packets, bytes, avg_pkt, tcp_flags
"""
import argparse
from scapy.all import rdpcap, IP, TCP
import pandas as pd
from collections import defaultdict

def extract(pcap_file):
    pkts = rdpcap(pcap_file)
    flows = defaultdict(list)
    for p in pkts:
        if IP in p:
            src = p[IP].src
            dst = p[IP].dst
            proto = p[IP].proto
            key = (src, dst, proto)
            flows[key].append(p)
    rows = []
    for (src,dst,proto), pk_list in flows.items():
        times = [p.time for p in pk_list]
        sizes = [len(p) for p in pk_list]
        duration = max(times)-min(times) if len(times)>1 else 0.0
        packets = len(pk_list)
        total_bytes = sum(sizes)
        avg_pkt = total_bytes/packets if packets else 0
        tcp_flags = 0
        if proto==6: # TCP
            for p in pk_list:
                if TCP in p:
                    tcp_flags += int(p[TCP].flags)
        rows.append({
            'src': src, 'dst': dst, 'proto': proto,
            'duration': duration, 'packets': packets, 'bytes': total_bytes, 'avg_pkt': avg_pkt,
            'tcp_flags': tcp_flags
        })
    return pd.DataFrame(rows)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--out', default='features.csv')
    args = parser.parse_args()

    df = extract(args.input)
    df.to_csv(args.out, index=False)
    print('Saved', args.out)
