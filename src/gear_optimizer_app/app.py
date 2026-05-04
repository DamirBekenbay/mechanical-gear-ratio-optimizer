import pandas as pd
import streamlit as st

from gear_optimizer.cli import GEAR_PRESETS, parse_teeth
from gear_optimizer.optimizer import beam_search, brute_force_search


def solution_to_row(rank, solution):
    gear_train = " x ".join(
        f"{pair.driven_teeth}/{pair.driver_teeth}"
        for pair in solution.train.pairs
    )

    return {
        "Rank": rank,
        "Gear train": gear_train,
        "Target ratio": round(solution.target_ratio, 6),
        "Actual ratio": round(solution.actual_ratio, 6),
        "Abs. error": round(solution.absolute_error, 6),
        "Error (%)": round(solution.relative_error_percent, 6),
        "Stages": solution.train.stages,
        "Total teeth": solution.train.teeth_count(),
    }


def build_results_dataframe(solutions):
    rows = []

    for rank, solution in enumerate(solutions, start=1):
        rows.append(solution_to_row(rank, solution))

    return pd.DataFrame(rows)


def run_search(
    target_ratio,
    teeth,
    algorithm,
    mode,
    max_stages,
    top_n,
    beam_width,
):
    if algorithm == "brute":
        return brute_force_search(
            target_ratio=target_ratio,
            teeth=teeth,
            max_stages=max_stages,
            top_n=top_n,
            mode=mode,
        )

    return beam_search(
        target_ratio=target_ratio,
        teeth=teeth,
        max_stages=max_stages,
        beam_width=beam_width,
        top_n=top_n,
        mode=mode,
    )


def main():
    st.set_page_config(
        page_title="Mechanical Gear Ratio Optimizer",
        page_icon="⚙️",
        layout="wide",
    )

    st.title("⚙️ Mechanical Gear Ratio Optimizer")
    st.write(
        "Find gear combinations for robots and mechanical systems by minimizing ratio error."
    )

    with st.sidebar:
        st.header("Input")

        target_ratio = st.number_input(
            "Target ratio",
            min_value=0.01,
            value=3.75,
            step=0.05,
        )

        algorithm = st.selectbox(
            "Algorithm",
            options=["beam", "brute"],
            index=0,
        )

        mode = st.selectbox(
            "Mode",
            options=["reduction", "overdrive", "any"],
            index=0,
        )

        preset = st.selectbox(
            "Gear preset",
            options=list(GEAR_PRESETS.keys()),
            index=list(GEAR_PRESETS.keys()).index("robot_common"),
        )

        use_custom_teeth = st.checkbox("Use custom teeth list")

        if use_custom_teeth:
            raw_teeth = st.text_input(
                "Custom teeth",
                value="8,10,12,16,20,24,30,36,40,60",
            )
            teeth = parse_teeth(raw_teeth)
        else:
            teeth = GEAR_PRESETS[preset]

        max_stages = st.slider(
            "Max stages",
            min_value=1,
            max_value=5,
            value=4,
        )

        top_n = st.slider(
            "Number of solutions",
            min_value=1,
            max_value=30,
            value=10,
        )

        beam_width = st.slider(
            "Beam width",
            min_value=10,
            max_value=1000,
            value=200,
            step=10,
            disabled=(algorithm != "beam"),
        )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Target ratio", f"{target_ratio:.3f}:1")
    col2.metric("Algorithm", algorithm)
    col3.metric("Mode", mode)
    col4.metric("Available gears", len(teeth))

    st.subheader("Available gear teeth")
    st.code(", ".join(str(value) for value in teeth))

    try:
        solutions = run_search(
            target_ratio=target_ratio,
            teeth=teeth,
            algorithm=algorithm,
            mode=mode,
            max_stages=max_stages,
            top_n=top_n,
            beam_width=beam_width,
        )

        df = build_results_dataframe(solutions)

        st.subheader("Best gear train solutions")
        st.dataframe(df, width="stretch")

        if not df.empty:
            best = solutions[0]

            st.subheader("Best solution explanation")
            st.write(
                f"The best solution has an actual ratio of **{best.actual_ratio:.6f}:1**, "
                f"with relative error **{best.relative_error_percent:.6f}%** "
                f"using **{best.train.stages} stage(s)**."
            )

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name="gear_solutions.csv",
                mime="text/csv",
            )

    except Exception as error:
        st.error(f"Input error: {error}")


if __name__ == "__main__":
    main()
