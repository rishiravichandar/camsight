# CamSight
## Intelligent CCTV Camera Placement and Coverage Optimization System

### Abstract
CamSight is a Python-based 2D simulation that demonstrates how artificial intelligence search and optimization techniques can support CCTV camera placement. Given a floor plan, a camera budget, a field of view and a viewing range, the system searches for camera configurations that improve weighted coverage while limiting unnecessary overlap. It compares Backtracking Search, Hill Climbing and Simulated Annealing using a common environment and objective function.

### 1. Problem statement
Manual camera placement can leave important areas uncovered, create unnecessary overlap and use a limited camera budget inefficiently. The project models a building as a grid and seeks a set of camera positions and directions that maximizes weighted coverage subject to mounting, obstruction and privacy constraints.

### 2. Objectives
- Represent a building as a 2D grid.
- Model camera field of view and range.
- Account for walls that obstruct line of sight.
- Give higher priority to critical areas.
- Exclude restricted/private areas from surveillance.
- Apply at least three AI algorithms.
- Compare the algorithms using measurable metrics.

### 3. Problem formulation
**Initial state:** no cameras are selected.

**Goal state:** a configuration containing the user-selected number of cameras with the highest objective score among the configurations considered.

**State space:** combinations of distinct candidate mounting positions and eight possible camera directions (0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°).

**Actions:** select a camera position and direction; local search can move or rotate a selected camera.

**Constraints:**
1. The number of cameras equals the user-selected camera count.
2. Each candidate mounting point can be used at most once.
3. Only predefined candidate mounting points are allowed.
4. Walls block line of sight.
5. Restricted cells are not eligible for surveillance or coverage scoring.

### 4. Environment representation
The floor plan is a two-dimensional NumPy array:
- 0: ordinary walkable cell
- 1: wall
- 2: critical/high-priority cell
- 3: restricted/private cell

Candidate mounting points are stored as row-column coordinates. A camera configuration is represented by `(row, column, direction_degrees)`.

### 5. Visibility model
A cell is visible to a camera when:
- It is within the camera's maximum range.
- Its bearing from the camera lies within half the configured field of view on either side of the camera direction.
- No wall cell blocks the line segment between camera and target cell.

A grid-based Bresenham line routine checks obstruction. Restricted cells are excluded.

### 6. Evaluation function
Critical cells are assigned weight 5 and ordinary walkable cells weight 1.

Weighted coverage is:

`100 × (weight of covered eligible cells / weight of all eligible cells)`

The objective score is:

`Score = WeightedCoverage − 3 × UnnecessaryOverlapExcess`

Unnecessary overlap excess counts additional camera coverage of ordinary cells beyond the first camera. Overlap in critical cells is not penalized because redundancy can be useful in high-priority areas.

### 7. Algorithms
**Backtracking Search:** recursively selects distinct candidate positions and tries each of the eight directions. Once the required number of cameras is selected, it evaluates the configuration. It returns the best configuration in the finite candidate search space. Its search cost grows rapidly with the number of candidate positions and cameras.

**Hill Climbing:** begins with a random valid arrangement and repeatedly proposes a neighbor by moving or rotating one camera. It accepts strictly improving moves. Multiple restarts reduce dependence on one starting point, but the method can still become trapped in local optima.

**Simulated Annealing:** uses a similar neighbor operation but may accept worse moves according to `exp(change / temperature)`. The temperature decreases over time. This can help the search escape local optima early, though it does not guarantee the global optimum.

### 8. Performance evaluation
The application records:
- Weighted coverage percentage
- Objective score
- Execution time in milliseconds
- Number of configurations/states evaluated
- Number of uncovered critical cells
- Number of ordinary cells with overlapping coverage

The comparison must be performed using the same floor plan, camera count, field of view, maximum range and objective function. Actual values should be taken from the running application and inserted into the final report; execution time depends on the computer and run conditions.

### 9. User interface
The Streamlit interface provides:
- Two sample floor plans (Small Office and Large Building), plus a user-editable Own Map with configurable dimensions and cell painting
- Camera count, field-of-view and range controls
- Individual execution of each algorithm
- A side-by-side comparison of all three algorithms
- Coverage maps, metrics and charts

### 10. Limitations
- The environment is a simplified 2D grid rather than a 3D building.
- Camera mounting height, lens distortion, lighting, reflections and material transparency are not modelled.
- Candidate positions and directions are discretized.
- Backtracking becomes expensive as the search space grows.
- Hill Climbing and Simulated Annealing are heuristic methods and do not guarantee a global optimum.
- The system is an academic prototype and does not replace professional site assessment or privacy/legal review.

### 11. Conclusion
CamSight demonstrates how search and optimization algorithms can be applied to a practical camera placement problem. A common objective and environment allow the three algorithms to be compared on coverage quality and computational effort. The prototype provides visual feedback to help explain the algorithms' decisions and limitations.

### 12. Results to be completed by the group
After running the application, record actual values for both floor plans:
- Camera count and camera settings
- Coverage percentage for each algorithm
- Objective score for each algorithm
- Execution time for each algorithm
- Explored configurations
- Uncovered critical cells and overlap

Do not invent or assume results. Use the measurements produced by your own run.
