# Mechanical Gear Ratio Optimizer

Mechanical Gear Ratio Optimizer is a Python-based engineering tool for finding gear train combinations that match a desired mechanical gear ratio.

The project is designed for robotics, mechanical design, and electromechanical systems where a motor output needs to be converted into a specific torque or speed requirement.

For example, if a robot mechanism needs a **3.75:1 reduction**, the optimizer searches through available gears and suggests the best combinations with the lowest ratio error.

---

## Why This Project Matters

In robotics and mechanical systems, choosing the correct gear ratio is important because it directly affects:

- output torque
- output speed
- motor load
- mechanism responsiveness
- drivetrain efficiency
- mechanical feasibility

A wrong gear ratio can make a robot too slow, too weak, or inefficient. This tool helps automate the process of selecting useful gear combinations from a limited gear set.

---

## Main Features

- Find gear combinations for a target ratio
- Supports single-stage and multi-stage gear trains
- Brute force combinatorial search
- Beam search for deeper optimization
- Error minimization and ranking
- Gear presets for common robotics sets
- Custom gear tooth input
- Reduction, overdrive, and general modes
- Command-line interface
- Streamlit web interface
- CSV export
- Automated tests with pytest

---

## Algorithms Used

### 1. Brute Force Search

The brute force algorithm checks all possible gear pair combinations up to a selected number of stages.

This is useful for small and medium gear sets where exhaustive search is still practical.

Example:

```text
Target ratio: 3.75:1
Available gears: 8, 10, 12, 16, 20, 24, 30, 36, 40, 60
```

The program checks combinations such as:

```text
30/8
45/12
20/8 x 12/8
25/10 x 12/8
```

Then it ranks them by error.

---

### 2. Beam Search

Beam search is used as a more efficient optimization method for deeper multi-stage searches.

Instead of keeping every possible gear train, it keeps only the best partial candidates at each stage. This reduces the search space while still allowing the program to find high-quality solutions.

This makes the optimizer more scalable than a simple exhaustive search.

---

### 3. Error Minimization

Each solution is ranked by how close it is to the target ratio.

The main error metric is:

```text
relative error (%) = abs(actual_ratio - target_ratio) / target_ratio * 100
```

The optimizer also considers:

- number of gear stages
- total number of teeth
- compactness of the mechanism

This helps prefer simpler and more practical solutions when multiple combinations produce the same ratio.

---

## Project Structure

```text
mechanical-gear-ratio-optimizer/
│
├── src/
│   ├── gear_optimizer/
│   │   ├── __init__.py
│   │   ├── cli.py
│   │   ├── export.py
│   │   ├── formatting.py
│   │   ├── models.py
│   │   └── optimizer.py
│   │
│   └── gear_optimizer_app/
│       ├── __init__.py
│       └── app.py
│
├── tests/
│   ├── test_app.py
│   ├── test_cli_and_export.py
│   └── test_optimizer.py
│
├── run.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/DamirBekenbay/mechanical-gear-ratio-optimizer.git
cd mechanical-gear-ratio-optimizer
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Running Tests

Set the Python path:

```bash
$env:PYTHONPATH="src"
```

Run tests:

```bash
python -m pytest
```

Current test status:

```text
23 passed
```

The test suite covers:

- gear pair ratio calculation
- multi-stage gear train ratio calculation
- input validation
- brute force search
- beam search
- CLI helper functions
- CSV export
- Streamlit app helper functions

---

## Command-Line Usage

Run the optimizer from the command line:

```bash
$env:PYTHONPATH="src"
python -m gear_optimizer.cli --target 3.75 --algorithm beam --mode reduction --max-stages 4 --top-n 10
```

Example output:

```text
Mechanical Gear Ratio Optimizer
========================================
Target ratio: 3.75:1
Algorithm: beam
Mode: reduction
Available gears: [8, 10, 12, 16, 20, 24, 25, 30, 32, 36, 40, 45, 48, 60]

