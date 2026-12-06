# AR4 Digital Twin Project Report - Andrew Thoms

## 1. Project Overview and Accomplishments

This project developed an integrated AR4 robotic digital twin
using engineering source documents, Pydantic AI, FreeCAD,
Newton physics simulation and reinforcement learning.

The project established a workflow connecting
manufacturer specifications to CAD models,
physics simulations, and task planning and training.

### Major Accomplishments

- Developed a Pydantic AI engineering extraction agent.
- Integrated FreeCAD.
- Create a file-based engineering knowledge database.
- Performed engineering quantity derivation and validation.
- Created parametric models of the robot base and the 6 arm links.
- Developed a functional gripper with 2 movable jaws.
- Constructed CAD assembly and exported the geometry for simulation.
- Implemented a Newton digital twin with 8 DoF and passed functional validation with 0 findings.
- Demonstrated physical gripping and lifting of a cube.
- Implemented pick-and-place task planning and developed separate training environments.
- Executed GPU reinforcement learning in Google Colab.
- Exported 2 robotic skill policies and passed interface validation for both policies.
- Implemented and executed a 512-episode combined practice evaluation.

[Link to original README file with project instructions](Project_Instructions_README.md)

## 2. Folder Structure in Github repo

| Folder | Function within project |
|---|---|
| agent/ | Engineering extraction agent, CAD generation and verification scripts |
| cad/ | Parametric FreeCAD components, robot assembly and STL exports |
| docker/ | Containerized development environment |
| docs/ | Course reference documentation |
| kdb/ | Engineering knowledge database and source documentation |
| planning/ | PDDL (Planning Domain Definition Language) pick-and-place task definitions |
| results/ | Practice evaluation results |
| skills/ | Trained TorchScript policies |
| src/ | Course-provided validation tools |
| starter/ | Course starter implementation |
| tests/ | Automated software tests |
| training/ | Simulation, PPO (Proximal Policy Optimization) training, policy export and evaluation |
| twin/ | Newton digital twin implementation |

### Links to Documentation

- [Project Instructions](Project_Instructions_README.md)
- [Engineering Agent](agent/README.md)
- [CAD Documentation](cad/README.md)
- [Starter Implementation](starter/README.md)

### Development Environment

Development was performed using WSL Ubuntu, VS Code,
Docker and GitHub.

Reinforcement learning was performed in Google Colab.

A coding agent was used to assist with code development and debugging. The coding agent was
separate from the Pydantic AI engineering agent developed
for this project.

## 3. Engineering Agent and Knowledge Database

A Pydantic AI agent was developed to extract engineering
quantities from manufacturer manuals, motor datasheets,
spreadsheets and firmware sources.

The agent integrates document extraction, source documentation,
engineering calculations and FreeCAD construction through MCP (Model Context Protocol).

### Engineering Quantities

The knowledge database includes:

- Joint position and velocity limits.
- Denavit Hartenberg (DH) kinematic parameters.
- Motor torque and gearbox specifications.
- Transmission ratios and joint effort (torque/force) limits.
- Aluminum and PETG material properties.
- Gripper dimensions and stroke.
- Gripper force and speed calculations.

Engineering quantities were organized into a file-based knowledge database using markdown and YAML, with source references and derived engineering formulas.

### Validation

Testing and validation was performed to verify the functionality, structure, calculations and source references.

| Test | Result | Result |
|---|---|---|
| Agent automated tests | Tests document extraction, data processing, calculations, CAD operations and functionality. | 181 passed, 1 warning |
| okf-validate | Verifies the database structure, required fields, quantities, units, formulas and relationships between components. | 0 errors, 5 warnings |
| okf-ground | Verifies that the quantities are supported by source documents and that derived quantities can be traced to supporting data. | 0 errors, 0 warnings |

All three validation processes completed without errors. The remaining warnings were non-blocking.

Source references were validated using the available manufacturer manuals, technical drawings, motor datasheets and spreadsheets. This provides traceability between the source documents, knowledge database and parameters used to construct the digital twin.

## 4. FreeCAD Mechanical Modeling

Parametric FreeCAD models were developed for each compenent.

### Components

| Component | Implementation |
|---|---|
| Base | Mounting platform and rotating support |
| Link 1 | Shoulder support and joint housing |
| Link 2 | Upper arm structure |
| Link 3 | Elbow and joint connection |
| Link 4 | Forearm and wrist support |
| Link 5 | Wrist motor housing |
| Link 6 | Mounting interface |
| Gripper | Housing and two movable jaws |

