# Label-pair archetypes: all tested pairs

All label pairs across two dimensions with support n_ab >= 10 (137 pairs; corpus_version 3, N = 468). Injection-mould methods are folded into one label (MOULD). One-sided hypergeometric test P[X >= n_ab], Benjamini-Hochberg over all rows. An archetype = lift > 1 and q < 0.05. `in_fig` = plotted in the paper's archetype figure. Source: `archetype_significance.csv` (`scripts/archetype_significance.py`).

| kind | label a | label b | n_ab | n_a | n_b | expected | lift | p | q (BH) | archetype | in_fig |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| methodsxtriz | feedback-and-process-control | 23 | 52 | 52 | 75 | 8.33 | 6.240 | 2.56e-51 | 3.5e-49 | yes | yes |
| methodsxtriz | fluid-power-actuation | 29 | 26 | 27 | 29 | 1.67 | 15.540 | 3e-38 | 2.06e-36 | yes |  |
| methodsxtriz | MOULD | 26 | 39 | 46 | 64 | 6.29 | 6.200 | 1.07e-32 | 3.67e-31 | yes | yes |
| methodsxtriz | material-characterization | 40 | 27 | 49 | 42 | 4.40 | 6.140 | 4.33e-20 | 4.57e-19 | yes |  |
| methodsxtriz | composite-material-fabrication | 40 | 18 | 20 | 42 | 1.79 | 10.029 | 4.66e-19 | 4.25e-18 | yes |  |
| methodsxtriz | mechanical-property-testing | 40 | 29 | 65 | 42 | 5.83 | 4.971 | 1.69e-18 | 1.36e-17 | yes |  |
| methodsxtriz | MOULD | 35 | 35 | 46 | 104 | 10.22 | 3.424 | 1.58e-16 | 1.14e-15 | yes |  |
| methodsxtriz | material-handling-machinery | 29 | 21 | 55 | 29 | 3.41 | 6.162 | 1.33e-15 | 8.7e-15 | yes |  |
| methodsxtriz | polymer-processing | 40 | 14 | 16 | 42 | 1.44 | 9.750 | 2.47e-14 | 1.54e-13 | yes |  |
| methodsxtriz | material-characterization | 35 | 33 | 49 | 104 | 10.89 | 3.031 | 5.92e-13 | 3.01e-12 | yes |  |
| methodsxtriz | mechanical-property-testing | 35 | 39 | 65 | 104 | 14.44 | 2.700 | 6.39e-13 | 3.13e-12 | yes |  |
| methodsxtriz | data-communications-and-telemetry | 24 | 23 | 55 | 45 | 5.29 | 4.349 | 2.65e-12 | 1.13e-11 | yes |  |
| methodsxtriz | mechanical-design-and-prototyping | 15 | 38 | 77 | 88 | 14.48 | 2.625 | 9.75e-12 | 4.05e-11 | yes | yes |
| methodsxtriz | power-electronic-conversion | 19 | 19 | 42 | 42 | 3.77 | 5.041 | 2e-11 | 7.72e-11 | yes |  |
| methodsxtriz | cementitious-material-processing | 40 | 12 | 15 | 42 | 1.35 | 8.914 | 2.08e-11 | 7.72e-11 | yes |  |
| methodsxtriz | motor-motion-and-positioning | 15 | 32 | 59 | 88 | 11.09 | 2.884 | 3.3e-11 | 1.16e-10 | yes |  |
| methodsxtriz | mechanical-property-testing | 22 | 18 | 65 | 28 | 3.89 | 4.629 | 1.76e-10 | 5.73e-10 | yes |  |
| methodsxtriz | cementitious-material-processing | 22 | 10 | 15 | 28 | 0.90 | 11.143 | 2.6e-10 | 8.3e-10 | yes |  |
| methodsxtriz | material-handling-machinery | 5 | 26 | 55 | 69 | 8.11 | 3.206 | 4.05e-10 | 1.26e-09 | yes |  |
| methodsxtriz | multimedia-and-elearning | 1 | 18 | 19 | 140 | 5.68 | 3.167 | 2.31e-09 | 6.6e-09 | yes |  |
| methodsxtriz | plc-and-ladder-control | 29 | 11 | 22 | 29 | 1.36 | 8.069 | 3.09e-09 | 8.47e-09 | yes |  |
| methodsxtriz | material-characterization | 22 | 15 | 49 | 28 | 2.93 | 5.117 | 3.28e-09 | 8.8e-09 | yes |  |
| methodsxtriz | embedded-machine-automation | 23 | 30 | 75 | 75 | 12.02 | 2.496 | 2.31e-08 | 5.86e-08 | yes |  |
| methodsxtriz | polymer-processing | 35 | 14 | 16 | 104 | 3.56 | 3.938 | 2.78e-08 | 6.92e-08 | yes |  |
| methodsxtriz | composite-material-fabrication | 35 | 16 | 20 | 104 | 4.44 | 3.600 | 2.92e-08 | 7.16e-08 | yes |  |
| methodsxtriz | embedded-machine-automation | 28 | 20 | 75 | 42 | 6.73 | 2.971 | 3.66e-07 | 8.35e-07 | yes |  |
| methodsxtriz | surface-and-degradation-testing | 35 | 15 | 20 | 104 | 4.44 | 3.375 | 3.86e-07 | 8.68e-07 | yes |  |
| methodsxtriz | data-communications-and-telemetry | 1 | 32 | 55 | 140 | 16.45 | 1.945 | 3.1e-06 | 6.42e-06 | yes | yes |
| methodsxtriz | application-and-interface-development | 24 | 11 | 26 | 45 | 2.50 | 4.400 | 5.12e-06 | 1.05e-05 | yes |  |
| methodsxtriz | survey-and-user-evaluation | 1 | 34 | 61 | 140 | 18.25 | 1.863 | 5.54e-06 | 1.12e-05 | yes | yes |
| methodsxtriz | machining-cutting-and-tooling | 15 | 14 | 25 | 88 | 4.70 | 2.978 | 2.02e-05 | 3.91e-05 | yes |  |
| methodsxtriz | signals-and-instrumentation | 24 | 10 | 26 | 45 | 2.50 | 4.000 | 4.2e-05 | 7.88e-05 | yes |  |
| methodsxtriz | power-electronic-conversion | 23 | 17 | 42 | 75 | 6.73 | 2.526 | 5.34e-05 | 9.89e-05 | yes |  |
| methodsxtriz | embedded-machine-automation | 11 | 16 | 75 | 39 | 6.25 | 2.560 | 7.67e-05 | 0.000136 | yes |  |
| methodsxtriz | fluid-power-actuation | 5 | 12 | 27 | 69 | 3.98 | 3.014 | 0.00012 | 0.000211 | yes |  |
| methodsxtriz | remote-and-mobile-control | 24 | 10 | 30 | 45 | 2.88 | 3.467 | 0.000177 | 0.000307 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 23 | 26 | 87 | 75 | 13.94 | 1.865 | 0.000205 | 0.000351 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 28 | 17 | 87 | 42 | 7.81 | 2.177 | 0.000427 | 0.000714 | yes |  |
| methodsxtriz | database-and-web-systems | 1 | 22 | 40 | 140 | 11.97 | 1.839 | 0.000472 | 0.000778 | yes |  |
| methodsxtriz | signals-and-instrumentation | 1 | 16 | 26 | 140 | 7.78 | 2.057 | 0.00058 | 0.000946 | yes |  |
| methodsxtriz | thermal-processing-and-cooling | 35 | 11 | 19 | 104 | 4.22 | 2.605 | 0.000615 | 0.000991 | yes |  |
| methodsxtriz | authentication-and-access-control | 1 | 15 | 24 | 140 | 7.18 | 2.089 | 0.000696 | 0.0011 | yes |  |
| methodsxtriz | motor-motion-and-positioning | 23 | 19 | 59 | 75 | 9.46 | 2.009 | 0.000697 | 0.0011 | yes |  |
| methodsxtriz | welding-and-joining | 35 | 14 | 28 | 104 | 6.22 | 2.250 | 0.000784 | 0.00122 | yes |  |
| methodsxtriz | mechanical-design-and-prototyping | 23 | 22 | 77 | 75 | 12.34 | 1.783 | 0.00159 | 0.00234 | yes |  |
| methodsxtriz | database-and-web-systems | 24 | 10 | 40 | 45 | 3.85 | 2.600 | 0.00237 | 0.00342 | yes |  |
| methodsxtriz | embedded-machine-automation | 15 | 23 | 75 | 88 | 14.10 | 1.631 | 0.00468 | 0.00661 | yes |  |
| methodsxtriz | remote-and-mobile-control | 1 | 16 | 30 | 140 | 8.97 | 1.783 | 0.00477 | 0.00666 | yes |  |
| methodsxtriz | data-communications-and-telemetry | 28 | 11 | 55 | 42 | 4.94 | 2.229 | 0.00527 | 0.00729 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 11 | 14 | 87 | 39 | 7.25 | 1.931 | 0.0058 | 0.00795 | yes |  |
| methodsxtriz | survey-and-user-evaluation | 24 | 12 | 61 | 45 | 5.87 | 2.046 | 0.00742 | 0.00997 | yes |  |
| methodsxtriz | remote-and-mobile-control | 15 | 11 | 30 | 88 | 5.64 | 1.950 | 0.0136 | 0.0179 | yes |  |
| methodsxtriz | material-handling-machinery | 23 | 15 | 55 | 75 | 8.81 | 1.702 | 0.0168 | 0.022 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 6 | 10 | 87 | 28 | 5.21 | 1.921 | 0.0209 | 0.0271 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 24 | 14 | 87 | 45 | 8.37 | 1.674 | 0.0236 | 0.0299 | yes |  |
| methodsxtriz | motor-motion-and-positioning | 28 | 10 | 59 | 42 | 5.29 | 1.889 | 0.0265 | 0.0333 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 29 | 10 | 87 | 29 | 5.39 | 1.855 | 0.0271 | 0.0337 | yes |  |
| methodsxtriz | sensing-and-data-acquisition | 5 | 19 | 87 | 69 | 12.83 | 1.481 | 0.0322 | 0.0394 | yes |  |
| methodsxtriz | power-electronic-conversion | 15 | 13 | 42 | 88 | 7.90 | 1.646 | 0.0333 | 0.0403 | yes |  |
| methodsxtriz | motor-motion-and-positioning | 24 | 10 | 59 | 45 | 5.67 | 1.763 | 0.0419 | 0.0504 | no |  |
| methodsxtriz | application-and-interface-development | 1 | 12 | 26 | 140 | 7.78 | 1.543 | 0.0539 | 0.0642 | no |  |
| methodsxtriz | sensing-and-data-acquisition | 19 | 12 | 87 | 42 | 7.81 | 1.537 | 0.0671 | 0.0786 | no |  |
| methodsxtriz | embedded-machine-automation | 19 | 10 | 75 | 42 | 6.73 | 1.486 | 0.114 | 0.132 | no |  |
| methodsxtriz | material-handling-machinery | 15 | 14 | 55 | 88 | 10.34 | 1.354 | 0.125 | 0.142 | no |  |
| methodsxtriz | mechanical-design-and-prototyping | 5 | 15 | 77 | 69 | 11.35 | 1.321 | 0.135 | 0.152 | no |  |
| methodsxtriz | power-electronic-conversion | 1 | 16 | 42 | 140 | 12.56 | 1.273 | 0.15 | 0.167 | no |  |
| methodsxtriz | feedback-and-process-control | 15 | 13 | 52 | 88 | 9.78 | 1.330 | 0.153 | 0.169 | no |  |
| methodsxtriz | embedded-machine-automation | 24 | 10 | 75 | 45 | 7.21 | 1.387 | 0.163 | 0.179 | no |  |
| methodsxtriz | embedded-machine-automation | 5 | 14 | 75 | 69 | 11.06 | 1.266 | 0.191 | 0.207 | no |  |
| methodsxtriz | embedded-machine-automation | 1 | 26 | 75 | 140 | 22.44 | 1.159 | 0.199 | 0.214 | no |  |
| methodsxtriz | motor-motion-and-positioning | 5 | 11 | 59 | 69 | 8.70 | 1.265 | 0.234 | 0.251 | no |  |
| methodsxtriz | material-handling-machinery | 1 | 19 | 55 | 140 | 16.45 | 1.155 | 0.258 | 0.274 | no |  |
| methodsxtriz | sensing-and-data-acquisition | 15 | 18 | 87 | 88 | 16.36 | 1.100 | 0.358 | 0.374 | no |  |
| methodsxtriz | survey-and-user-evaluation | 5 | 10 | 61 | 69 | 8.99 | 1.112 | 0.41 | 0.425 | no |  |
| methodsxtriz | mechanical-design-and-prototyping | 1 | 23 | 77 | 140 | 23.03 | 0.999 | 0.553 | 0.565 | no |  |
| methodsxtriz | sensing-and-data-acquisition | 1 | 25 | 87 | 140 | 26.03 | 0.961 | 0.65 | 0.655 | no |  |
| methodsxtriz | motor-motion-and-positioning | 1 | 14 | 59 | 140 | 17.65 | 0.793 | 0.898 | 0.898 | no |  |
| topicsxmethods | industrial-equipment-production | MOULD | 38 | 56 | 46 | 5.50 | 6.904 | 3.29e-34 | 1.5e-32 | yes | yes |
| topicsxmethods | household-personal-products | MOULD | 25 | 28 | 46 | 2.75 | 9.084 | 1.03e-25 | 2.83e-24 | yes | yes |
| topicsxmethods | machine-tools-maintenance | machining-cutting-and-tooling | 18 | 24 | 25 | 1.28 | 14.040 | 4.55e-22 | 7.79e-21 | yes | yes |
| topicsxmethods | polymers-rubber-composites | polymer-processing | 15 | 23 | 16 | 0.79 | 19.076 | 1.12e-21 | 1.53e-20 | yes |  |
| topicsxmethods | polymers-rubber-composites | composite-material-fabrication | 16 | 23 | 20 | 0.98 | 16.278 | 5.73e-21 | 7.14e-20 | yes |  |
| topicsxmethods | concrete-masonry-materials | cementitious-material-processing | 12 | 13 | 15 | 0.42 | 28.800 | 2.94e-20 | 3.36e-19 | yes |  |
| topicsxmethods | electric-power-energy | power-electronic-conversion | 22 | 30 | 42 | 2.69 | 8.171 | 7.04e-20 | 6.89e-19 | yes | yes |
| topicsxmethods | welding-joining-fabrication | welding-and-joining | 15 | 17 | 28 | 1.02 | 14.748 | 6.99e-19 | 5.98e-18 | yes |  |
| topicsxmethods | electric-power-energy | energy-generation-and-storage | 14 | 30 | 16 | 1.03 | 13.650 | 7.16e-17 | 5.45e-16 | yes |  |
| topicsxmethods | industrial-automation-handling | material-handling-machinery | 20 | 26 | 55 | 3.06 | 6.545 | 1.05e-15 | 7.22e-15 | yes |  |
| topicsxmethods | academic-learning-administration | multimedia-and-elearning | 12 | 20 | 19 | 0.81 | 14.779 | 2.83e-14 | 1.69e-13 | yes |  |
| topicsxmethods | manufacturing-productivity-quality | process-improvement-and-work-study | 11 | 15 | 22 | 0.71 | 15.600 | 1.68e-13 | 9.57e-13 | yes |  |
| topicsxmethods | polymers-rubber-composites | mechanical-property-testing | 18 | 23 | 65 | 3.19 | 5.635 | 7.64e-13 | 3.61e-12 | yes |  |
| topicsxmethods | concrete-masonry-materials | mechanical-property-testing | 13 | 13 | 65 | 1.81 | 7.200 | 2.34e-12 | 1.07e-11 | yes |  |
| topicsxmethods | polymers-rubber-composites | material-characterization | 16 | 23 | 49 | 2.41 | 6.644 | 2.55e-12 | 1.13e-11 | yes |  |
| topicsxmethods | electronics-instrumentation | signals-and-instrumentation | 13 | 27 | 26 | 1.50 | 8.667 | 2.03e-11 | 7.72e-11 | yes |  |
| topicsxmethods | industrial-automation-handling | fluid-power-actuation | 13 | 26 | 27 | 1.50 | 8.667 | 2.03e-11 | 7.72e-11 | yes |  |
| topicsxmethods | engineering-technical-education | power-electronic-conversion | 22 | 70 | 42 | 6.28 | 3.502 | 1.61e-09 | 4.89e-09 | yes |  |
| topicsxmethods | academic-learning-administration | survey-and-user-evaluation | 14 | 20 | 61 | 2.61 | 5.370 | 2.08e-09 | 6.05e-09 | yes |  |
| topicsxmethods | electric-power-energy | feedback-and-process-control | 16 | 30 | 52 | 3.33 | 4.800 | 2.56e-09 | 7.15e-09 | yes |  |
| topicsxmethods | waste-recycling-valorization | material-characterization | 12 | 19 | 49 | 1.99 | 6.032 | 1.34e-08 | 3.49e-08 | yes |  |
| topicsxmethods | waste-recycling-valorization | mechanical-property-testing | 13 | 19 | 65 | 2.64 | 4.926 | 3.23e-08 | 7.77e-08 | yes |  |
| topicsxmethods | robotics-autonomous-systems | mechanical-design-and-prototyping | 14 | 20 | 77 | 3.29 | 4.255 | 6.2e-08 | 1.46e-07 | yes |  |
| topicsxmethods | academic-learning-administration | database-and-web-systems | 10 | 20 | 40 | 1.71 | 5.850 | 6.69e-07 | 1.48e-06 | yes |  |
| topicsxmethods | welding-joining-fabrication | material-characterization | 10 | 17 | 49 | 1.78 | 5.618 | 7.2e-07 | 1.56e-06 | yes |  |
| topicsxmethods | food-processing-service | material-handling-machinery | 11 | 20 | 55 | 2.35 | 4.680 | 1.66e-06 | 3.5e-06 | yes |  |
| topicsxmethods | robotics-autonomous-systems | feedback-and-process-control | 10 | 20 | 52 | 2.22 | 4.500 | 9.66e-06 | 1.92e-05 | yes |  |
| topicsxmethods | engineering-technical-education | signals-and-instrumentation | 13 | 70 | 26 | 3.89 | 3.343 | 1.39e-05 | 2.72e-05 | yes |  |
| topicsxmethods | electronics-instrumentation | power-electronic-conversion | 10 | 27 | 42 | 2.42 | 4.127 | 3.19e-05 | 6.06e-05 | yes |  |
| topicsxmethods | electronics-instrumentation | sensing-and-data-acquisition | 14 | 27 | 87 | 5.02 | 2.789 | 5.66e-05 | 0.000103 | yes |  |
| topicsxmethods | industrial-automation-handling | sensing-and-data-acquisition | 12 | 26 | 87 | 4.83 | 2.483 | 0.000843 | 0.0013 | yes |  |
| topicsxmethods | engineering-technical-education | motor-motion-and-positioning | 17 | 70 | 59 | 8.82 | 1.926 | 0.00252 | 0.00359 | yes |  |
| topicsxmethods | engineering-technical-education | sensing-and-data-acquisition | 21 | 70 | 87 | 13.01 | 1.614 | 0.00827 | 0.011 | yes | yes |
| topicsxmethods | engineering-technical-education | mechanical-design-and-prototyping | 18 | 70 | 77 | 11.52 | 1.563 | 0.0217 | 0.0278 | yes |  |
| topicsxmethods | engineering-technical-education | feedback-and-process-control | 13 | 70 | 52 | 7.78 | 1.671 | 0.0309 | 0.0381 | yes |  |
| topicsxmethods | engineering-technical-education | survey-and-user-evaluation | 10 | 70 | 61 | 9.12 | 1.096 | 0.43 | 0.443 | no |  |
| topicsxtriz | polymers-rubber-composites | 40 | 21 | 23 | 42 | 2.06 | 10.174 | 8.42e-23 | 1.92e-21 | yes |  |
| topicsxtriz | industrial-equipment-production | 26 | 36 | 56 | 64 | 7.66 | 4.701 | 2.55e-22 | 5e-21 | yes | yes |
| topicsxtriz | waste-recycling-valorization | 22 | 17 | 19 | 28 | 1.14 | 14.955 | 6.75e-22 | 1.03e-20 | yes |  |
| topicsxtriz | household-personal-products | 26 | 20 | 28 | 64 | 3.83 | 5.223 | 4e-13 | 2.19e-12 | yes | yes |
| topicsxtriz | polymers-rubber-composites | 35 | 21 | 23 | 104 | 5.11 | 4.109 | 5.93e-13 | 3.01e-12 | yes | yes |
| topicsxtriz | concrete-masonry-materials | 22 | 10 | 13 | 28 | 0.78 | 12.857 | 2.67e-11 | 9.62e-11 | yes |  |
| topicsxtriz | industrial-automation-handling | 29 | 13 | 26 | 29 | 1.61 | 8.069 | 6.5e-11 | 2.23e-10 | yes |  |
| topicsxtriz | industrial-equipment-production | 35 | 33 | 56 | 104 | 12.44 | 2.652 | 1.59e-10 | 5.31e-10 | yes | yes |
| topicsxtriz | waste-recycling-valorization | 40 | 12 | 19 | 42 | 1.71 | 7.038 | 1.79e-09 | 5.34e-09 | yes |  |
| topicsxtriz | electric-power-energy | 23 | 18 | 30 | 75 | 4.81 | 3.744 | 1.35e-08 | 3.49e-08 | yes |  |
| topicsxtriz | food-processing-service | 5 | 13 | 20 | 69 | 2.95 | 4.409 | 1.82e-07 | 4.23e-07 | yes |  |
| topicsxtriz | household-personal-products | 35 | 18 | 28 | 104 | 6.22 | 2.893 | 8.96e-07 | 1.92e-06 | yes |  |
| topicsxtriz | metals-surface-engineering | 35 | 11 | 16 | 104 | 3.56 | 3.094 | 6.61e-05 | 0.000119 | yes |  |
| topicsxtriz | robotics-autonomous-systems | 23 | 10 | 20 | 75 | 3.21 | 3.120 | 0.000304 | 0.000514 | yes |  |
| topicsxtriz | academic-learning-administration | 1 | 13 | 20 | 140 | 5.98 | 2.173 | 0.000971 | 0.00148 | yes |  |
| topicsxtriz | robotics-autonomous-systems | 15 | 10 | 20 | 88 | 3.76 | 2.659 | 0.00123 | 0.00185 | yes |  |
| topicsxtriz | engineering-technical-education | 19 | 14 | 70 | 42 | 6.28 | 2.229 | 0.00136 | 0.00203 | yes |  |
| topicsxtriz | engineering-technical-education | 1 | 32 | 70 | 140 | 20.94 | 1.528 | 0.00179 | 0.00262 | yes | yes |
| topicsxtriz | machine-tools-maintenance | 15 | 10 | 24 | 88 | 4.51 | 2.216 | 0.00664 | 0.009 | yes |  |
| topicsxtriz | engineering-technical-education | 24 | 11 | 70 | 45 | 6.73 | 1.634 | 0.0545 | 0.0644 | no |  |
| topicsxtriz | engineering-technical-education | 23 | 15 | 70 | 75 | 11.22 | 1.337 | 0.125 | 0.142 | no |  |
| topicsxtriz | engineering-technical-education | 15 | 17 | 70 | 88 | 13.16 | 1.292 | 0.135 | 0.152 | no |  |
| topicsxtriz | electronics-instrumentation | 1 | 10 | 27 | 140 | 8.08 | 1.238 | 0.264 | 0.278 | no |  |
| topicsxtriz | industrial-equipment-production | 1 | 16 | 56 | 140 | 16.75 | 0.955 | 0.646 | 0.655 | no |  |

137 pairs tested, 113 archetypes.
