# Expert review of the AI-drafted validation: scores

Source: `paper/revision/expert_review_booklet_ann.pdf`, read by `ops/scripts/score_expert_review.py`. Per-item marks: `ops/validation/expert_review_marks.csv`.

## Part A: TRIZ (40 theses)

Expert decisions on the AI draft: adopt 24, revise 16, blank 0, both ticked 0.

Answers that differ from the draft after reading the marks (applicability or principle set): 19/40 = 48% (95% CI 33-63).

| Expert vs model | Result |
|---|---|
| TRIZ applicable: agreement | 31/40 = 78% (95% CI 62-88) |
| TRIZ applicable: Cohen kappa / Gwet AC1 | 0.08 / 0.71 |
| Expert yes / model yes | 32 / 37 |
| Both yes: at least one shared principle | 16/30 = 53% (95% CI 36-70) |
| Both yes: mean principle Jaccard | 0.28 |
| Principles, micro precision / recall / F1 (model vs expert) | 0.29 / 0.53 / 0.37 |

Expert confidence ticks: 1 = 4, 2 = 25, 3 = 11, blank = 0.

Marks needing a check:

- t1257: ticked Adopt but wrote principles [15] (draft [1, 15]); typed numbers used
- t1343: ticked Adopt but wrote principles [2] (draft [2, 32]); typed numbers used
- t1264: ticked Adopt but wrote principles [28] (draft [11, 28]); typed numbers used

## Part B: topic and method labels (167)

Expert decisions on the AI draft verdicts: adopt 153, revise 11, blank 1, both ticked 2.

| Model labels judged correct by the expert | Result |
|---|---|
| Topics | 49/53 = 92% (95% CI 82-97) |
| Methods | 104/114 = 91% (95% CI 85-95) |
| All | 153/167 = 92% (95% CI 86-95) |

Verdicts the expert changed:

- t1257 topic Engineering and Technical Education: draft correct -> expert incorrect
- t1264 method Material-Handling and Processing Machinery: draft correct -> expert incorrect
- t1455 method Material-Handling and Processing Machinery: draft correct -> expert incorrect
- t1256 method Process Improvement and Work Study: draft correct -> expert incorrect
- t1298 topic Engineering and Technical Education: draft correct -> expert incorrect
- t1543 method Feedback and Process Control: draft correct -> expert incorrect
- t1202 method Signals and Instrumentation: draft correct -> expert incorrect
- t1194 topic Machine Tools and Maintenance: draft correct -> expert incorrect
- t1356 method Feedback and Process Control: draft correct -> expert incorrect

Missing-label blocks (40): adopt 40, revise 0, blank 0.

- t1257: theme: topic 2

## Codebook audit (75 labels)

Expert decisions on the AI draft: adopt 17, revise 58, blank 0, both ticked 0.

