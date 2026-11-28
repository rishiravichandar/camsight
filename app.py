import time
import streamlit as st
import pandas as pd
import plotly.express as px

from safesight.scenarios import get_scenario_names, load_scenario
import numpy as np
from safesight.engine import run_algorithm, compare_algorithms
from safesight.visualization import draw_floorplan

st.set_page_config(
    page_title="CamSight | Camera Placement Optimizer",
    page_icon="📷",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Persistent editable map state for the "Own Map" option.
def _blank_map(rows=12, cols=16):
    grid = np.zeros((rows, cols), dtype=int)
    grid[0, :] = grid[-1, :] = 1
    grid[:, 0] = grid[:, -1] = 1
    return grid

if "own_map_grid" not in st.session_state:
    st.session_state.own_map_grid = _blank_map()
if "own_map_candidates" not in st.session_state:
    st.session_state.own_map_candidates = set()
if "own_map_rows" not in st.session_state:
    st.session_state.own_map_rows = 12
if "own_map_cols" not in st.session_state:
    st.session_state.own_map_cols = 16


def _own_map_scenario():
    grid = st.session_state.own_map_grid
    candidates = sorted(st.session_state.own_map_candidates)
    return {
        "name": "Own Map",
        "description": "Your custom editable floor plan. Select cells and paint walls, walkable areas, critical zones, restricted zones or camera mounting points.",
        "grid": grid.copy(),
        "candidates": candidates,
    }


st.markdown("""
<style>
    .main {background: #f7f9fc;}
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e8edf4;
        padding: 14px 16px; border-radius: 12px;
    }
    .hero {
        background: linear-gradient(110deg, #ffffff, #eef5ff);
        border: 1px solid #e2eaf5; border-radius: 16px;
        padding: 22px 26px; margin-bottom: 18px;
    }
    .muted {color: #64748b;}
    div.stButton > button {border-radius: 9px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1 style="margin:0;color:#15243a;">📷 CamSight</h1>
  <p style="font-size:1.05rem;margin:.35rem 0 0;color:#52647b;">
    Intelligent CCTV camera placement and coverage optimization
  </p>
  <p class="muted" style="margin:.55rem 0 0;">
    A 2D decision-support simulation using Backtracking, Hill Climbing and Simulated Annealing.
  </p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Scenario settings")
    scenario_name = st.selectbox(
        "Choose a floor plan", get_scenario_names() + ["Own Map"]
    )

    if scenario_name == "Own Map":
        st.caption("Create and customize your own grid in the Floor plan tab.")
        st.markdown("**Custom grid dimensions**")
        dim_col1, dim_col2 = st.columns(2)
        with dim_col1:
            requested_rows = st.number_input(
                "Rows", min_value=6, max_value=30,
                value=int(st.session_state.own_map_rows), step=1
            )
        with dim_col2:
            requested_cols = st.number_input(
                "Columns", min_value=6, max_value=30,
                value=int(st.session_state.own_map_cols), step=1
            )
        if st.button("Apply grid dimensions", use_container_width=True):
            old_grid = st.session_state.own_map_grid
            new_grid = np.zeros((int(requested_rows), int(requested_cols)), dtype=int)
            # Preserve the editable interior; rebuild the outer boundary for the new size.
            copy_rows = min(old_grid.shape[0] - 2, new_grid.shape[0] - 2)
            copy_cols = min(old_grid.shape[1] - 2, new_grid.shape[1] - 2)
            new_grid[1:copy_rows + 1, 1:copy_cols + 1] = old_grid[1:copy_rows + 1, 1:copy_cols + 1]
            new_grid[0, :] = new_grid[-1, :] = 1
            new_grid[:, 0] = new_grid[:, -1] = 1
            st.session_state.own_map_grid = new_grid
            st.session_state.own_map_rows = int(requested_rows)
            st.session_state.own_map_cols = int(requested_cols)
            st.session_state.own_map_candidates = {
                (r, c) for r, c in st.session_state.own_map_candidates
                if 0 < r < new_grid.shape[0]-1 and 0 < c < new_grid.shape[1]-1
                and new_grid[r, c] in (0, 2)
            }
            st.rerun()
        scenario = _own_map_scenario()
    else:
        scenario = load_scenario(scenario_name)
        st.caption(scenario["description"])

    camera_count = st.number_input(
        "Number of cameras", min_value=1, max_value=100,
        value=3, step=1, key="camsight_camera_count",
        help="Enter the number of cameras to place. The run will be checked against the number of available mounting points."
    )
    fov = st.select_slider("Camera field of view", options=[60, 75, 90, 105, 120], value=90)
    max_range = st.slider("Maximum viewing range (cells)", 3, 10, 7)
    st.divider()
    st.markdown("**Scoring priorities**")
    st.caption("Important zones receive higher coverage weight. Extra overlap is penalized only in ordinary areas; overlap in critical areas is allowed.")
    st.info("Walls block line of sight. Restricted areas are excluded from surveillance.")

tab_overview, tab_single, tab_compare, tab_method = st.tabs(
    ["🏠 Floor plan", "🧠 Run an algorithm", "📊 Compare algorithms", "ℹ️ How it works"]
)

with tab_overview:
    st.subheader("Floor plan preview")
    if scenario_name == "Own Map":
        st.write("Choose a drawing tool, then click cells to paint them immediately. The black outer frame is fixed and represents the building boundary walls.")
        grid_col, edit_col = st.columns([4.2, 1.25])
        with edit_col:
            st.markdown("#### Drawing tools")
            tool_options = {
                "⬜ Walkable": "walkable",
                "⬛ Wall": "wall",
                "🟧 Critical": "critical",
                "🩷 Restricted": "restricted",
                "🔵 Camera point": "camera",
                "✖ Erase marker": "erase_camera",
            }
            selected_tool_label = st.radio(
                "Select a tool",
                list(tool_options.keys()),
                key="own_map_active_tool",
                label_visibility="collapsed",
            )
            active_tool = tool_options[selected_tool_label]
            st.caption("Select a tool once, then click any number of cells on the map. Each click applies the selected tool immediately.")
            st.markdown("---")
            st.markdown("#### Map summary")
            scenario = _own_map_scenario()
            st.metric("Grid dimensions", f'{scenario["grid"].shape[0]} × {scenario["grid"].shape[1]}')
            st.metric("Camera mounting points", len(scenario["candidates"]))
            st.metric("Critical cells", int((scenario["grid"] == 2).sum()))
            st.metric("Restricted cells", int((scenario["grid"] == 3).sum()))
            if len(scenario["candidates"]) == 0:
                st.warning("Add at least one blue camera marker before running an algorithm.")

        with grid_col:
            current_grid = st.session_state.own_map_grid
            current_candidates = st.session_state.own_map_candidates
            # Keep the map compact enough to fit the page while preserving equal cell sizes.
            cell_width = max(25, min(43, int(620 / current_grid.shape[1])))
            for row in range(current_grid.shape[0]):
                cell_columns = st.columns(current_grid.shape[1], gap="small")
                for col in range(current_grid.shape[1]):
                    is_boundary = (
                        row == 0 or col == 0 or
                        row == current_grid.shape[0] - 1 or
                        col == current_grid.shape[1] - 1
                    )
                    if is_boundary:
                        label = "⬛"
                    elif (row, col) in current_candidates:
                        label = "🔵"
                    else:
                        value = int(current_grid[row, col])
                        label = {0: "⬜", 1: "⬛", 2: "🟧", 3: "🩷"}.get(value, "⬜")

                    with cell_columns[col]:
                        clicked = st.button(
                            label,
                            key=f"own_cell_{row}_{col}",
                            help=("Fixed outer boundary wall" if is_boundary else f"Row {row}, column {col}"),
                            use_container_width=True,
                            disabled=is_boundary,
                        )
                        if clicked and not is_boundary:
                            grid = st.session_state.own_map_grid.copy()
                            candidates = set(st.session_state.own_map_candidates)
                            cell = (row, col)

                            if active_tool == "walkable":
                                grid[row, col] = 0
                                candidates.discard(cell)
                            elif active_tool == "wall":
                                grid[row, col] = 1
                                candidates.discard(cell)
                            elif active_tool == "critical":
                                grid[row, col] = 2
                                candidates.discard(cell)
                            elif active_tool == "restricted":
                                grid[row, col] = 3
                                candidates.discard(cell)
                            elif active_tool == "camera":
                                if grid[row, col] in (0, 2):
                                    candidates.add(cell)
                                else:
                                    st.warning("Camera points can only be placed on walkable or critical cells.")
                            elif active_tool == "erase_camera":
                                candidates.discard(cell)

                            st.session_state.own_map_grid = grid
                            st.session_state.own_map_candidates = candidates
                            st.rerun()

            st.caption("⬛ Boundary walls are fixed. Click interior cells to apply the currently selected drawing tool immediately. Camera markers are shown in blue.")

    else:
        left, right = st.columns([1.7, 1])
        with left:
            st.pyplot(draw_floorplan(scenario, fov=fov, max_range=max_range), use_container_width=True)
        with right:
            st.markdown("#### Map legend")
            st.markdown("""
            - ⬜ **White:** walkable area
            - ⬛ **Grey:** wall / obstruction
            - 🟧 **Orange:** high-priority area
            - 🩷 **Pink:** restricted / private area
            - 🔵 **Blue markers:** candidate camera mounting points
            """)
            st.markdown("#### Scenario details")
            st.metric("Grid dimensions", f'{scenario["grid"].shape[1]} × {scenario["grid"].shape[0]}')
            st.metric("Candidate mounting points", len(scenario["candidates"]))
            st.metric("Critical cells", int((scenario["grid"] == 2).sum()))
            st.metric("Restricted cells", int((scenario["grid"] == 3).sum()))
            st.caption("The sample layouts are illustrative 2D floor plans, not architectural drawings.")

with tab_single:
    st.subheader("Run one AI algorithm")
    algorithm = st.selectbox("Select algorithm", ["Backtracking", "Hill Climbing", "Simulated Annealing"])
    if algorithm == "Backtracking":
        st.caption("Systematically searches camera position/orientation combinations to find the best arrangement for this bounded candidate set.")
    elif algorithm == "Hill Climbing":
        st.caption("Repeatedly moves or rotates one camera and keeps changes that improve the objective score. It may stop at a local optimum.")
    else:
        st.caption("Uses a temperature schedule to sometimes accept worse moves early in the search, helping it escape local optima.")

    if st.button("▶ Run " + algorithm, type="primary", use_container_width=True):
        if not scenario["candidates"]:
            st.error("Add camera mounting points (blue markers) to the floor plan first.")
        elif camera_count > len(scenario["candidates"]):
            st.error("The number of cameras cannot exceed the available mounting points.")
        else:
            with st.spinner(f"Running {algorithm}..."):
                result = run_algorithm(
                    algorithm, scenario, int(camera_count), fov, max_range,
                    seed=42
                )
            st.session_state["single_result"] = result
            st.session_state["single_scenario"] = scenario_name
            st.session_state["single_map_signature"] = (scenario["grid"].tobytes(), tuple(scenario["candidates"]), int(camera_count), fov, max_range)

    result = st.session_state.get("single_result")
    if result and st.session_state.get("single_scenario") == scenario_name and st.session_state.get("single_map_signature") == (scenario["grid"].tobytes(), tuple(scenario["candidates"]), int(camera_count), fov, max_range):
        st.divider()
        st.markdown(f"### {result['algorithm']} result")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Weighted coverage", f"{result['coverage']:.1f}%")
        m2.metric("Objective score", f"{result['score']:.2f}")
        m3.metric("Execution time", f"{result['time_ms']:.1f} ms")
        m4.metric("States evaluated", f"{result['explored']:,}")
        st.pyplot(draw_floorplan(
            scenario, result=result, fov=fov, max_range=max_range
        ), use_container_width=True)
        st.markdown("**Selected camera placements**")
        placements = pd.DataFrame([
            {"Camera": i + 1, "Grid row": p[0], "Grid column": p[1], "Direction": f"{p[2]}°"}
            for i, p in enumerate(result["placements"])
        ])
        st.dataframe(placements, hide_index=True, use_container_width=True)
        st.caption(result["note"])

with tab_compare:
    st.subheader("Compare all three algorithms")
    st.write("All algorithms receive the same floor plan, camera count, field of view, range and scoring function.")
    if st.button("⚡ Compare All Three", type="primary", use_container_width=True):
        if not scenario["candidates"]:
            st.error("Add camera mounting points (blue markers) to the floor plan first.")
        elif camera_count > len(scenario["candidates"]):
            st.error("The number of cameras cannot exceed the available mounting points.")
        else:
            with st.spinner("Running the three algorithms on identical inputs..."):
                results = compare_algorithms(
                    scenario, int(camera_count), fov, max_range, seed=42
                )
            st.session_state["comparison_results"] = results
            st.session_state["comparison_scenario"] = scenario_name
            st.session_state["comparison_map_signature"] = (scenario["grid"].tobytes(), tuple(scenario["candidates"]), int(camera_count), fov, max_range)

    results = st.session_state.get("comparison_results")
    if results and st.session_state.get("comparison_scenario") == scenario_name and st.session_state.get("comparison_map_signature") == (scenario["grid"].tobytes(), tuple(scenario["candidates"]), int(camera_count), fov, max_range):
        df = pd.DataFrame([{
            "Algorithm": r["algorithm"],
            "Weighted coverage (%)": round(r["coverage"], 2),
            "Objective score": round(r["score"], 2),
            "Execution time (ms)": round(r["time_ms"], 2),
            "States evaluated": r["explored"],
            "Uncovered critical cells": r["uncovered_critical"],
            "Unnecessary overlap cells": r["overlap_cells"],
        } for r in results])
        st.dataframe(df, hide_index=True, use_container_width=True)

        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            fig = px.bar(df, x="Algorithm", y="Weighted coverage (%)",
                         title="Weighted coverage", text_auto=".1f",
                         color="Algorithm")
            fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        with chart_col2:
            fig = px.bar(df, x="Algorithm", y="Execution time (ms)",
                         title="Execution time", text_auto=".1f",
                         color="Algorithm")
            fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Visual comparison")
        cols = st.columns(3)
        for col, result in zip(cols, results):
            with col:
                st.markdown(f"**{result['algorithm']}**")
                st.pyplot(draw_floorplan(
                    scenario, result=result, fov=fov, max_range=max_range,
                    compact=True
                ), use_container_width=True)
                st.caption(f"Coverage {result['coverage']:.1f}% · Score {result['score']:.1f}")
        st.info("Backtracking is an exhaustive baseline for the configured candidate positions and camera count. The two stochastic/local-search methods are heuristic and are not guaranteed to find the global optimum.")
    else:
        st.info("Choose a floor plan and settings in the sidebar, then click **Compare All Three**.")

with tab_method:
    st.subheader("How CamSight works")
    st.markdown("""
    **Problem:** choose camera locations and directions that maximize weighted coverage while avoiding unnecessary overlap and respecting the map.

    **State representation:** a state is a list of camera placements. Each placement is `(row, column, direction_degrees)`.

    **Actions:** place a camera at a candidate mounting point and choose its viewing direction; local-search algorithms can change a camera's position or direction.

    **Constraints:** cameras can only use predefined mounting points; no two cameras share one point; walls block visibility; restricted cells are not counted as surveilled.

    **Evaluation function:**
    \\\[
    Score = 100 \\times WeightedCoverage - 3 \\times UnnecessaryOverlapCells
    \\\]
    Critical cells have weight 5; ordinary walkable cells have weight 1. Overlap in critical cells is not penalized.

    **Visibility model:** a cell is visible when it is within the maximum range, lies inside the camera's field-of-view cone, and has an unobstructed grid line of sight to the camera.
    """)
    st.markdown("#### Algorithms")
    st.markdown("""
    1. **Backtracking:** recursively enumerates combinations of distinct mounting points and their directions, evaluating complete configurations. This gives an exact result within the selected candidate set.
    2. **Hill Climbing:** starts from a valid arrangement and accepts a neighboring arrangement only when its score improves. It can get stuck in a local optimum.
    3. **Simulated Annealing:** explores neighbors and may accept a worse move with probability `exp(change / temperature)`. The temperature gradually decreases.
    """)
    st.markdown("#### Important limitations")
    st.markdown("""
    - This is a 2D simulation; it does not model camera height, lens distortion, lighting or 3D geometry.
    - Candidate mounting points and camera directions are discretized.
    - The wall model treats walls as opaque obstacles.
    - Hill Climbing and Simulated Annealing do not guarantee a global optimum.
    - The tool is a planning prototype, not a substitute for professional security design or privacy/legal review.
    """)

st.markdown("---")
st.caption("CamSight · Academic project prototype · Python + Streamlit")
