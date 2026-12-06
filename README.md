# AR4 Digital Twin — Project Report

## 1. Project Overview

The objective of this project was to develop an AR4 robotic digital
twin using engineering source documents, Pydantic AI, FreeCAD,
Newton physics simulation and reinforcement learning.

The digital twin was implemented and passed Newton functional
validation. Both trained policies passed interface validation.
However, CAD synchronization remains incomplete, and successful
end-to-end pick-and-place behavior was not achieved.

[Original Project Instructions](Project_Instructions_README.md)

## 2. Repository Structure

| Folder | Purpose and project contribution |
|---|---|
| agent/ | Engineering agent, document extraction, CAD generation and verification scripts |
| cad/ | Parametric FreeCAD components, robot assembly and STL exports |
| docker/ | Containerized development environment |
| docs/ | Course reference documentation |
| kdb/ | Engineering knowledge database, extracted quantities and source provenance |
| planning/ | PDDL pick-and-place task definitions |
| results/ | Practice evaluation results |
| skills/ | Trained TorchScript pick and place policies |
| src/ | Course-provided validation tools |
| starter/ | Course starter implementation |
| tests/ | Automated software tests |
| training/ | Simulation environments, PPO training, policy export and evaluation |
| twin/ | Newton digital twin implementation |

### README Files

- [Project_Instructions_README.md](Project_Instructions_README.md): Original assignment, preserved without modification.
- [agent/README.md](agent/README.md): Engineering agent documentation.
- [cad/README.md](cad/README.md): CAD documentation.
- [starter/README.md](starter/README.md): Starter implementation documentation.

### Development Environment

Development was performed using Windows, WSL Ubuntu, VS Code,
Docker and GitHub. GPU training was performed in Google Colab
using a Tesla T4 GPU.

## 3. Engineering Agent and Knowledge Database

A Pydantic AI agent was developed to extract engineering
quantities from manufacturer manuals, motor datasheets,
spreadsheets and firmware sources.

The knowledge database includes:

- Joint limits and velocity limits.
- Denavit-Hartenberg (DH) kinematic parameters.
- Motor specifications and transmission ratios.
- Joint effort limits.
- Material properties.
- Gripper dimensions, stroke, force and speed.

The agent uses MCP to support parametric FreeCAD construction.
Extraction, source grounding and derived engineering quantities
were implemented and tested.

Validation results:

- Agent automated tests: 181 passed, 1 warning.
- okf-validate: 0 errors, 5 warnings.
- okf-ground: 0 errors, 0 warnings.

These grounding checks were performed locally with the
engineering source documents available.

## 4. FreeCAD and Newton Digital Twin

### FreeCAD Modeling

The following components were constructed using simplified
parametric FreeCAD geometry:

- Robot base.
- Links 1 through 6.
- Gripper housing and two movable jaws.
- Complete robot assembly with joint definitions.

Engineering quantities from the knowledge database were used
to drive supported CAD dimensions through spreadsheet
parameters and expressions.

Testing included geometry validity, representative dimensional
changes, mechanical clearance and joint movement.

The native FreeCAD models and STL exports are stored in cad/.

The assembly was successfully processed using twin-guisave.

Nine unresolved twin-sync findings remain in Links 2 and 6.
Some dimensional constraints are not fully connected to
source-grounded knowledge database quantities.

### Newton Simulation

The Newton digital twin was constructed using the exported
CAD meshes and engineering parameters from the knowledge
database.

The model contains:

- 10 rigid bodies.
- 10 joints, including fixed joints.
- Six revolute arm degrees of freedom.
- Two prismatic gripper degrees of freedom.

Testing included kinematics, gravity, joint limits,
gripper movement and physical grasping.

The twin-check validation passed with zero findings.

The simulated robot mass is approximately 5.02 kg compared
with the manufacturer specification of 12.25 kg. The difference
reflects simplified geometry and incomplete representation
of internal components.

### Physical Manipulation Test

A scripted physical pick test was completed successfully.

The robot approached, grasped and lifted a 25 mm cube.

- Maximum cube center height: approximately 90 mm.
- Final cube center height: approximately 82 mm.
- Continuous holding duration: approximately 1.52 seconds.

This demonstrated physical grasping capability in the tested
configuration, but did not demonstrate a learned pick policy
or successful placement.

## 5. Reinforcement Learning

### Task Planning and Training Environment

The pick-and-place task was defined using PDDL.

Separate pick and place reinforcement learning environments
were implemented using Newton and PPO.

The training pipeline includes:

- Randomized object and robot reset configurations.
- A 37-element observation vector.
- A seven-element action vector.
- Reward functions and geometric success predicates.
- Parallel simulation environments.
- Policy checkpoint saving and TorchScript export.

### Pick Training

Initial pick training was stopped after approximately
250 iterations because successful grasping was not achieved.