1. 30/8 = 3.750000 | target=3.750000 | error=0.0000% | stages=1 | type=reduction
2. 45/12 = 3.750000 | target=3.750000 | error=0.0000% | stages=1 | type=reduction
3. 60/16 = 3.750000 | target=3.750000 | error=0.0000% | stages=1 | type=reduction
```

---

## Available CLI Options

```bash
python -m gear_optimizer.cli --help
```

Main options:

```text
--target        Desired gear ratio
--teeth         Custom comma-separated gear teeth list
--preset        Predefined gear set
--algorithm     brute or beam
--mode          reduction, overdrive, or any
--max-stages    Maximum number of gear stages
--top-n         Number of best solutions to show
--beam-width    Beam width for beam search
--csv           Export results to CSV
```

---

## Presets

The project includes predefined gear sets:

```text
lego
vex
robot_common
```

Example with LEGO gears:

```bash
$env:PYTHONPATH="src"
python -m gear_optimizer.cli --target 5 --preset lego --algorithm beam --mode reduction --max-stages 4 --top-n 10
```

Example with VEX gears:

```bash
$env:PYTHONPATH="src"
python -m gear_optimizer.cli --target 7 --preset vex --algorithm beam --mode reduction --max-stages 4 --top-n 10
```

Example with a custom gear set:

```bash
$env:PYTHONPATH="src"
python -m gear_optimizer.cli --target 4.2 --teeth "8,10,12,16,20,24,30,36,40,60" --algorithm beam --mode reduction --max-stages 4 --top-n 10
```

---

## CSV Export

The optimizer can export results to a CSV file:

```bash
$env:PYTHONPATH="src"
python -m gear_optimizer.cli --target 3.75 --algorithm beam --mode reduction --max-stages 4 --top-n 10 --csv outputs\gear_solutions.csv
```

CSV output includes:

- rank
- gear train
- target ratio
- actual ratio
- absolute error
- relative error percent
- number of stages
- total teeth count

Example:

```text
rank,gear_train,target_ratio,actual_ratio,absolute_error,relative_error_percent,stages,total_teeth
1,30/8,3.750000,3.750000,0.000000,0.000000,1,38
2,45/12,3.750000,3.750000,0.000000,0.000000,1,57
3,60/16,3.750000,3.750000,0.000000,0.000000,1,76
```

---

## Web App

The project also includes a Streamlit web interface.

Run the app:

```bash
$env:PYTHONPATH="src"
streamlit run src\gear_optimizer_app\app.py
```

The web app allows the user to:

- enter a target ratio
- select an algorithm
- select reduction, overdrive, or any mode
- choose a preset gear set
- enter a custom gear list
- control max stages
- control number of results
- view a table of best solutions
- download results as CSV

---

## Example Use Case

A robotics team wants to build a mechanism that increases torque by approximately 3.75 times.

Available gears:

```text
8, 10, 12, 16, 20, 24, 25, 30, 32, 36, 40, 45, 48, 60
```

Target:

```text
3.75:1 reduction
```

The optimizer finds exact solutions such as:

```text
30/8 = 3.75
45/12 = 3.75
60/16 = 3.75
20/8 x 12/8 = 3.75
```

This helps the designer quickly choose between a compact single-stage solution and alternative multi-stage solutions.

---

## Engineering Interpretation

A ratio above 1 means:

```text
torque increase / speed reduction
```

A ratio below 1 means:

```text
speed increase / torque reduction
```

This is useful in robotics because different mechanisms need different trade-offs.

Examples:

- robot arm: usually needs more torque
- drivetrain: may need balanced speed and torque
- intake mechanism: may need higher speed
- lifting mechanism: usually needs strong reduction
- precision mechanism: may need slower and more controlled motion

---

## Current Limitations

This project focuses on gear ratio optimization, not full mechanical simulation.

It does not yet calculate:

- gear spacing
- shaft layout
- gear module or pitch
- backlash
- friction losses
- material strength
- motor torque curves
- physical collisions between gears

These can be added in future versions.

---

## Future Improvements

Possible next steps:

- gear train visualization
- physical spacing constraints
- motor torque and RPM input
- output torque and output speed prediction
- efficiency estimation
- compound gear modeling
- support for gear modules and pitch diameters
- automatic mechanism recommendation
- export to JSON
- improved duplicate filtering for equivalent gear trains

---

## Tech Stack

- Python
- Streamlit
- pandas
- pytest
- argparse
- csv
- dataclasses

---

## What I Learned

This project helped me practice:

- combinatorial optimization
- heuristic search
- dynamic-programming-inspired search
- engineering-oriented ranking
- Python project structure
- automated testing
- command-line application design
- Streamlit web application development
- CSV data export
- applying software tools to mechanical and robotics problems

---

## License

This project is open for educational and portfolio purposes.
