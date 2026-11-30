# TRIZ Mapping Dictionary (40 Inventive Principles)

Canonical controlled vocabulary for the TRIZ dimension of Layer 2. Each thesis is mapped to
zero or more principles **only when the evidence clearly supports it**; otherwise leave unmapped
and note the uncertainty. Frontmatter stores principles by number as strings, e.g. `triz: ["1", "35"]`.

**Definitional source:** İ. Ekmekci & M. Nebati, "Triz Methodology and Applications,"
*Procedia Computer Science* 158 (2019) 303–315, DOI 10.1016/j.procs.2019.09.056.
TRIZ (Teoriya Resheniya Izobretatelskikh Zadatch — "Theory of Inventive Problem Solving"),
developed by G. S. Altshuller from analysis of >200,000 patents, resolves **contradictions**
rather than trading off. Its contradiction matrix pairs **39 engineering parameters** with these
**40 inventive principles**. Core paradigms: contradictions, ideality/perfection, functionality,
using resources.

## How to map a thesis to TRIZ (decision rule)

1. Identify the core engineering **contradiction / improvement** the thesis addresses
   (what got better, and what would normally get worse).
2. Match the thesis's concrete design move to a principle's *typical thesis signal* below.
3. Map a principle **only** when a specific design decision evidences it. Do not map by topic alone.
4. Record rationale + an evidence link (thesis section) on the thesis's evaluation page.
5. If unsure, leave it unmapped and add a review note. Prefer 1–3 well-justified principles over many weak ones.

## Format for adding a variant/observation
Under a principle, extend "Related theses" with `[[<id>]]` and note the specific design move.

---

## The 40 Inventive Principles

1. **Segmentation** — divide an object into independent parts; make it sectional/modular.
   *Signal:* modular hardware, separable subsystems, splitting a process into stages.
2. **Taking out (Extraction)** — separate an interfering part or single out the only needed part.
   *Signal:* isolating a noise source; extracting only the useful signal/component.
3. **Local quality** — make each part function in conditions best for it; non-uniform structure.
   *Signal:* zoned designs, different materials/settings per region.
4. **Asymmetry** — replace symmetrical form with asymmetrical (or increase asymmetry).
   *Signal:* asymmetric fixtures/nozzles/antenna geometry to improve performance.
5. **Merging (Consolidation)** — bring identical/adjacent operations or objects together.
   *Signal:* combining steps into one machine; parallel/batched operations.
6. **Universality** — make a part perform multiple functions; eliminate other parts.
   *Signal:* multi-purpose tool/jig; one device replacing several.
7. **Nested doll (Nesting)** — place one object inside another; telescoping.
   *Signal:* nested/retractable mechanisms; components housed within components.
8. **Anti-weight (Counterweight)** — compensate weight with lift/buoyancy or another force.
   *Signal:* counterbalanced arms; buoyancy/aerodynamic compensation.
9. **Preliminary anti-action** — pre-load an opposing action/stress before operation.
   *Signal:* pre-stressing, pre-tensioning, pre-compensation.
10. **Preliminary action** — perform a required change fully or partly in advance.
    *Signal:* pre-processing, pre-positioning, jigs prepared beforehand.
11. **Beforehand cushioning** — prepare emergency means to offset low reliability.
    *Signal:* backup systems, fail-safes, redundancy, alarms.
12. **Equipotentiality** — remove the need to raise/lower in a gravity field.
    *Signal:* conveyors/gravity-fed lines at one level; avoiding lifting.
13. **The other way round (Inversion)** — invert the action; make movable parts fixed and vice versa.
    *Signal:* fixing the workpiece and moving the tool (or the reverse); reversed process order.
14. **Spheroidality (Curvature)** — use curves/rollers/spirals instead of straight lines/flats.
    *Signal:* rollers/bearings introduced; curved paths replacing linear.
15. **Dynamics** — make characteristics adjustable/adaptive; allow parts to move relative to each other.
    *Signal:* adjustable/automatic control, adaptive parameters, articulated mechanisms.
16. **Partial or excessive actions** — if 100% is hard, do slightly less or slightly more.
    *Signal:* over/under-dosing then trimming; approximate-then-correct.
