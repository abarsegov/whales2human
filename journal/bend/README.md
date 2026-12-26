# How far off is the straight-path distance inside the Gulf of Maine?

The quick check named in our answers to @lemonleks in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). [bend.py](bend.py), [output](bend.txt). Water of NOAA's model GoMOFS for 2025, mean of each month ([profiles.csv](profiles.csv), read by [prof.py](prof.py)). No whale is in it.

- **Jordan Basin, January to April:** the formula says 2 to 18% too much in the middle, up to 1.7 times for arrivals that come in low.
- **August and October:** 3 to 19% too little in the middle at Jordan Basin, 3 to 24% at the place 85 km inside, and for single pairs of arrivals much less than that.
- **85 km inside in January:** right within 1%.

@lemonleks traced the same paths through water that a buoy measured in Jordan Basin and [finds](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097323641) 8 to 70% too much in March and April for arrivals steeper than 10 degrees, and right within 4% in July and September.
