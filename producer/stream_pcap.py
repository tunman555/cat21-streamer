# producer/stream_pcap.py
import asyncio
import json
import argparse
import websockets
from decoder.cat21 import iter_cat21_records

async def stream_pcap(file_path: str,
                      ws_url: str = "ws://localhost:8000/ws/ingest",
                      delay: float = 0.1,
                      udp_ports: set[int] | None = None):
    # Note: websockets==12+ recommended
    async with websockets.connect(ws_url, max_size=None) as ws:
        for record in iter_cat21_records(file_path, udp_ports=udp_ports):
            await ws.send(json.dumps(record, default=str))

            # throttle each packet
            await asyncio.sleep(delay)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pcap", help="Path to pcap/pcapng file")
    parser.add_argument("--ws", default="ws://localhost:8000/ws/ingest", help="WebSocket URL")
    parser.add_argument("--delay", type=float, default=0.1, help="Delay between messages (seconds)")
    parser.add_argument("--ports", type=str, default="", help="Comma-separated UDP dst ports filter, e.g. 30000,31000")
    args = parser.parse_args()

    ports = set(int(p.strip()) for p in args.ports.split(",") if p.strip()) if args.ports else None
    asyncio.run(stream_pcap(args.pcap, args.ws, args.delay, ports))

if __name__ == "__main__":
    main()
 