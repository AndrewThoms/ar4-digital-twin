# AR4 Digital Twin — Project Report

## 1. Project Overview and Accomplishments

This project developed an integrated AR4 robotic digital twin
using engineering source documents, Pydantic AI, FreeCAD,
Newton physics simulation and reinforcement learning.

The project established an engineering workflow connecting
manufacturer specifications to parametric CAD models,
physics simulation, task planning and trained robotic skills.

### Major Accomplishments

- Developed a Pydantic AI engineering extraction agent.
- Integrated FreeCAD through MCP.
- Constructed a source-grounded engineering knowledge database.
- Implemented engineering quantity derivation and validation.
- Created parametric models of the robot base and six arm links.
- Developed a functional gripper with two movable jaws.
- Constructed a complete articulated FreeCAD assembly.
- Exported CAD geometry for physics simulation.
- Implemented a Newton digital twin with eight degrees of freedom.
- Passed Newton functional validation with zero findings.
- Demonstrated physical grasping and lifting of a cube.
- Implemented PDDL pick-and-place task planning.
- Developed separate PPO pick and place training environments.
- Executed parallel GPU reinforcement learning in Google Colab.
- Exported two TorchScript robotic skill policies.
- Passed interface validation for both policies.
- Implemented and executed a 512-episode combined practice evaluation.

[Original Project Instructions](Project_Instructions_README.md)

## 2. Repository Structure

| Folder | Purpose and project contribution |
|---|---|
| agent/ | Engineering extraction agent, CAD generation and verification scripts |
| cad/ | Parametric FreeCAD components, robot assembly and STL exports |
| docker/ | Containerized development environment |
| docs/ | Course reference documentation |
| kdb/ | Engineering knowledge database and source provenance |
| planning/ | PDDL pick-and-place task definitions |
| results/ | Practice evaluation results |
| skills/ | Trained TorchScript policies |
| src/ | Course-provided validation tools |
| starter/ | Course starter implementation |
| tests/ | Automated software tests |
| training/ | Simulation, PPO training, policy export and evaluation |
| twin/ | Newton digital twin implementation |

### Documentation

- [Project Instructions](Project_Instructions_README.md)
- [Engineering Agent](agent/README.md)
- [CAD Documentation](cad/README.md)
- [Starter Implementation](starter/README.md)

### Development Environment

Development was performed using Windows, WSL Ubuntu, VS Code,
Docker and GitHub.

Reinforcement learning was performed in Google Colab using
a Tesla T4 GPU.

## 3. Engineering Agent and Knowledge Database

A Pydantic AI agent was developed to extract engineering
quantities from manufacturer manuals, motor datasheets,
spreadsheets and firmware sources.

The agent integrates document extraction, source provenance,
engineering calculations and FreeCAD construction through MCP.

### Engineering Quantities

The knowledge database includes:

- Joint position and velocity limits.
- Denavit-Hartenberg (DH) kinematic parameters.
- Motor torque and gearbox specifications.
- Transmission ratios and joint effort limits.
- Aluminum and PETG material properties.
- Gripper dimensions and jaw stroke.
- Gripper force and speed calculations.

Engineering quantities were organized into structured
knowledge database pages with source references and
derived engineering formulas.

### Validation

| Test | Result |
|---|---|
| Agent automated tests | 181 passed, 1 warning |
| okf-validate | 0 errors, 5 warnings |
| okf-ground | 0 errors, 0 warnings |

Source grounding was validated locally using the available
engineering source documents.

## 4. FreeCAD Mechanical Modeling

Parametric FreeCAD models were developed for the complete
robot structure.

### Components

| Component | Implementation |
|---|---|
| Base | Mounting platform and rotating support |
| Link 1 | Shoulder support and joint housing |
| Link 2 | Upper arm structure |
| Link 3 | Elbow and joint connection |
| Link 4 | Forearm and wrist support |
| Link 5 | Wrist motor housing |
| Link 6 | End-effector mounting interface |
| Gripper | Housing, carriage representation and two movable jaws |

Engineering quantities were connected to supported CAD
dimensions through spreadsheet parameters and expressions.

The individual components were consolidated into a native
FreeCAD assembly with joint definitions.

### CAD Testing

The mechanical development included:

- Solid geometry and dimensional verification.
- Representative parametric dimension changes.
- Mechanical interference and clearance checks.
- Joint movement and assembly verification.
- Gripper jaw movement and stroke verification.
- STL mesh generation for physics simulation.
- Successful processing using twin-guisave.

