# Paper numbers v2 (generated 2026-10-31T03:17:36+07:00 by paper_figures_v2.py; corpus_version 3; N = 468)

## Fig. 2 (draft) - topic x method lift heatmap
rows = 9 most frequent topics; columns = each row's highest-lift method (pairs n >= 8), then the most frequent methods up to 12; injection-mould block folded; cells shown when n >= 3; colour = lift, number = theses

- engineering-technical-education: power-electronic-conversion n=22 lift=3.50; energy-generation-and-storage n=7 lift=2.92; signals-and-instrumentation n=13 lift=3.34; sensing-and-data-acquisition n=21 lift=1.61; fluid-power-actuation n=6 lift=1.49; embedded-machine-automation n=7 lift=0.62; machining-cutting-and-tooling n=5 lift=1.34; mechanical-property-testing n=3 lift=0.31; remote-and-mobile-control n=7 lift=1.56; mechanical-design-and-prototyping n=18 lift=1.56
- industrial-equipment-production: MOULD n=38 lift=6.90; embedded-machine-automation n=4 lift=0.45; mechanical-design-and-prototyping n=7 lift=0.76
- electric-power-energy: power-electronic-conversion n=22 lift=8.17; energy-generation-and-storage n=14 lift=13.65; signals-and-instrumentation n=3 lift=1.80; sensing-and-data-acquisition n=8 lift=1.43; embedded-machine-automation n=4 lift=0.83; mechanical-design-and-prototyping n=6 lift=1.22
- household-personal-products: MOULD n=25 lift=9.08
- electronics-instrumentation: power-electronic-conversion n=10 lift=4.13; signals-and-instrumentation n=13 lift=8.67; sensing-and-data-acquisition n=14 lift=2.79; embedded-machine-automation n=4 lift=0.92
- industrial-automation-handling: sensing-and-data-acquisition n=12 lift=2.48; fluid-power-actuation n=13 lift=8.67; embedded-machine-automation n=8 lift=1.92; mechanical-design-and-prototyping n=5 lift=1.17
- machine-tools-maintenance: machining-cutting-and-tooling n=18 lift=14.04; mechanical-design-and-prototyping n=9 lift=2.28
- polymers-rubber-composites: polymer-processing n=15 lift=19.08; mechanical-property-testing n=18 lift=5.63
- robotics-autonomous-systems: sensing-and-data-acquisition n=6 lift=1.61; embedded-machine-automation n=6 lift=1.87; remote-and-mobile-control n=8 lift=6.24; mechanical-design-and-prototyping n=14 lift=4.25

## Cohort tests - stratified chi-square, label x academic year within department

| dimension | chi2 (not stratified) | df | p | chi2 (stratified) | df | p |
|---|---:|---:|---:|---:|---:|---:|
| topics | 107.3 | 68 | 0.0017 | 223.3 | 214 | 0.3167 |
| methods | 135.1 | 78 | 0.0001 | 340.3 | 288 | 0.0184 |
| triz | 81.5 | 66 | 0.0950 | 303.2 | 286 | 0.2316 |

Per department (Bonferroni threshold 0.05/21 = 0.0024):

| department | dimension | chi2 | df | p |
|---|---|---:|---:|---:|
| Civil & Env. | topics | 22.1 | 22 | 0.4550 |
| Electrical | topics | 10.7 | 18 | 0.9047 |
| Electronics | topics | 55.7 | 54 | 0.4116 |
| Industrial | topics | 25.0 | 30 | 0.7261 |
| IPTM | topics | 38.8 | 38 | 0.4319 |
| Mechanical | topics | 55.8 | 38 | 0.0311 |
| Welding | topics | 15.2 | 14 | 0.3647 |
| Civil & Env. | methods | 42.3 | 30 | 0.0676 |
| Electrical | methods | 13.4 | 28 | 0.9911 |
| Electronics | methods | 59.7 | 54 | 0.2764 |
| Industrial | methods | 23.2 | 36 | 0.9507 |
| IPTM | methods | 50.2 | 50 | 0.4664 |
| Mechanical | methods | 127.3 | 64 | 0.0000 |
| Welding | methods | 24.3 | 26 | 0.5606 |
| Civil & Env. | triz | 37.7 | 36 | 0.3903 |
| Electrical | triz | 37.6 | 36 | 0.3962 |
| Electronics | triz | 41.3 | 48 | 0.7426 |
| Industrial | triz | 27.8 | 38 | 0.8876 |
| IPTM | triz | 39.5 | 44 | 0.6632 |
| Mechanical | triz | 85.1 | 54 | 0.0044 |
| Welding | triz | 34.1 | 30 | 0.2749 |

