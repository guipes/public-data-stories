# Public data stories

Data visualizations built from U.S. public data, each one published as a LinkedIn post.
Every story keeps its data, code and outputs together, with sources, method and caveats in its own README.

| Story | Data | Format | Where |
|---|---|---|---|
| Electricity demand, data centers and prices | U.S. EIA (Electric Power Monthly, Electricity Data Browser), DOE / LBNL | 6-page PDF carousel | [energy-data-centers/](energy-data-centers/) |
| Business AI adoption by state | U.S. Census Bureau, Business Trends and Outlook Survey (BTOS) | Animated hex map (GIF / MP4) | [guipes/us-ai-adoption-by-state](https://github.com/guipes/us-ai-adoption-by-state) |

## Electricity demand, data centers and prices

Where electricity demand grew most, prices rose less: the 10 states that added the most commercial electricity sales
from 2019 to 2025 all had price changes below the U.S. benchmark. Built from public EIA and
DOE / LBNL data; these data can't isolate the effect of data centers.

![Page 1 of the carousel](energy-data-centers/output/pages/page_1.png)

## Business AI adoption by state

About 1 in 4 U.S. firms use AI, and the gap between states is wide. Code, data and animation are in
[guipes/us-ai-adoption-by-state](https://github.com/guipes/us-ai-adoption-by-state).

## Running the code

Python 3.10+:

```
pip install -r requirements.txt
cd energy-data-centers
python3 src/make_carousel.py
```

## License

Code: MIT (see [LICENSE](LICENSE)). Data comes from U.S. government sources, credited in each story.

Visualization: Guilherme Maranhão
