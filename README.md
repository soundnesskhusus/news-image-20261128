# THE WORLD TODAY — EVENING EDITION

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/soundnesskhusus/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/soundnesskhusus/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

![THE WORLD TODAY — EVENING EDITION](entry.png)

One page, six stories: the world as reported on **Saturday, 28 November
2026** — the evening refresh. Black Friday shoppers spend a record
$13.1 billion online, the Trump-backed WLFI token crashes 50%
overnight, a magnitude 5.0 quake rattles Los Angeles, a maritime court
lets Falklands oil go ahead, a bus plunges into a ravine in Honduras,
and a strike kills two MSF clinic staff in Gaza. None of these six
appeared in the daytime edition.

## The six stories

1. **Black Friday record**: US online spending hits $13.1 billion,
   up 11% on last year (Adobe Analytics via Reuters) — shoppers buy
   toys and AI gadgets despite inflation.
2. **WLFI crashes 50%**: the Trump family-backed World Liberty token
   falls to a record low near $0.016 after its reserve wallet sells
   $20m of ether at a loss; its USD1 stablecoin briefly hits 94 cents.
3. **Los Angeles quake**: a magnitude 5.0 tremor off Manhattan Beach
   shatters glass at LAX and forces a Delta jet to abort its landing;
   dozens of aftershocks, no major damage.
4. **Falklands oil goes ahead**: the International Tribunal for the
   Law of the Sea votes 18–3 against Argentina's bid to freeze the
   $2.1bn Sea Lion project; drilling starts March 2027.
5. **Honduras bus crash**: a bus hits a pickup truck and plunges into
   a ravine in Comayagua, killing nine and injuring 28.
6. **Gaza clinic strike**: Doctors Without Borders says a drone
   strike on its Gaza City clinic killed two watchmen; 17 of its staff
   have now been killed since October 2023.

## How this image was made

`draw.py` draws the front page with PIL — masthead, a wide lead card,
a two-card row, a three-card row and a sources footer — and writes
`entry.png` (1024×1024). `main.py` is the entrypoint: it walks the
PNG chunks, checks every CRC, validates the 1024×1024 header, inflates
the IDAT data, reverses the scanline filters, samples pixels, then
copies the image into `MAKEFUN_OUTPUT_DIR` and re-reads the copy to
prove it landed intact. Run it with
`MAKEFUN_OUTPUT_DIR=out python3 main.py`.

Sources: Reuters · AP · USGS · MSF. Every story was first reported on
28 November 2026.

The image is deterministic: running `draw.py` twice produces the same
bytes, and `main.py` refuses to copy a file whose checksum does not
match the source it just validated.