Reward shaping was introduced and additional training was
attempted. A simplified near-cube curriculum was subsequently
implemented to improve grasp learning.

The final curriculum training run used:

- 1,024 parallel environments.
- One training seed.
- 100 training iterations.
- Approximately 2.46 million training transitions.
- Approximately 32 minutes of GPU training.

Two checkpoints were screened using 128 practice episodes.

| Checkpoint | Successful picks | Success rate |
|---|---:|---:|
| model_50.pt | 3/128 | 2.34% |
| model_99.pt | 2/128 | 1.56% |

The model_50 checkpoint was selected provisionally.

### Place Training

A separate place environment was implemented using prepared
grasp configurations and a placement reward function.

The final place training run used:

- 1,024 parallel environments.
- One training seed.
- 100 training iterations.
- Approximately 2.46 million training transitions.
- Approximately 31 minutes of GPU training.

Two checkpoints were screened using 128 practice episodes.

| Checkpoint | Reported successful placements | Reported success rate |
|---|---:|---:|
| model_50.pt | 0/128 | 0.00% |
| model_99.pt | 28/128 | 21.88% |

The model_99 checkpoint was selected.

The placement velocity predicate was subsequently found to
use angular rather than linear velocity. This was corrected
before the final combined evaluation, but the place policy
was not retrained.

The preliminary standalone placement results therefore
do not establish performance under the corrected predicate.

The preliminary checkpoint screening also used approximate
success detection rather than an independent evaluation judge.

### Policy Export

Both selected policies were exported as TorchScript files:

- [skills/pick.pt](skills/pick.pt)
- [skills/place.pt](skills/place.pt)

Both policies passed check_skill interface validation,
including observation and action dimensions and finite outputs.

Interface validation does not establish successful manipulation.

## 6. Testing and Final Results

| Test | Result |
|---|---|
| Engineering agent automated tests | 181 passed, 1 warning |
| okf-validate | PASS - 0 errors, 5 warnings |
| okf-ground | PASS - 0 errors, 0 warnings |
| CAD geometry and parametric tests | Representative tests completed; exceptions remain |
| CAD assembly construction | Completed |
| twin-guisave | Completed |
| twin-sync | FAIL - 9 findings |
| twin-check | PASS - 0 findings |
| DH kinematics validation | PASS |
| Newton gravity and gripper tests | PASS |
| Scripted physical pick | PASS |
| CPU PPO smoke tests | PASS |
| GPU PPO smoke tests | PASS |
| Pick policy check_skill | PASS |
| Place policy check_skill | PASS |
| Eight-episode combined smoke test | Completed; no successful picks |
| 512-episode combined practice evaluation | Completed; 0% combined success |

### CAD Synchronization Findings

The nine unresolved findings are:

| Component | Unresolved dimensions |
|---|---|
| Link 2 | Width, half-width and plate thickness |
| Link 6 | Hub radius, bore radius, hub length, flange width, flange thickness and bore depth |

These findings were documented and deferred rather than
resolved using unsupported engineering source values.

The unresolved twin-sync findings prevent the project from
satisfying the mandatory course validation requirements.

### Combined Pick-and-Place Evaluation

A local practice executor was implemented to run the pick
policy followed by the place policy without resetting the
physical state between skills.

The final evaluation used 512 episodes and practice seed 30000.

| Metric | Result |
|---|---:|
| Total episodes | 512 |
| Successful picks | 5 |
| Successful placements | 0 |
| Pick success rate | 0.98% |
| Combined success rate | 0.00% |
| Pick timeouts | 507 |
| Place timeouts | 5 |
| Invalid simulation states | 0 |
| Lost cubes | 0 |
| Unfinished episodes | 0 |

The simulation completed all episodes without detected
invalid states or lost cubes. However, the learned policies
did not achieve successful end-to-end manipulation.

Results:

- [512-episode evaluation](results/chain_evaluation_512.json)
- [Eight-episode smoke test](results/chain_smoke.json)

These are local practice results, not official course
grading results.

## 7. Shortcuts and Simplifications

The following shortcuts and simplifications were taken
during project execution.

### Engineering Knowledge Database

- Limited engineering extraction to selected quantities needed
  for functional simulation.
- Used OCR-assisted extraction for selected motor datasheets.
- Used representative aluminum and PETG material properties.
- Used inferred transmission configurations where complete
  engineering specifications were unavailable.
- Used idealized actuator torque, gripper force and speed
  calculations.
- Did not fully verify the J4 external transmission ratio.
- Did not fully verify gripper gear engagement and guide
  retention across the estimated jaw stroke.
- Retained original and annotated third-party source documents
  locally because redistribution permissions were not confirmed.
- Retained some intermediate extraction records locally.

### FreeCAD Modeling

- Used simplified parametric geometry rather than detailed
  manufacturing-ready components.