Engineering quantities were connected to supported CAD
dimensions through spreadsheet parameters and expressions.

The individual components were consolidated into a
FreeCAD assembly with joint definitions.

### CAD Testing

Mechanical development included:

- Dimensional verification.
- Parametric dimension changes.
- Mechanical interference and clearance checks.
- Joint movement and assembly verification.
- Gripper jaw movement and stroke verification.
- STL mesh generation for physics simulation.
- Verification that the models can be processes by FreeCAD application.

The FreeCAD models and STL exports are available
in the cad/ directory.

## 5. Newton Digital Twin

The Newton digital twin was constructed using the CAD
STL files from FreeCAD and engineering parameters from the knowledge database.

### Model Overview

| Parameter | Value |
|---|---:|
| Rigid bodies | 10 |
| Joints, including fixed joints | 10 |
| Revolute arm degrees of freedom | 6 |
| Prismatic gripper degrees of freedom | 2 |
| Total degrees of freedom | 8 |
| Gripper jaw travel | 14.5 mm per jaw |
| Maximum jaw opening | 29 mm |
| Simulated robot mass | Approximately 5.0 kg |

The model includes joint limits, effort limits,
velocity limits, material densities and collision geometry.

### Physics Validation

The digital twin was tested for:

- DH kinematic consistency.
- Joint limits and movement.
- Gravity response.
- Gripper opening and closing.
- Physical contact and object retention.

The twin-check validation passed with zero findings.

### Grasping Verification

A scripted physical manipulation test demonstrated that
the robot could approach, grasp and lift a 25 mm cube.

| Measurement | Result |
|---|---:|
| Maximum cube center height | 90 mm |
| Final cube center height | 82 mm |
| Continuous holding duration | 1.5 seconds |

This test demonstrated the functional physical grasping and
lifting in the tested configuration.

## 6. Task Planning and Reinforcement Learning

### Task Planning

Planning Domain Definition Language (PDDL) was used to define the robot's task, including the starting conditions, required actions and desired outcome.

The task consists of picking up a cube and placing it inside a target box.

### Reinforcement Learning Environment

Separate Newton simulation environments were developed to train the robot to pick up and place the cube using Proximal Policy Optimization (PPO), a reinforcement learning algorithm.

The training process includes:

- Varying object positions and orientations.
- Establishing robot starting positions.
- Providing 37 inputs describing the robot and its surroundings.
- Providing 7 control outputs for the robot joints and gripper.
- Rewarding the robot for progress toward successful task completion.
- Running multiple simulations simultaneously to accelerate training.
- Saving trained models at different stages of training.
- Exporting trained models for testing and evaluation.

### Pick Policy Development

Initial training focused on teaching the robot to approach, grasp and lift the cube.

The reward system was adjusted to encourage successful grasping and lifting. Additional training was performed with the gripper starting closer to the cube to help the robot learn these movements.

### Place Policy Development

A separate training environment was developed to teach the robot to move a held cube toward the target box and release it.

Training began with the cube already held by the gripper. Rewards encouraged accurate movement, controlled release and successful placement inside the box.

### Final Training Configuration

The training configuration was selected based on testing, available computing resources and project time constraints. Several simulation sizes were evaluated using Google Colab, with 1024 simultaneous simulations selected to provide a balance between speed and computing requirements.

Earlier training experiments were used to identify areas for improvement, including adjustments to the reward system and robot starting positions. The final training runs were limited to 100 iterations per skill to demonstrate the complete training, model export and evaluation process.

Approximately 4.9 million training steps were completed during the final training runs. Although the training process was successfully implemented, additional training and refinement are needed to improve the pick-and-place performance.

| Parameter | Pick | Place |
|---|---:|---:|
| Simultaneous simulations | 1024 | 1024 |
| Training iterations | 100 | 100 |
| Independent training runs | 1 | 1 |
| Simulation steps | 2,457,600 | 2,457,600 |

### Trained Model Export

The selected trained models were exported as TorchScript files for use in the robot simulation:

- [link to Pick policy](skills/pick.pt)
- [link Place policy](skills/place.pt)

Both models passed check_skill validation. This confirms that they accept the required inputs and produce valid control outputs and the model compatibility with the required software.

## 7. Testing and Evaluation Results

### Engineering and Software Validation

Testing was performed to verify the engineering data, CAD models, physics simulation and reinforcement learning software.

