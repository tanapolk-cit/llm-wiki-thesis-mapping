# Method codebook

Method = the technique, technology or engineering approach a thesis uses (how it is done).
Assign a label only if its definition and include criteria are met and no exclude criterion applies.
Format (parsed by scripts): one `## <slug>` block per label with the five fields below.

## plastic-flow-simulation
- label: Plastic Flow Simulation
- definition: Computational simulation of molten-polymer filling, flow, cooling, or deformation in injection molds.
- include: Use for plastic-flow CAE, molten-flow simulation, and simulation-guided assessment of injection behavior.
- exclude: Exclude general mold CAD, mold fabrication, and physical injection trials; use the corresponding mold-engineering or injection-trial labels.
- examples: t1210, t1323

## injection-mold-design
- label: Injection Mold Design
- definition: Computer-aided engineering and configuration of injection molds, including plate, runner, slide-core, and split-mold arrangements.
- include: Use when mold geometry, product-to-mold development, plate configuration, runners, or side cores are designed.
- exclude: Exclude flow simulation, mold machining, and molding experiments.
- examples: t1212, t1517

## injection-mold-fabrication
- label: Injection Mold Fabrication
- definition: Manufacturing, machining, assembling, or finishing injection molds and their components.
- include: Use for CNC mold machining, toolpath generation, mold construction, and combined mold fabrication and shop testing.
- exclude: Exclude design-only mold work and injection parameter experiments.
- examples: t1346, t1523

## injection-molding-trials
- label: Injection Molding Trials
- definition: Physical injection-molding experiments used to test, tune, validate, or optimize processing parameters and mold configurations.
- include: Use for parameter variation, trial molding, optimization, validation, overmolding, and comparisons among molding configurations.
- exclude: Exclude purely simulated plastic flow and fabrication without molding trials.
- examples: t1259, t1540

## sheet-metal-die-engineering
- label: Sheet-Metal Die Engineering
- definition: Design, simulation, fabrication, and trial of dies and strip layouts for sheet-metal stamping and forming.
- include: Use for progressive or compound dies, forming simulation, strip-layout engineering, die machining, and staged stamping trials.
- exclude: Exclude injection molds and general machining fixtures.
- examples: t1236, t1514

## machining-cutting-and-tooling
- label: Machining, Cutting, and Tooling
- definition: Material-removal processes and the design or testing of cutters, machine tools, fixtures, and toolpaths outside mold-specific work.
- include: Use for CNC machining, turning, drilling, scraping, abrasive or waterjet cutting, G-code workflows, workholding, and machining-performance tests.
- exclude: Exclude injection-mold machining, sheet-metal dies, welding, and additive manufacturing.
- examples: t1136, t1498

## welding-and-joining
- label: Welding and Joining Processes
- definition: Thermal, electrical, frictional, adhesive, or fusion processes used to join materials.
- include: Use for arc, TIG, laser, spot, friction, brazing, hardfacing, adhesive bonding, heat sealing, and welding-parameter variation.
- exclude: Exclude tests whose main purpose is weld inspection or material characterization.
- examples: t1009, t1208

## polymer-processing
- label: Polymer Processing
- definition: Compounding, blending, extrusion, compression molding, vulcanization, and related shaping of polymers or rubbers.
- include: Use for two-roll mixing, blown-film or filament extrusion, compression molding, foaming, reactive blending, and rubber processing.
- exclude: Exclude injection-mold engineering and tests focused primarily on final material properties.
- examples: t1196, t1530

## composite-material-fabrication
- label: Composite Material Fabrication
- definition: Preparation and consolidation of fiber-, particle-, resin-, or waste-filled composite materials.
- include: Use for reinforcement selection, hand lay-up, hot pressing, composite wrapping, fiberboard production, and composite formulation.
- exclude: Exclude cementitious mixtures, polymer modification without composite fabrication, and property testing alone.
- examples: t1398, t1504

## cementitious-material-processing
- label: Cementitious Material Processing
- definition: Mixture design, activation, casting, curing, and reinforcement of concrete, mortar, geopolymer, brick, or cement-based products.
- include: Use for cement replacement, geopolymer synthesis, mix proportioning, curing variation, casting, and concrete reinforcement methods.
- exclude: Exclude soil stabilization when geotechnical performance is central, and generic strength tests without mixture development.
- examples: t1133, t1492

