# urnetwork-proxy-tools

A small, dependency-free Python CLI for working with the
[URnetwork](https://ur.io) (BringYour) API: list provider locations, find
providers, draw (create) and remove proxy clients, and sanity-check a drawn
proxy's exit IP.

Built for a real workflow: on URnetwork's Free plan only **one** proxy can be
active at a time, so draws are serial — draw one, test it, remove it if the
exit is unusable, then draw the next. This script is the tool that workflow
runs on.

## Requirements

- Python 3.9+ (standard library only)
- `curl` on PATH (used for the exit-IP check)
- A URnetwork account and a long-lived API key

## Setup

Keep your key out of the code. Either export it:

```bash
export URNETWORK_API_KEY="your-key-here"
```

or point the tool at a key file (e.g. a `chmod 600` file outside the repo):

```bash
export URNETWORK_API_KEY_FILE="$HOME/.config/urnetwork/api_key.txt"
```

## Usage

```bash
python run_draw.py locations            # list provider locations
python run_draw.py find <location_id>   # find providers in a location
python run_draw.py draw <location_id>   # draw (create) a proxy client
python run_draw.py remove <client_id>   # remove a proxy client
```

## Notes from real use

- Free-plan proxies are **HTTPS only** (the token goes in the hostname; no
  username/password; the client must connect with TLS). SOCKS5/WireGuard are
  Pro features.
- Provider quality varies a lot: some exits are genuine residential lines,
  many are datacenter boxes. Always verify the exit (ASN, fraud score)
  before trusting a drawn proxy.
- Residential providers go offline without warning. When a node dies,
  remove it and re-draw rather than debugging the client config.

## License

MIT — see [LICENSE](LICENSE).
