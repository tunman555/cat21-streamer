import asterix4py
from scapy.all import *
import datetime
import pandas as pd

def flatten_json(y):
    out = {}

    def flatten(x, name=''):
        if type(x) is dict:
            for a in x:
                flatten(x[a], name + str(a) + '_')
        elif type(x) is list:
            i = 0
            for a in x:
                flatten(a, name + str(i) + '_')
                i += 1
        else:
            out[name[:-1]] = x

    flatten(y)
    return out

def ToD2Ts(ToD):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    hms = time.strftime('%H:%M:%S', time.gmtime(ToD))
    return today + " " + hms 

def flatten_json(y):
    out = {}
    def flatten(x, name=''):
        if isinstance(x, dict):
            for k, v in x.items():
                flatten(v, f"{name}{k}_")
        elif isinstance(x, list):
            for i, a in enumerate(x):
                flatten(a, f"{name}{i}_")
        else:
            out[name[:-1]] = x
    flatten(y)
    return out

def decode_pcap(file_path, udp_ports=None):
    """
    Decode one pcap/pcapng file into a DataFrame of CAT21 records.
    Set udp_ports to a set like {30000, 31000} to filter by port (optional).
    """
    cat21_rows = []

    # PcapReader streams (lower memory). Works for pcap; recent scapy also handles pcapng.
    with PcapReader(file_path) as reader:
        for pkt in reader:
            try:
                # Must be UDP with payload
                if UDP not in pkt or Raw not in pkt:
                    continue

                if udp_ports and pkt[UDP].dport not in udp_ports:
                    continue

                payload = bytes(pkt[Raw].load)
                if not payload:
                    continue

                # asterix4py expects bytes, not hex strings
                parser = asterix4py.AsterixParser(payload)
                records = parser.get_result() or []  # list of dicts
                print(records)
                for rec in records:
                    flat = flatten_json(rec)

                    # category key can vary by definition; normalize then check
                    cat = flat.get('category') or flat.get('cat') or flat.get('_CAT')
                    try:
                        if int(cat) != 21:
                            continue
                    except (TypeError, ValueError):
                        continue

                    cat21_rows.append(flat)

            except Exception:
                # swallow noisy frames; consider logging if you need to debug
                continue

    return pd.DataFrame(cat21_rows)
    
    
file = "./data/SPACEBASE1_20250801_083506.pcap"
df = decode_pcap(file)
print(df.head())