- engineering-technical-education: draft reword definition/rules -> expert keep
- industrial-equipment-production: draft reword definition/rules -> expert keep
- electric-power-energy: draft reword definition/rules -> expert keep
- household-personal-products: draft reword definition/rules -> expert keep
- electronics-instrumentation: draft reword definition/rules -> expert keep
- industrial-automation-handling: draft reword definition/rules -> expert keep
- machine-tools-maintenance: draft reword definition/rules -> expert keep
- polymers-rubber-composites: draft reword definition/rules -> expert rename
- academic-learning-administration: draft reword definition/rules -> expert rename
- food-processing-service: draft reword definition/rules -> expert unclear
- robotics-autonomous-systems: draft reword definition/rules -> expert keep
- waste-recycling-valorization: draft reword definition/rules -> expert rename
- welding-joining-fabrication: draft rename -> expert keep
- packaging-containers-dispensing: draft reword definition/rules -> expert rename
- metals-surface-engineering: draft reword definition/rules -> expert rename
- manufacturing-productivity-quality: draft reword definition/rules -> expert rename
- communications-networks: draft reword definition/rules -> expert keep
- concrete-masonry-materials: draft reword definition/rules -> expert keep
- transport-transit-logistics: draft reword definition/rules -> expert rename
- automotive-vehicle-systems: draft reword definition/rules -> expert keep
- consumer-appliance-automation: draft reword definition/rules -> expert merge
- enterprise-service-information: draft reword definition/rules -> expert keep
- healthcare-rehabilitation: draft reword definition/rules -> expert merge
- structural-building-engineering: draft reword definition/rules -> expert keep
- assistive-accessible-products: draft reword definition/rules -> expert rename
- safety-security-surveillance: draft reword definition/rules -> expert keep
- building-utility-monitoring: draft reword definition/rules -> expert split
- sensing-and-data-acquisition: draft reword definition/rules -> expert keep
- mechanical-design-and-prototyping: draft reword definition/rules -> expert keep
- embedded-machine-automation: draft reword definition/rules -> expert keep
- mechanical-property-testing: draft reword definition/rules -> expert keep
- survey-and-user-evaluation: draft reword definition/rules -> expert keep
- motor-motion-and-positioning: draft reword definition/rules -> expert rename
- material-handling-machinery: draft reword definition/rules -> expert rename
- data-communications-and-telemetry: draft reword definition/rules -> expert merge
- feedback-and-process-control: draft reword definition/rules -> expert keep
- material-characterization: draft reword definition/rules -> expert merge
- plastic-flow-simulation: draft reword definition/rules -> expert rename
- injection-mold-design: draft reword definition/rules -> expert keep
- injection-mold-fabrication: draft reword definition/rules -> expert keep
- injection-molding-trials: draft reword definition/rules -> expert keep
- power-electronic-conversion: draft reword definition/rules -> expert keep
- database-and-web-systems: draft reword definition/rules -> expert keep
- remote-and-mobile-control: draft reword definition/rules -> expert keep
- fluid-power-actuation: draft reword definition/rules -> expert rename
- signals-and-instrumentation: draft reword definition/rules -> expert keep
- application-and-interface-development: draft reword definition/rules -> expert rename
- machining-cutting-and-tooling: draft keep -> expert split
- authentication-and-access-control: draft reword definition/rules -> expert rename
- maintenance-reliability-and-quality: draft reword definition/rules -> expert keep
- process-improvement-and-work-study: draft reword definition/rules -> expert unclear
- composite-material-fabrication: draft reword definition/rules -> expert keep
- thermal-processing-and-cooling: draft reword definition/rules -> expert keep
- experimental-and-statistical-analysis: draft reword definition/rules -> expert keep
- environmental-and-fluid-processing: draft reword definition/rules -> expert keep
- computer-vision-and-imaging: draft reword definition/rules -> expert keep

Final decisions: keep 51, rename 15, merge 4, unclear 2, split 2, reword 1

Proposed missing labels: Additive Manufacturing: adopt (Adopt), Nondestructive Testing: revise (Reject), Surface Treatment and Coating Processes: revise (Reject), Automatic Identification and Tracking: revise (Reject)

## Overall

All 326 decision points: adopt 235, revise 88, blank 1, both 2. Revision rate 88/326 = 27% (95% CI 22-32).

## All typed entries

- A t1257: numbers): 15
- A t1376: numbers): 5
- A t1378: numbers): 30
- A t1329: numbers): 34
- A t1343: numbers): 2
- A t1126: numbers): 5
- A t1264: numbers): 28
- A t1455: numbers): 1
- A t1265: numbers): 5 25
- A t1300: numbers): 40
- A t1298: numbers): 5
- A t1333: numbers): 28
- A t1354: numbers): 6
- A t1307: numbers): 33
- A t1543: numbers): 28 25
- A t1161: numbers): 25
- A t1393: numbers): 1
- A t1500: numbers): 24
- A t1202: numbers): 24
- A t1194: numbers): 10
- A t1356: numbers): 33 31
- A t1544: numbers): 5
- BM t1257: theme: topic 2
- C polymers-rubber-composites: below polymer, rubber, and composite materials
- C academic-learning-administration: below Academia and Administration