## geotechnical-testing
- label: Geotechnical Testing and Stabilization
- definition: Laboratory or field methods for characterizing and improving soils, aggregates, and ground-related materials.
- include: Use for soil mixing, permeability, bearing ratio, direct shear, compression, index properties, and bender-element testing.
- exclude: Exclude ordinary concrete testing and structural member analysis.
- examples: t1008, t1223

## mechanical-property-testing
- label: Mechanical Property Testing
- definition: Experimental measurement of strength, stiffness, hardness, impact resistance, dimensional performance, or other mechanical properties.
- include: Use for tensile, compressive, shear, flexural, impact, load, drop, hardness, and repeated functional performance tests.
- exclude: Exclude corrosion or weathering tests, metallographic examination, and geotechnical-specific tests.
- examples: t1152, t1422

## surface-and-degradation-testing
- label: Surface and Degradation Testing
- definition: Evaluation of corrosion, erosion, wear, weathering, adhesion, roughness, coatings, and environmentally induced deterioration.
- include: Use for corrosion-rate measurement, abrasive or particle erosion, aging, immersion, coating adhesion, surface roughness, and exposure testing.
- exclude: Exclude bulk mechanical-property tests and microstructural analysis without a degradation focus.
- examples: t1018, t1457

## material-characterization
- label: Material and Chemical Characterization
- definition: Physical, chemical, thermal, rheological, microscopic, and spectroscopic characterization of materials.
- include: Use for rheometry, microscopy, spectroscopy, calorimetry, thermogravimetry, density, conductivity, water uptake, and microstructure examination.
- exclude: Exclude routine sensor measurements used for machine control and standalone strength testing.
- examples: t1199, t1520

## engineering-modeling-and-simulation
- label: Engineering Modeling and Simulation
- definition: Computer-based structural, mechanical, thermal, fluid, electromagnetic, or motion analysis outside specialized plastic-flow and antenna work.
- include: Use for finite-element analysis, structural computer models, static or seismic analysis, thermal-fluid simulation, and simulation validation.
- exclude: Exclude plastic-flow simulation, sheet-forming simulation, RF antenna simulation, and discrete-event business-process simulation.
- examples: t1173, t1484

## mechanical-design-and-prototyping
- label: Mechanical Design and Prototyping
- definition: CAD-led design, construction, and evaluation of mechanical products, mechanisms, fixtures, and physical prototypes.
- include: Use for mechanical drafting, component design, ergonomic products, adjustable mechanisms, prototype fabrication, and three-dimensional printing.
- exclude: Exclude specialized molds, dies, conveyors, fluid-power systems, and control-system implementation.
- examples: t1253, t1420

## material-handling-machinery
- label: Material-Handling and Processing Machinery
- definition: Mechanical equipment that feeds, conveys, sorts, cuts, mixes, cleans, packages, or otherwise processes physical items.
- include: Use for conveyors, rollers, feeders, dispensers, agricultural or food-processing machines, and integrated mechanical processing lines.
- exclude: Exclude studies centered on motor-control algorithms, robotic manipulation, or pneumatic actuation itself.
- examples: t1024, t1379

## fluid-power-actuation
- label: Pneumatic and Hydraulic Actuation
- definition: Use of pressurized air, vacuum, or hydraulic power to actuate, grip, divert, press, or transmit motion.
- include: Use for pneumatic cylinders, valves, vacuum handling, hydraulic drives, pneumatic sorting, and pressure-powered mechanisms.
- exclude: Exclude electrically driven motion and fluid-treatment processes.
- examples: t1364, t1382

## motor-motion-and-positioning
- label: Motor Motion and Positioning
- definition: Electric-motor drive arrangements and open-loop positioning mechanisms for linear, rotary, or multi-axis motion.
- include: Use for DC, servo, and stepper drives; ball-screw positioning; belt or geared drives; and XY or XYZ motion.
- exclude: Exclude closed-loop PID studies, general microcontroller sequencing, and complete robotic systems.
- examples: t1000, t1419

## embedded-machine-automation
- label: Embedded Machine Automation
- definition: Microcontroller-based sequencing, switching, timing, and coordination of machines or appliances.
- include: Use for embedded programming, relay or load switching, timed cycles, machine sequencing, and automatic control where feedback theory is not central.
- exclude: Exclude dedicated motor-positioning, PLC systems, sensor measurement, and closed-loop feedback-control studies.
- examples: t1037, t1447