## Fig. 3 (draft) - cohort trends

(a) department mix per cohort (theses, share of cohort)

- 2013 (n=81): Mechanical 13, Electronics 27, IPTM 16, Civil & Env. 7, Industrial 5, Electrical 9, Welding 4
- 2014 (n=266): Mechanical 85, Electronics 84, IPTM 14, Civil & Env. 27, Industrial 17, Electrical 20, Welding 19
- 2015 (n=121): Mechanical 39, Electronics 25, IPTM 31, Civil & Env. 5, Industrial 14, Electrical 1, Welding 6

(b) Mechanical: theses with the label / cohort size

- Injection mould: 2013 1/13 (8%), 2014 26/85 (31%), 2015 19/39 (49%)
- TRIZ #35: 2013 1/13 (8%), 2014 32/85 (38%), 2015 22/39 (56%)
- TRIZ #26: 2013 1/13 (8%), 2014 24/85 (28%), 2015 21/39 (54%)
- Design & prototyping: 2013 5/13 (38%), 2014 23/85 (27%), 2015 3/39 (8%)

(c) mean pairwise Jaccard of pooled labels within department x cohort (n < 5 masked)

- Mechanical: 2013 n=13 0.131, 2014 n=85 0.121, 2015 n=39 0.218
- Electronics: 2013 n=27 0.113, 2014 n=84 0.106, 2015 n=25 0.102
- IPTM: 2013 n=16 0.120, 2014 n=14 0.086, 2015 n=31 0.093
- Civil & Env.: 2013 n=7 0.100, 2014 n=27 0.161, 2015 n=5 0.138
- Industrial: 2013 n=5 0.053, 2014 n=17 0.092, 2015 n=14 0.075
- Electrical: 2013 n=9 0.209, 2014 n=20 0.177, 2015 n=1 -
- Welding: 2013 n=4 -, 2014 n=19 0.233, 2015 n=6 0.232

## Fig. B (alternative to Table III) - % of each department's theses per topic

columns = each department's two most frequent topics

- Mechanical: industrial-equipment-production 35.0, household-personal-products 20.4, engineering-technical-education 7.3, electric-power-energy 2.2, manufacturing-productivity-quality 1.5, welding-joining-fabrication 1.5, metals-surface-engineering 2.2
- Electronics: industrial-equipment-production 2.2, engineering-technical-education 17.6, electric-power-energy 9.6, academic-learning-administration 3.7, manufacturing-productivity-quality 0.7, electronics-instrumentation 8.1, metals-surface-engineering 1.5
- IPTM: industrial-equipment-production 4.9, engineering-technical-education 16.4, electric-power-energy 3.3, academic-learning-administration 24.6, geotechnical-flood-engineering 1.6, manufacturing-productivity-quality 4.9, electronics-instrumentation 1.6
- Civil & Env.: engineering-technical-education 2.6, concrete-masonry-materials 33.3, geotechnical-flood-engineering 25.6, wood-furniture-products 2.6, manufacturing-productivity-quality 2.6
- Industrial: engineering-technical-education 2.8, wood-furniture-products 41.7, manufacturing-productivity-quality 19.4, electronics-instrumentation 2.8, welding-joining-fabrication 2.8
- Electrical: industrial-equipment-production 3.3, engineering-technical-education 53.3, electric-power-energy 40.0, electronics-instrumentation 46.7, welding-joining-fabrication 3.3
- Welding: industrial-equipment-production 3.4, engineering-technical-education 27.6, manufacturing-productivity-quality 3.4, welding-joining-fabrication 44.8, metals-surface-engineering 37.9

## Fig. M (alternative) - Mechanical thesis-thesis graph per cohort

edges: 3-dimension label similarity >= 0.5; layout fixed over all 137 Mechanical theses (1109 edges); orange = injection-mould project

- 2013: n=13, mould 1, edges within cohort 8
- 2014: n=85, mould 26, edges within cohort 350
- 2015: n=39, mould 19, edges within cohort 174

