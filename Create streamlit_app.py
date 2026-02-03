# =========================================================
# OMEGA SWARM OS — Decentralized Agent-Based Swarm Simulation
# Research prototype (Python / Streamlit / Mesa)
# =========================================================

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import time

from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import MultiGrid

# -------------------------
# Streamlit base config
# -------------------------
st.set_page_config(
    page_title="OMEGA SWARM OS",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------
# Session state (CRITICAL)
# -------------------------
if "running" not in st.session_state:
    st.session_state.running = False

if "model" not in st.session_state:
    st.session_state.model = None

if "step" not in st.session_state:
    st.session_state.step = 0

if "fuel_history" not in st.session_state:
    st.session_state.fuel_history = []

# -------------------------
# Simple UI styling
# -------------------------
st.markdown(
    """
    <style>
    .main { background-color: #0e1117; color: #eaeaea; }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# Agent definition
# =========================================================
class BelazAgent(Agent):
    def __init__(self, unique_id, model, weight):
        super().__init__(unique_id, model)
        self.weight = weight
        self.is_heavy = weight > 220
        self.tire_temp = 35.0

    def step(self):
        if self.model.jamming_active:
            self.move_inertial()
        else:
            self.swarm_logic()

    def swarm_logic(self):
        neighbors = self.model.grid.get_neighbors(
            self.pos, moore=True, include_center=False
        )

        priority_yield = False
        for n in neighbors:
            if isinstance(n, BelazAgent):
                if (not self.is_heavy) and n.is_heavy:
                    priority_yield = True
                    break

        if not priority_yield:
            self.move_random()
            self.tire_temp += 0.4 if self.is_heavy else 0.15

    def move_inertial(self):
        self.move_random()

    def move_random(self):
        possible_steps = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False
        )
        self.model.grid.move_agent(self, self.random.choice(possible_steps))

# =========================================================
# Model definition
# =========================================================
class SwarmModel(Model):
    def __init__(self, n_agents, jamming):
        super().__init__()
        self.grid = MultiGrid(25, 25, torus=True)
        self.schedule = RandomActivation(self)
        self.jamming_active = jamming

        for i in range(n_agents):
            weight = self.random.randint(90, 450)
            agent = BelazAgent(i, self, weight)
            self.schedule.add(agent)
            self.grid.place_agent(
                agent,
                (self.random.randrange(25), self.random.randrange(25))
            )

    def step(self):
        self.schedule.step()

# =========================================================
# Sidebar controls
# =========================================================
with st.sidebar:
    st.header("Simulation Control")

    fleet_size = st.slider("Fleet size", 10, 100, 40)
    jamming_mode = st.checkbox("Degraded communication (jamming)", value=False)

    st.divider()

    if st.button("Initialize simulation"):
        st.session_state.model = SwarmModel(fleet_size, jamming_mode)
        st.session_state.running = True
        st.session_state.step = 0
        st.session_state.fuel_history = []

    if st.button("Stop simulation"):
        st.session_state.running = False

# =========================================================
# Main view
# =========================================================
st.title("OMEGA SWARM OS")
st.write(
    "Decentralized agent-based swarm coordination under degraded communication."
)

map_col, stats_col = st.columns([2, 1])

# =========================================================
# Simulation loop (SAFE for Streamlit)
# =========================================================
if st.session_state.running and st.session_state.model is not None:
    model = st.session_state.model

    with map_col:
        st.subheader("Swarm state")

        fig, ax = plt.subplots(figsize=(6, 6))
        ax.set_facecolor("#111111")

        xs = []
        ys = []
        colors = []
        sizes = []

        for agent in model.schedule.agents:
            xs.append(agent.pos[0])
            ys.append(agent.pos[1])
            colors.append("red" if agent.is_heavy else "cyan")
            sizes.append(200 if agent.is_heavy else 80)

        ax.scatter(xs, ys, c=colors, s=sizes, alpha=0.8)
        ax.set_xticks([])
        ax.set_yticks([])
        st.pyplot(fig)
        plt.close(fig)

    with stats_col:
        st.subheader("System metrics")

        base_efficiency = 22.0 if not jamming_mode else 15.0
        current_fuel = base_efficiency + st.session_state.step * 0.05
        st.session_state.fuel_history.append(current_fuel)

        st.metric(
            "Fuel efficiency",
            f"{current_fuel:.2f} %",
            "+0.05 % / step"
        )

        avg_tire_temp = np.mean(
            [a.tire_temp for a in model.schedule.agents]
        )
        st.metric(
            "Average tire temperature",
            f"{avg_tire_temp:.1f} °C"
        )

        st.area_chart(st.session_state.fuel_history)

    # advance simulation
    model.step()
    st.session_state.step += 1

    time.sleep(0.1)
    st.experimental_rerun()

# =========================================================
# Footer
# =========================================================
st.divider()
st.caption(
    "Research prototype. Agent-based modeling. Grade 10 project."
                  )
      
