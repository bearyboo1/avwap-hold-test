# Bitcoin CME gap test

Do Bitcoin CME gaps get filled more often than fake gaps the same size? Write-up:
[Do Bitcoin CME gaps always fill?](https://vwapmap.live/learn/do-bitcoin-cme-gaps-fill)

## Result (471 weekends, Dec 2017 to Dec 2026)

| Touched within | Real gap | Fake gap | Random weekday hour |
|---|---|---|---|
| 1 day | 55.6% | 62.8% | 57.2% |
| 1 week | 80.2% | 81.5% | 77.4% |
| 4 weeks | 88.9% | 89.9% | 88.2% |
| 90 days | 92.4% | 93.9% | 92.1% |
| By Dec 29, 2026 | 96.8% | 98.9% | |

One-week difference, real minus fake: -1.3 points (95% bootstrap interval -6.6 to +4.0).

## How it works

- **Gap:** the Friday 4:00 PM Chicago close against the Sunday 5:00 PM Chicago open, the
  hours when CME Bitcoin futures stop and restart.
- **Real level:** the Friday close. **Fake level:** the same distance from the Sunday open,
  on the other side, where no gap exists.
- **Random-time check:** a level the same percent away from price at five random weekday hours.
- **Touch:** an hourly bar's range includes the level, starting with the Sunday-open hour.

## Run it

1. Download `btcusd_bitstamp_1min_2012-2025.csv.gz` and `btcusd_bitstamp_1min_latest.csv`
   from [ff137/bitstamp-btcusd-minute-data](https://github.com/ff137/bitstamp-btcusd-minute-data).
2. `pip install pandas numpy`
3. `python3 gap_test.py btcusd_bitstamp_1min_2012-2025.csv.gz btcusd_bitstamp_1min_latest.csv results.pkl`
4. `python3 analyze.py results.pkl`

`chart.py` draws the summary chart (needs matplotlib).

## Limits

- Bitstamp spot prices stand in for CME futures prices. The futures trade at a premium or
  discount to spot, so exact gap levels differ from a CME chart.
- CME holiday closures aren't modeled; every weekend uses the Friday/Sunday times above.
- Hourly bars: a touch is counted in the hour it happens, not the minute.
- One definition of a fill. Others could give other numbers.