- Used provisional structural dimensions where manufacturer
  dimensions were unavailable.
- Simplified motor housings, bearing interfaces and gripper
  components.
- Omitted detailed fasteners, threads, wiring, internal
  transmissions and cosmetic features.
- Used deterministic geometry revisions and consolidated
  CAD construction scripts.
- Performed representative rather than exhaustive parametric
  and collision testing.
- Retained some unsuccessful parametric test cases.
- Used a simplified filled collision mesh for the gripper
  housing where required.
- Deferred nine unresolved CAD synchronization findings.

### Newton Physics Simulation

- Used simplified component mass and inertia distributions.
- Did not fully represent motor, gearbox, bearing and
  electronic component masses.
- Used solid PETG density without accounting for printed
  infill.
- Used idealized joint actuation and contact behavior.
- Disabled robot self-collision during reinforcement learning.
- Performed representative rather than exhaustive dynamic tests.

### Reinforcement Learning

- Used 1,024 parallel environments instead of the larger
  recommended training configuration.
- Shortened the final training runs to 100 iterations per skill.
- Used single-seed training.
- Used a limited near-cube pick curriculum.
- Used approximate grasp alignment and reward functions.
- Used limited discrete place reset configurations.
- Used artificially prepared grasp states for place training.
- Compared only a limited number of policy checkpoints.
- Corrected the placement velocity predicate after training
  without retraining the policy.
- Deferred additional training despite low success rates.

### Evaluation

- Used approximate geometric success predicates.
- Used simplified preliminary checkpoint screening.
- Selected the place checkpoint using standalone performance
  rather than combined pick-and-place performance.
- Used a single final practice evaluation seed.
- Used a local practice executor without an independent
  state-log judge.

## 8. Incomplete or Not Implemented Functionality

The following functionality remains incomplete, was not
implemented, or did not meet the project requirements:

- Complete engineering source coverage.
- Fully source-grounded CAD dimensions.
- Complete CAD-to-kDB synchronization.
- Independent source grounding from the submitted repository
  without the locally retained documents.
- Complete mechanical geometry and mass representation.
- Complete internal gripper transmission modeling.
- Exhaustive parametric, collision and dynamic testing.
- Independent scripted physical placement testing.
- Full progressive pick training curriculum.
- Multi-seed PPO training and convergence testing.
- Place training using actual successful pick handover states.
- Place retraining after correction of the velocity predicate.
- Comprehensive combined policy checkpoint optimization.
- Exact course evaluation predicates and explicit initial
  precondition verification.
- Independent state-log evaluation judge.
- Reliable learned picking and placement.
- Successful end-to-end pick-and-place behavior.

The official course grading evaluation was not performed.

Some mechanical detail and exhaustive testing items are
engineering fidelity limitations rather than separate
mandatory course requirements.

## 9. Future Work

| Limitation | Required future work |
|---|---|
| Incomplete engineering data | Obtain additional manufacturer specifications and verify inferred parameters. |
| CAD synchronization failure | Ground the remaining dimensions in Links 2 and 6 and repeat twin-sync until all findings are resolved. |
| Mechanical model accuracy | Improve geometry, mass distribution, inertia and material representation where necessary. |
| Limited engineering testing | Expand dimensional, parametric and collision testing across the operating range. |
| Source reproducibility | Confirm redistribution permissions and provide the documents needed for independent grounding. |
| Low pick success rate | Improve grasp rewards and use a progressive curriculum from simple grasps to randomized configurations. |
| Placement limitations | Perform scripted placement testing and retrain with the corrected velocity predicate and actual pick handover states. |
| Insufficient PPO training | Increase training iterations, use multiple seeds and compare checkpoints. |
| Incomplete evaluation | Implement accurate success predicates, precondition checks and an independent state-log judge. |
| Zero combined success | Repeat the 512-episode evaluation and select policies based on combined performance. |
| Mandatory validation | Repeat all required engineering and skill validation checks before official grading. |

Approximately 3-5 hours of reinforcement learning development
and 10-16 hours of GPU training and evaluation are estimated
for the recommended training improvements.

Additional engineering investigation and CAD corrections
would be required separately. These estimates are approximate
and do not guarantee successful policy convergence.

## 10. Conclusion

The project demonstrates the engineering knowledge extraction,
parametric CAD modeling, Newton physics simulation and
reinforcement learning workflow.

The Newton digital twin passed functional validation, and
both trained policies passed interface validation.

However, the nine unresolved CAD synchronization findings
remain a mandatory grading blocker. The combined practice
evaluation achieved a 0% success rate.

The project therefore did not fully meet the course
requirements.

Future work should prioritize resolving the mandatory CAD
synchronization findings and improving manipulation performance
through corrected training conditions, progressive curriculum
development and additional PPO training.
