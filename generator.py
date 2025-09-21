"""generator.py
Simple synthetic HTTP/TCP traffic generator for local testing.
*** Use only on your own test network. ***
"""
import argparse
import asyncio
import time
from aiohttp import ClientSession

async def single_client(session, url, delay, requests):
    for _ in range(requests):
        try:
            async with session.get(url) as resp:
                await resp.text()
        except Exception:
            pass
        await asyncio.sleep(delay)

async def run_burst(target_url, concurrency, rate_per_client, duration):
    async with ClientSession() as session:
        tasks = []
        start = time.time()
        while time.time() - start < duration:
            for _ in range(concurrency):
                tasks.append(asyncio.create_task(single_client(session, target_url, 1.0/max(rate_per_client,0.001), 3)))
            await asyncio.sleep(0.5)
        await asyncio.gather(*tasks, return_exceptions=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:8080/', help='target URL (local test server)')
    parser.add_argument('--concurrency', type=int, default=5)
    parser.add_argument('--rate', type=float, default=2.0, help='requests/sec per client')
    parser.add_argument('--duration', type=int, default=30)
    args = parser.parse_args()

    asyncio.run(run_burst(args.url, args.concurrency, args.rate, args.duration))
