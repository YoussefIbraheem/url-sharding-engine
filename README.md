# URL Sharding Engine

A Python implementation of URL sharding using consistent hashing
and async PostgreSQL connections.

## What it does

When you have multiple database nodes and need to distribute data
across them, the naive approach (modulo hashing) breaks down the
moment you add or remove a node — every record potentially moves.

Consistent hashing solves this: only the records that *need* to
move, do. This project applies that concept to URL storage,
routing each URL deterministically to one of three PostgreSQL
shards based on its SHA-256 hash.

## How it works

1. User inputs a URL
2. URL is validated, then hashed with SHA-256 + base64 encoding
3. The first 5 bytes of the hash serve as a stable, deterministic ID
4. A `HashRing` maps that ID to one of three PostgreSQL instances
5. An async connection is opened **only** to the target shard
6. The URL and its ID are inserted into that shard

## Stack

- Python 3.11+
- psycopg (async) — PostgreSQL driver
- uhashring — consistent hashing implementation
- Docker — spins up the three PostgreSQL shard instances

## Running locally
```bash
# Start the three PostgreSQL shards
docker compose up -d

# Install dependencies
pip install -r requirements.txt

# Run
python sharding_py/index.py
```

## Key concept: why consistent hashing?

With simple modulo sharding (`hash % n`), adding a new node
changes `n` and invalidates most of the existing routing.
Consistent hashing places both nodes and keys on a virtual ring —
adding a node only affects its immediate neighbors, leaving the
rest untouched.