The native FreeCAD models and STL exports are available
in the cad/ directory.

## 5. Newton Digital Twin

The Newton digital twin was constructed using the CAD
meshes and engineering parameters from the knowledge database.

### Model Characteristics

| Parameter | Value |
|---|---:|
| Rigid bodies | 10 |
| Joints, including fixed joints | 10 |
| Revolute arm degrees of freedom | 6 |
| Prismatic gripper degrees of freedom | 2 |
| Total degrees of freedom | 8 |
| Gripper jaw travel | 14.5 mm per jaw |
| Maximum jaw opening | 29 mm |
| Simulated robot mass | Approximately 5.02 kg |

The model incorporates joint limits, actuator effort limits,
velocity limits, material densities and collision geometry.

### Physics Validation

The digital twin was tested for:

- DH kinematic consistency.
- Joint limits and movement.
- Gravity response.
- Gripper opening and closing.
- Physical contact and object retention.

The twin-check validation passed with zero findings.

### Physical Grasping Demonstration

A scripted physical manipulation test demonstrated that
the robot could approach, grasp and lift a 25 mm cube.

| Measurement | Result |
|---|---:|
| Maximum cube center height | 90.16 mm |
| Final cube center height | 82.30 mm |
| Continuous holding duration | 1.52 seconds |

This test demonstrated functional physical grasping and
lifting in the tested configuration.

## 6. Task Planning and Reinforcement Learning

### Task Planning

A PDDL domain and problem were implemented to represent
the pick-and-place task and its associated symbolic states.

The task sequence consists of picking up a cube and
placing it inside a target box.

### Reinforcement Learning Environment

Separate Newton simulation environments were developed
for pick and place training using PPO.

The training pipeline includes:

- Randomized object configurations.
- Robot initialization and inverse kinematics.
- A 37-element observation vector.
- A seven-element action vector.
- Joint position and gripper control.
- Reward functions and geometric success predicates.
- Parallel simulation environments.
- Policy checkpoint saving.
- TorchScript policy export.

### Pick Policy Development

Initial PPO training was followed by reward shaping
and the implementation of a near-cube training curriculum.

The curriculum provided additional opportunities for the
policy to learn grasping and lifting behavior.

### Place Policy Development

A separate place environment was implemented with
prepared grasp configurations, placement rewards,
gripper release and object placement predicates.

### Final Training Configuration

| Parameter | Pick | Place |
|---|---:|---:|
| Parallel environments | 1,024 | 1,024 |
| Training iterations | 100 | 100 |
| Training seeds | 1 | 1 |
| Training transitions | 2,457,600 | 2,457,600 |
| GPU training time | Approximately 32 min | Approximately 31 min |

The final training runs generated approximately
4.92 million simulation transitions in total, in addition
to the earlier pick training experiments.

CPU and GPU training smoke tests were completed successfully.

### Policy Export

The selected policies were exported as TorchScript files:

- [Pick policy](skills/pick.pt)
- [Place policy](skills/place.pt)

Both policies passed check_skill validation for the
required observation and action dimensions and finite outputs.

## 7. Testing and Evaluation Results

### Engineering and Software Validation

| Test | Result |
|---|---|
| Engineering agent automated tests | 181 passed, 1 warning |
| Knowledge database validation | PASS - 5 warnings |
| Engineering source grounding | PASS |
| CAD geometry testing | Representative tests completed |
| CAD assembly construction | Completed |
| twin-guisave | Completed |
| twin-sync | 9 unresolved findings |
| twin-check | PASS - 0 findings |
| DH kinematics validation | PASS |
| Newton gravity and gripper tests | PASS |
| Scripted physical pick | PASS |
| CPU PPO smoke tests | PASS |
| GPU PPO smoke tests | PASS |
| Pick policy interface | PASS |
| Place policy interface | PASS |

### Combined Practice Evaluation

A practice executor was developed to evaluate the
pick and place policies sequentially without resetting
the physical state between skills.

The final evaluation used 512 episodes and practice
seed 30000.

| Metric | Result |
|---|---:|
| Completed episodes | 512 |
| Successful picks | 5 |
| Successful placements | 0 |
| Pick success rate | 0.98% |
| Combined success rate | 0.00% |
| Pick timeouts | 507 |
| Place timeouts | 5 |
| Invalid simulation states | 0 |
| Lost cubes | 0 |
| Unfinished episodes | 0 |

All 512 simulation episodes completed without detected
invalid states or lost cubes. Five episodes successfully
transitioned from the pick policy to the place policy.

Evaluation files:

