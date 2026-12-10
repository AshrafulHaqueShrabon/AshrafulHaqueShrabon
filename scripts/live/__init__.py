"""Live data: API fetchers (standard library only) with a last-known-good cache.

The GitHub module separates pure parsing from fetching, which goes through
an injectable HTTP client, so parsing and the fallback logic can be tested
offline.
"""
