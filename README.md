# Black Diamen Fraud Radar

A Python tool that watches official fraud alert feeds and ranks scams by how close they are to Santa Clarita, CA.

## Sources
- FBI IC3 public service announcements
- FBI Los Angeles field office news
- LA County Consumer and Business Affairs (DCBA)
- California Attorney General news

## Alert levels
- RED ALERT: right in my area (score 5 or more)
- ALERT: LA County area (score 3 or 4)
- WATCH: wider fraud trends

## How to run
1. python3 -m venv .venv
2. source .venv/bin/activate
3. pip install -r requirements.txt
4. python3 radar.py

## What I learned
- Reading RSS feeds with urllib and ElementTree
- Filtering and scoring text with keyword lists
- Fixing SSL certificate errors on a work network with truststore

## Roadmap
- Save results to CSV
- Only show new alerts since the last run
- Run it on a schedule

## License
MIT