## feedback-and-process-control
- label: Feedback and Process Control
- definition: Closed-loop regulation of position, speed, voltage, temperature, moisture, level, conductivity, or other process variables.
- include: Use for PID, PI, PD, encoder feedback, threshold feedback, tracking control, and controller-gain comparisons.
- exclude: Exclude open-loop sequencing, basic PWM generation, and sensing without a control loop.
- examples: t1193, t1306

## plc-and-ladder-control
- label: PLC and Ladder Control
- definition: Industrial automation implemented with programmable logic controllers, ladder logic, timers, and PLC-connected supervisory interfaces.
- include: Use for PLC sequencing, ladder programming, PLC-based PID, industrial I/O, and PLC-to-computer communication.
- exclude: Exclude microcontroller firmware and computer-only supervisory software.
- examples: t1047, t1231

## sensing-and-data-acquisition
- label: Sensing and Data Acquisition
- definition: Acquisition, calibration, conditioning, logging, or display of measurements from physical sensors and instruments.
- include: Use for load cells, thermocouples, optical, ultrasonic, inertial, electrical, environmental, flow, position, and proximity sensing.
- exclude: Exclude computer vision, RF identification, communications-focused telemetry, and feedback control where regulation is primary.
- examples: t1013, t1449

## power-electronic-conversion
- label: Power-Electronic Conversion
- definition: Electronic conversion, switching, regulation, inversion, rectification, or controlled delivery of electrical power.
- include: Use for buck, boost, bridge, resonant, flyback, inverter, PWM switching, gate driving, transformer, and protection circuits.
- exclude: Exclude energy harvesting, battery-system evaluation, and low-power signal conditioning.
- examples: t1260, t1390

## energy-generation-and-storage
- label: Energy Generation and Storage
- definition: Generation, harvesting, charging, storage, recovery, and system-level evaluation of electrical energy.
- include: Use for renewable generators, piezoelectric harvesting, battery charging, charge-discharge cycling, photovoltaic storage, and energy recovery.
- exclude: Exclude converter-topology studies whose main contribution is power-electronic circuit design.
- examples: t1157, t1472

## signals-and-instrumentation
- label: Signals and Instrumentation
- definition: Generation, conditioning, measurement, conversion, visualization, and laboratory testing of electrical or electronic signals.
- include: Use for amplifiers, filters, waveform generators, oscilloscopes, virtual instrumentation, signal logging, and circuit trainer systems.
- exclude: Exclude power conversion, RF antenna systems, communications links, and sensors embedded in feedback control.
- examples: t1150, t1175

## data-communications-and-telemetry
- label: Data Communications and Telemetry
- definition: Wired, wireless, cellular, serial, network, or server-mediated transmission of commands, measurements, audio, or video.
- include: Use for Bluetooth, Wi-Fi, mesh, cellular, Ethernet, serial, client-server networking, telemetry, streaming, and transmission-range testing.
- exclude: Exclude antenna design, database applications, and remote-control interfaces when interface development is the main contribution.
- examples: t1030, t1368

## remote-and-mobile-control
- label: Remote and Mobile Control
- definition: Control or monitoring of devices through mobile applications, web interfaces, tablets, wireless handsets, or remote operator stations.
- include: Use for smartphone control, web-based remote control, tablet interfaces, wireless teleoperation, and remote status feedback.
- exclude: Exclude communications-link experiments without an operator-control function and standalone mobile information applications.
- examples: t1004, t1358

## database-and-web-systems
- label: Database and Web Systems
- definition: Design and development of database-backed websites, web applications, information systems, and server-side services.
- include: Use for relational modeling, CRUD systems, content management, API-backed web applications, synchronization, reporting, and information retrieval.
- exclude: Exclude access-control mechanisms as the central method, instructional courseware, and device-control interfaces.
- examples: t1051, t1452

## authentication-and-access-control
- label: Authentication and Access Control
- definition: Methods for identifying users or devices and assigning permissions, roles, or protected functions.
- include: Use for role-based access, passwords, fingerprints, cards, identity verification, and directory-based authentication.
- exclude: Exclude general database or website development where access control is incidental.
- examples: t1170, t1288