17. **Another dimension** — move into 2D/3D; use multi-layer/other side.
    *Signal:* multi-layer PCB/stacking; using the reverse side; 3D arrangement.
18. **Mechanical vibration** — oscillate/vibrate; use ultrasonic/resonance.
    *Signal:* vibratory feeders, ultrasonic cleaning/welding, resonant sensing.
19. **Periodic action** — replace continuous action with periodic/pulsed action.
    *Signal:* pulsed drive, duty-cycling, intermittent operation.
20. **Continuity of useful action** — work at full load continuously; remove idle time.
    *Signal:* eliminating idle strokes; continuous-flow processing.
21. **Skipping (Rushing through)** — conduct a harmful/hazardous step at high speed.
    *Signal:* fast pass to avoid heat damage; rapid traversal of a risky phase.
22. **Blessing in disguise** — turn a harmful factor into benefit; use waste/heat.
    *Signal:* waste heat/by-product reuse; recycling scrap into feedstock.
23. **Feedback** — introduce or improve feedback control.
    *Signal:* closed-loop control, sensors driving correction, PID.
24. **Intermediary** — use an intermediary carrier/process; temporarily merge with an easy-to-remove object.
    *Signal:* carrier fluids/fixtures; go-between modules/protocols.
25. **Self-service** — make an object serve/repair itself; use waste resources.
    *Signal:* self-cleaning, self-powering, automatic self-maintenance.
26. **Copying** — use cheap simple copies instead of fragile/expensive originals; optical copies.
    *Signal:* simulation/model instead of physical test; image-based measurement.
27. **Cheap short-living objects** — replace an expensive object with many cheap disposable ones.
    *Signal:* disposable sensors/parts; consumable low-cost replacements.
28. **Mechanics substitution** — replace a mechanical means with sensory/optical/electrical/magnetic fields.
    *Signal:* replacing mechanical linkage with electronic/optical/EM sensing or actuation.
29. **Pneumatics and hydraulics** — use gas/liquid parts instead of solid.
    *Signal:* pneumatic/hydraulic actuation; air/water cushions.
30. **Flexible shells and thin films** — use flexible membranes/thin films; isolate with them.
    *Signal:* membranes, coatings, thin-film sensors/barriers.
31. **Porous materials** — make an object porous or add porous elements.
    *Signal:* filters, foams, porous adsorbents/scaffolds.
32. **Color changes** — change color/transparency of an object or its surroundings.
    *Signal:* colorimetric indicators; optical contrast for inspection.
33. **Homogeneity** — make interacting objects of the same material (or matched properties).
    *Signal:* matching materials to reduce wear/reaction; compatible composites.
34. **Discarding and recovering** — discard/reuse spent parts; restore consumables in-process.
    *Signal:* dissolvable/consumed elements; in-line regeneration.
35. **Parameter changes** — change physical state, concentration, flexibility, temperature.
    *Signal:* changing temperature/humidity/concentration/phase to gain properties.
36. **Phase transitions** — exploit phenomena of phase change (volume, heat release/absorption).
    *Signal:* melting/solidifying, evaporation/condensation used functionally.
37. **Thermal expansion** — use (or use differing) thermal expansion of materials.
    *Signal:* bimetallic actuation; shrink/expansion fits.
38. **Strong oxidants (Enriched atmosphere)** — use enriched/oxygen/ozone or other reactive atmospheres.
    *Signal:* enriched-air combustion; ozone/plasma treatment.
39. **Inert atmosphere** — replace normal environment with an inert/vacuum one.
    *Signal:* inert-gas welding/shielding; vacuum processing.
40. **Composite materials** — replace uniform materials with composite (multiple) ones.
    *Signal:* fiber-reinforced composites; layered/hybrid material systems.

---

## Related theses (index by principle)

<!-- As theses are mapped, list them here, e.g.:
### 25 Self-service
- [[t1004]] — soil-moisture system auto-waters based on sensor feedback (also 23 Feedback)
-->

## Notes
- Engineering student theses most often evidence: 1 (Segmentation), 15 (Dynamics), 23 (Feedback),
  28 (Mechanics substitution), 35 (Parameter changes), 40 (Composite materials). Do not over-fit to these.
- Keep mappings conservative; a mapping without a clear contradiction/design move is noise.