- [512-episode evaluation](results/chain_evaluation_512.json)
- [Eight-episode smoke test](results/chain_smoke.json)

These results represent local practice evaluation,
not official course grading.

## 8. Shortcuts, Limitations and Future Work

The following sections consolidate the shortcuts,
engineering assumptions and incomplete functionality
encountered during project development.

### Engineering and CAD

| Shortcut or limitation | Future work |
|---|---|
| Selected engineering quantities rather than exhaustive document extraction; OCR-assisted extraction for some datasheets | Expand and verify source coverage. |
| Representative aluminum and PETG properties, inferred transmissions and idealized actuator calculations | Verify actual materials, transmission ratios and mechanical losses. |
| J4 external transmission ratio and gripper gear engagement and guide retention not fully verified | Complete transmission and gripper engineering verification. |
| Simplified parametric geometry, provisional dimensions and deterministic CAD revisions | Improve source-grounded geometry and parameterization. |
| Simplified housings, bearing interfaces and gripper components; omitted detailed fasteners, threads, wiring and internal transmissions | Add mechanical detail where needed for simulation fidelity. |
| Representative parametric and collision tests, including unsuccessful parameter changes | Expand testing and correct remaining parameter dependencies. |
| Simplified filled gripper collision mesh | Improve collision geometry representation. |
| Nine unresolved CAD synchronization findings | Ground the remaining dimensions and repeat twin-sync. |
| Original and annotated source documents and some intermediate extraction records retained locally | Confirm redistribution permissions and improve independent reproducibility. |

The nine twin-sync findings concern Link 2 width,
half-width and plate thickness, and Link 6 hub radius,
bore radius, hub length, flange width, flange thickness
and bore depth.

Resolving these findings is required to satisfy the
mandatory course validation requirements.

### Physics Simulation

| Shortcut or limitation | Future work |
|---|---|
| Simplified geometry and mass distribution; internal component masses not fully represented | Improve mass and inertia representation. |
| Simulated mass of 5.02 kg versus manufacturer specification of 12.25 kg | Include missing motor, gearbox, bearing and structural masses. |
| Solid PETG density without printed infill correction | Apply appropriate effective material density. |
| Idealized actuation and contact behavior | Refine actuator and contact models. |
| Robot self-collision disabled during training | Introduce appropriate self-collision constraints. |
| Representative dynamic testing; no independent scripted placement test | Expand physical manipulation testing. |

### Reinforcement Learning and Evaluation

| Shortcut or limitation | Future work |
|---|---|
| Reduced environment count, shortened training and single-seed experiments | Increase training iterations and use multiple seeds. |
| Limited near-cube curriculum and approximate grasp rewards | Develop progressive curriculum training and improve grasp rewards. |
| Limited discrete and artificially prepared place reset states | Train using a wider range of actual successful pick handover states. |
| Limited checkpoint screening and standalone place checkpoint selection | Compare more checkpoints using combined performance. |
| Placement velocity predicate corrected after training without retraining | Retrain and reevaluate using the corrected predicate. |
| Approximate success predicates and incomplete initial precondition checks | Align the evaluator with course requirements. |
| Single practice evaluation seed and no independent state-log judge | Implement independent judging and broader evaluation. |
| Reliable learned manipulation not achieved | Continue training and repeat the combined evaluation. |

Preliminary checkpoint screening reported 3/128 successful
picks for the selected pick checkpoint and 28/128 successful
placements for the selected place checkpoint. The preliminary
placement results used an incorrect velocity predicate and
do not establish performance under the corrected condition.

Additional reinforcement learning development is estimated
at 3-5 hours, with approximately 10-16 hours of GPU training
and evaluation. Engineering source investigation and CAD
synchronization corrections would require additional time.

These are approximate estimates rather than guarantees
of successful policy convergence.

Official grading was not performed. The remaining mandatory
CAD synchronization findings prevent full course compliance,
and successful end-to-end manipulation remains future work.

## 9. Conclusion

The project established an integrated engineering and
robotics development workflow connecting source documents,
an AI engineering agent, a structured knowledge database,
parametric CAD, physics simulation, task planning and
reinforcement learning.

A complete articulated digital twin was constructed,
Newton functional validation passed, and physical grasping
and lifting were demonstrated.

Two robotic skill policies were trained, exported and
validated against the required software interface. A
512-episode practice evaluation was completed successfully
from a simulation execution perspective.

The resulting repository provides a functional foundation
for continued AR4 digital twin development, improved
engineering fidelity and further manipulation training.
