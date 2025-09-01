# decoder/cat21.py
from scapy.all import PcapReader
try:
    from scapy.utils import PcapNgReader
except ImportError:
    PcapNgReader = None

from scapy.layers.inet import UDP
from scapy.packet import Raw
import asterix4py
from .flatten import flatten_json
import time 

def _open_reader(file_path):
    # Try libpcap first, then pcapngß
    try:
        return PcapReader(file_path)
    except Exception:
        if PcapNgReader is None:
            raise
        return PcapNgReader(file_path)

def iter_cat21_records(file_path: str, udp_ports: set[int] | None = None):
    """
    Yield flattened CAT21 dicts from a pcap/pcapng.
    Set udp_ports={30000,...} to filter if needed.
    """
    with _open_reader(file_path) as reader:
        for pkt in reader:
            
            try:
                if UDP not in pkt or Raw not in pkt:
                    continue
                if udp_ports and pkt[UDP].dport not in udp_ports:
                    continue

                payload = bytes(pkt[Raw].load)
                if not payload:
                    continue

                parser = asterix4py.AsterixParser(payload)
                records = parser.get_result() or []   

                yield records
                #time.sleep(0.1)  # yield to event loop if needed
            except Exception:
                # Ignore noisy frames; add logging if needed
                continue