## application-and-interface-development
- label: Application and Interface Development
- definition: Development of mobile, desktop, graphical, game, or interactive applications not primarily classified as database systems or learning courseware.
- include: Use for native mobile apps, desktop applications, graphical interfaces, visualization, scripting, and application-level integration.
- exclude: Exclude database-centered web systems, remote device control, and instructional multimedia.
- examples: t1044, t1340

## multimedia-and-elearning
- label: Multimedia and E-Learning
- definition: Design and delivery of digital lessons, learning-management functions, interactive courseware, simulations, and educational assessments.
- include: Use for multimedia authoring, web instruction, animated lessons, virtual classrooms, quizzes, and mastery-based lesson sequencing.
- exclude: Exclude general-purpose web applications and surveys not tied to learning outcomes.
- examples: t1040, t1431

## survey-and-user-evaluation
- label: Survey and User Evaluation
- definition: Questionnaire, interview, satisfaction, usability, expert-review, and pretest-posttest methods used to evaluate users or stakeholders.
- include: Use for sampling, questionnaire reliability, learner or user satisfaction, expert evaluation, and before-after assessment of participants.
- exclude: Exclude engineering performance tests and statistical modeling without human-response data.
- examples: t1209, t1451

## experimental-and-statistical-analysis
- label: Experimental and Statistical Analysis
- definition: Formal experimental design, optimization, hypothesis testing, regression, distribution fitting, and quantitative comparison across treatments.
- include: Use for factorial designs, parameter optimization, t-tests, chi-square tests, regression, sensitivity analysis, and statistical validation.
- exclude: Exclude routine descriptive survey reporting and iterative engineering trials without an explicit analytical design.
- examples: t1173, t1363

## process-improvement-and-work-study
- label: Process Improvement and Work Study
- definition: Systematic analysis and redesign of production, service, logistics, or project workflows to reduce waste, time, cost, or congestion.
- include: Use for ECRS, lean tools, value-stream mapping, flow charts, time study, activity charts, layout redesign, scheduling, queueing, and feasibility analysis.
- exclude: Exclude equipment control, maintenance planning, and product-performance experiments.
- examples: t1023, t1421

## maintenance-reliability-and-quality
- label: Maintenance, Reliability, and Quality
- definition: Inspection, repair, reliability analysis, maintenance planning, and conformance or quality-control methods for equipment and products.
- include: Use for condition inspection, component replacement, corrective maintenance, reliability models, failure prioritization, checklists, and pre-delivery inspection.
- exclude: Exclude process-improvement studies and material-property tests performed on newly developed specimens.
- examples: t1015, t1508

## computer-vision-and-imaging
- label: Computer Vision and Imaging
- definition: Camera- or image-based detection, localization, tracking, recognition, comparison, or visual enhancement.
- include: Use for motion detection, barcode processing, skeletal tracking, color following, reference-image inspection, webcam processing, and text magnification.
- exclude: Exclude simple optical sensors, video transmission without image analysis, and graphical visualization.
- examples: t1038, t1372

## rf-antennas-and-electromagnetics
- label: RF, Antennas, and Electromagnetics
- definition: Design, simulation, fabrication, and measurement of antennas, resonators, radio-frequency circuits, and electromagnetic structures.
- include: Use for monopoles, patch antennas, RF filters, resonators, network-analyzer tests, radiation patterns, and electromagnetic propulsion or coupling.
- exclude: Exclude ordinary wireless networking, RFID application logic, and switch-mode power conversion.
- examples: t1001, t1537

## environmental-and-fluid-processing
- label: Environmental and Fluid Processing
- definition: Treatment, separation, filtration, aeration, dosing, and quality assessment of water, air, wastes, or process fluids.
- include: Use for wastewater reactors, filtration, oxidation, grease separation, nutrient dosing, humidification, water-quality analysis, and flow-process experiments.
- exclude: Exclude fluid-power actuation, corrosion testing, and environmental sensing without a treatment process.
- examples: t1292, t1522

## thermal-processing-and-cooling
- label: Thermal Processing and Cooling
- definition: Engineering use of heating, drying, cooling, curing, roasting, quenching, or temperature-controlled processing.
- include: Use for microwave or infrared drying, forced convection, induction heating, cooling comparisons, thermal curing, and controlled-temperature trials.
- exclude: Exclude thermal material characterization, welding, and temperature feedback studies whose main contribution is controller design.
- examples: t1123, t1484