| Test | Purpose | Result |
|---|---|---|
| Engineering agent automated tests | Verify agent functionality. | 181 passed, 1 warning |
| Knowledge database validation | Verify database structure and contents. | PASS - 5 warnings |
| Engineering source grounding | Verify engineering values against source documents. | PASS |
| CAD geometry testing | Check selected dimensions and mechanical clearances. | Completed |
| CAD assembly construction | Assemble robot components and joints. | Completed |
| `twin-guisave` | Verify FreeCAD models open and save correctly. | Completed |
| `twin-sync` | Verify CAD dimensions are linked to the knowledge database. | 9 unresolved findings |
| `twin-check` | Verify digital twin functionality. | PASS - 0 findings |
| DH kinematics validation | Verify joint positions and movement relationships. | PASS |
| Newton gravity and gripper tests | Verify basic physical behavior. | PASS |
| Scripted physical pick | Demonstrate cube grasping and lifting using programmed movements. | PASS |
| CPU PPO smoke tests | Verify training functionality on a CPU. | PASS |
| GPU PPO smoke tests | Verify training functionality on a GPU. | PASS |
| Pick policy interface | Verify trained model inputs and outputs. | PASS |
| Place policy interface | Verify trained model inputs and outputs. | PASS |

Testing demonstrated successful integration of the engineering and simulation components. The programmed pick test demonstrated that the simulated robot could grasp, lift and hold a cube.

The CAD synchronization findings were not resolved due to time constraints.  Priority was placed on demonstrating functionality.

### Combined Practice Evaluation

The trained pick and place models were tested together using 512 attempts with varying object positions. Each skill was allowed five seconds to complete its task.

Following a successful pick, the robot continued directly to the placement task without resetting its position. A fixed random seed of 30000 was used to make testing repeatable.

| Metric | Result |
|---|---:|
| Completed attempts | 512 |
| Successful picks | 5 |
| Successful placements | 0 |
| Pick success rate | 0.98% |
| Combined success rate | 0.00% |
| Pick timeouts | 507 |
| Place timeouts | 5 |
| Invalid simulation states | 0 |
| Lost cubes | 0 |
| Unfinished attempts | 0 |

All 512 attempts completed without detected simulation errors or lost cubes. Five attempts successfully progressed from picking to placement.

The evaluation demonstrated that the simulation, trained models and task sequence worked together. Additional training and reward improvements are required to improve pick-and-place performance.

Evaluation files:

- [link to 512-episode evaluation](results/chain_evaluation_512.json)
- [link to Eight-episode preliminary test](results/chain_smoke.json)

## 8. Shortcuts, Limitations and Future Work

### Engineering and CAD

**Shortcuts taken:**
- Used limited engineering references and estimated missing specifications.
- Simplified robot parts, internal components and gripper designs.
- Used approximate dimensions and limited testing.

**Incomplete work:**
- Nine CAD inconsistencies in Links 2 and 6 remain unresolved,
  preventing completion of mandatory course requirements.
- Some mechanical details were not verified.
- Supporting documents were stored locally, making independent
  verification difficult.

**Future work:** Correct the CAD inconsistencies, improve model
accuracy, verify mechanical details and complete additional testing.

### Physics Simulation

**Shortcuts taken:**
- Simplified how the robot's weight, movement and physical
  interactions were represented.
- Used a simulated robot weight of 5.02 kg instead of the
  manufacturer's specified 12.25 kg.
- Disabled checks that prevent robot parts from colliding with
  each other during training.

**Incomplete work:**
- Accurate robot weight and weight distribution were not implemented.
- Material properties and physical interactions were not fully
  represented.
- An independent placement test was not completed.

**Future work:** Improve physical accuracy, enable collision checks
and complete manipulation testing.

### Reinforcement Learning and Evaluation

**Shortcuts taken:**
- Reduced training time, training environments and the number
  of experiments.
- Simplified the learning rewards and success criteria.
- Used prepared starting positions for placement rather than
  training directly from completed picks.
- Limited the testing and comparison of trained models.

**Incomplete work:**
- Placement training was not repeated after correcting the
  success criteria.
- Comprehensive training and independent performance verification
  were not completed.
- Reliable picking and placement were not achieved.
- Successful end-to-end pick-and-place functionality was not
  demonstrated.

**Future work:** Expand training, improve learning and success
criteria, retrain placement using actual pick results and complete
independent testing.

### Overall Limitation

Shortcuts were taken to reduce development time and computing
requirements. While these allowed progress across the project,
several required features were either simplified, not fully
implemented or not adequately tested.

The project demonstrates partial functionality rather than a
fully validated and reliable robotic pick-and-place system.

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
