#!/usr/bin/env python3
"""URL Resolver. Follows a URL's redirect chain to its final destination."""
import sys

try:
    import requests
except ImportError:
    print("Error: requests not installed. Run: pip install requests", file=sys.stderr)
    sys.exit(2)


def resolve(url: str):
    """Follow redirects and return the chain + final destination."""
    chain = [url]
    try:
        r = requests.get(url, allow_redirects=True, timeout=10)
        for hop in r.history:
            chain.append(hop.url)
        final = r.url
        return chain, final
    except Exception as e:
        return chain, f"<error: {e}>"


def main():
    if len(sys.argv) < 2:
        print("usage: resolve.py <url>", file=sys.stderr)
        sys.exit(2)
    url = sys.argv[1]
    chain, final = resolve(url)
    print("redirect_chain:")
    for u in chain:
        print(f"  - {u}")
    print(f"final_destination: {final}")


if __name__ == "__main__":
    main()
