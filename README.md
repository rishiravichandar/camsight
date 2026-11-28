# CamSight

**Intelligent CCTV Camera Placement and Coverage Optimization System**

A Python + Streamlit academic prototype that compares three AI search/optimization techniques for placing cameras on a 2D floor plan:

1. Backtracking Search
2. Hill Climbing
3. Simulated Annealing

The system models camera field of view, maximum range, wall obstruction, weighted critical areas, restricted/private zones and unnecessary overlap. Users can also create an Own Map by resizing and manually painting cells.

## 1. Requirements

- Python 3.10 or newer
- VS Code (recommended)
- Internet connection for the first-time installation of Python packages

## 2. Run the application

1. Extract the ZIP file.
2. Open the extracted `CamSight` folder in VS Code.
3. Open Terminal → New Terminal.
4. (Recommended) Create and activate a virtual environment:

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

5. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

6. Start the app:

```bash
python -m streamlit run app.py
```

7. Streamlit will print a local URL, usually `http://localhost:8501`. Open it in your browser.

## 3. How to demonstrate

Suggested 4–5 minute demonstration:

1. Open the **Floor plan** tab and explain the selected layout, candidate camera positions, walls, critical zones and restricted zones.
2. In the sidebar, select a layout and set the camera count, field of view and range.
3. Open **Run an algorithm** and run Backtracking. Point out the camera placements, coverage percentage, score, execution time and explored states.
4. Run Hill Climbing and Simulated Annealing individually.
5. Open **Compare algorithms**, click **Compare All Three**, and explain the table and charts.
6. Explain why the algorithms may produce different outcomes and discuss limitations.

## 4. Problem formulation

- **Initial state:** no cameras have been selected.
- **Goal:** select a fixed number of distinct candidate mounting positions and viewing directions to maximize the objective score.
- **State:** a list of `(row, column, direction)` camera placements.
- **Actions:** choose a candidate position and direction; local-search methods can move or rotate a camera.
- **Constraints:** no duplicate mounting positions; camera count is fixed by the user; only predefined mounting points may be used; walls block visibility; restricted cells are excluded from surveillance.
- **Environment:** a 2D grid. Cell codes are 0 (walkable), 1 (wall), 2 (critical), 3 (restricted).

## 5. Objective function

Critical cells have weight 5; ordinary walkable cells have weight 1.

\[
WeightedCoverage = 100 \times
\frac{\text{weight of covered eligible cells}}
{\text{weight of all eligible cells}}
\]

\[
Score = WeightedCoverage - 3 \times UnnecessaryOverlapExcess
\]

Overlap is penalized only in ordinary walkable cells. Multiple cameras covering a critical cell are not penalized.

## 6. Algorithm details

### Backtracking
Enumerates combinations of distinct candidate mounting points and all eight directions. It evaluates complete configurations and retains the highest-scoring one. It is exact within the finite, discretized candidate search space for the selected camera count.

### Hill Climbing
Starts from a random valid arrangement, proposes a neighbor by changing one camera's position or direction, and accepts only strictly improving changes. Six restarts are used. It may become trapped in a local optimum.

### Simulated Annealing
Uses the same neighborhood structure but can accept a worse move with probability `exp(change / temperature)`. Temperature gradually decreases, reducing the chance of accepting worse moves later.

## 7. Fair comparison

All algorithms use the same:
- Floor plan
- Camera count
- Field of view
- Maximum range
- Visibility calculation
- Objective function

Metrics shown:
- Weighted coverage percentage
- Objective score
- Execution time
- States/configurations evaluated
- Uncovered critical cells
- Unnecessary overlap cells

Execution time can vary between runs and computers. Do not claim one algorithm is always fastest or best; interpret the measured results from your own demonstration.

## 8. Project structure

```text
CamSight/
├── app.py
├── safesight/
│   ├── __init__.py
│   ├── scenarios.py
│   ├── visibility.py
│   ├── objective.py
│   ├── algorithms.py
│   ├── engine.py
│   └── visualization.py
├── tests/
│   └── test_core.py
├── requirements.txt
└── README.md
```

## 9. Run tests

```bash
python -m unittest discover -s tests -v
```

## 10. Limitations and responsible use

- This is a 2D simulation, not a real CCTV deployment tool.
- Camera height, lens distortion, lighting, reflections, materials and 3D geometry are not modelled.
- Camera positions and orientations are restricted to predefined points and eight discrete directions.
- Backtracking is computationally expensive as the number of candidates and cameras increases; a safety limit prevents very large custom searches from running indefinitely.
- Hill Climbing and Simulated Annealing are heuristic methods and do not guarantee a global optimum.
- The prototype is intended for authorized, privacy-conscious security planning. Restricted/private areas are excluded from coverage.
