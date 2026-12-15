# NYC merchant scan

What does an AI shopping agent find when it goes to buy from New York City shops?

A one-day scan (15 December 2026) of 99 NYC shops: 62 independent NYC shops that an AI assistant recommended to holiday shoppers in my Main Street Share study (November 2026), and 37 retailers headquartered in New York City. For each shop it records:

1. **Agent rules** in the terms of use and robots.txt (rule-based coding, no language models, every match hand-checked).
2. **Machine-readable shopping facts** on product pages: price, stock, barcode, shipping, and a return window an agent can use.
3. **Access** for an honest crawler that says what it is, and for a browser with and without an agent label.
4. **Price parity**: does the price in the page data match the price shown to people?

Findings: [`results/FINDINGS-2026-12-15.md`](results/FINDINGS-2026-12-15.md).

## Headline

Only 3 of 99 New York City shops have written any rule about AI shopping agents, and all three put the agent's actions on the shopper or make it identify itself. Only 6 of 51 shops whose product pages could be read publish a return window an agent can use, and 24 of 99 turned away an honest, self-identified crawler.

## Method

The code reuses three of my open studies, unchanged except where noted:

- `agent-terms-watch/study/fetch.py` and `classify.py` (terms and robots.txt)
- `agent-return-policy/study/crawl.py` and `summarise.py` (product-page facts)
- `black-friday-price-truth/study/wave.py`, copied here as `study/price_wave.py`; the only change routes headless Chrome through the same proxy as the raw fetch

All requests came from US residential connections through `study/us_proxy.py`, which checks the exit is in the US before running and never prints credentials. The crawler is read-only, identifies itself (`AgenticWebCensus`) and obeys robots.txt.

```
python study/us_proxy.py -- python ../agent-terms-watch/study/fetch.py --panel data/panel.csv --out results/terms-2026-12-15
python ../agent-terms-watch/study/classify.py results/terms-2026-12-15
python study/us_proxy.py -- python ../agent-return-policy/study/crawl.py --list data/origins.csv --out results/products-2026-12-15.jsonl
python study/us_proxy.py -- python study/price_wave.py --panel data/price-panel.csv --wave NYC1 --out results/price-NYC1.jsonl
python study/price_summarise.py results/price-NYC1.jsonl --csv results/price-NYC1-pages.csv
```

Hand checks: `results/handcheck-2026-12-15.csv`.

## Data

- `data/panel.csv`: the 99 shops
- `results/terms-2026-12-15/classified.csv`: one row per shop (full terms text is not republished; each row links to the shop's own page)
- `results/products-2026-12-15.jsonl`: product-page facts per shop
- `results/price-NYC1-pages.csv`: price verdict per page

## Limits

One day, 99 shops. The independents are the shops one AI assistant recommended, not a random sample of NYC retail. A shop that walls an honest crawler may admit a disguised one. Terms say what a shop claims the right to do, not what it enforces.

## Author

Tejaswi Naidu. Code under Apache-2.0; coded data under CC BY 4.0.
