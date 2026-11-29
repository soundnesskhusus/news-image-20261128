# THE WORLD TODAY — 28 NOV 2026 — SATURDAY EDITION

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/soundnesskhusus/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/soundnesskhusus/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

![THE WORLD TODAY — 28 NOV 2026 — SATURDAY EDITION](entry.png)

One page, six stories: the world as reported on **Saturday, 28 November
2026**. Taiwan votes in local elections under Chinese military
pressure, Victoria throws out Labor after twelve years, Russia claims a
record night of drone interceptions, a blast beside an Afghan school
kills children, hackers breach the US Air Force's cloud, and Netanyahu
offers his rival the premiership first. Nothing here is from an earlier
day's edition.

## The six stories

1. **Taiwan votes** in local elections across all 22 cities and
   counties, backs nuclear power in a referendum, and the KMT holds
   Taipei — while 33 Chinese warplanes circle the island.
2. **Victoria's landslide**: Jess Wilson's Liberal–National coalition
   ends twelve years of Labor rule; Labor falls from 54 seats to about
   five and Premier Ben Carroll loses his own seat.
3. **Russia claims a record** 1,246 Ukrainian drones shot down in one
   night — a claim not independently verified — as Kyiv floats a Black
   Sea ceasefire for food exports.
4. **Blast beside a school** in Asadabad, Kunar: a mining-explosives
   depot blows up, killing 10 and wounding 110, most of them children.
5. **Hackers breach Cloud One**, the US Air Force's cloud platform,
   Reuters reports; Cyber Command is assessing the damage.
6. **Netanyahu offers a rotating premiership** with rival Gadi Eisenkot
   serving first; coalition talks open on Sunday.

## How this image was made

`draw.py` draws the front page with PIL — masthead, a wide lead card,
a two-card row, a three-card row and a sources footer — and writes
`entry.png` (1024×1024). `main.py` is the entrypoint: it walks the
PNG chunks, checks every CRC, validates the 1024×1024 header, inflates
the IDAT data, reverses the scanline filters, samples pixels, then
copies the image into `MAKEFUN_OUTPUT_DIR` and re-reads the copy to
prove it landed intact. Run it with
`MAKEFUN_OUTPUT_DIR=out python3 main.py`.

Sources: Reuters · AP · ABC · BBC. Every story was first reported on
28 November 2026.

The image is deterministic: running `draw.py` twice produces the same
bytes, and `main.py` refuses to copy a file whose checksum does not
match the source it just validated.
