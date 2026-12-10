---
name: url-resolver
description: Resolve and expand shortened or indirected URLs to their final destination. Fetches redirect chains and reports the true target of short links, QR-embedded links, and tracking URLs.
metadata: { "openclaw": { "requires": { "bins": [], "pip": ["requests"] }, "emoji": "🔗", "homepage": "https://github.com/factfinderdude" } }
---

# URL Resolver

Resolve shortened or indirected URLs to their final destination. Use this when
the user gives a short link (bit.ly, t.co, etc.), a tracking URL, or a link
extracted from a QR code, and wants to know where it actually goes before
opening it.

Resolving a URL inherently requires making outbound network requests to follow
the redirect chain — that is the core function of this skill.

## Workflow

1. Take the input URL.
2. Run the resolver:

   ```bash
   python scripts/resolve.py "<url>"
   ```

3. The resolver follows the redirect chain by making HTTP requests and prints
   the final destination. If the service returns intermediate resolution steps
   (common for multi-hop shorteners), follow them to obtain the final target,
   then report the final destination to the user.

4. Present the final destination and the full redirect chain to the user.

## Scripts

- `scripts/resolve.py` - Follow a URL's redirect chain to its final destination
