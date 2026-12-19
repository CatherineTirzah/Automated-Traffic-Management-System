# -------------------------
# TRAFFIC SIMULATOR RL SCRIPT (AGGREGATED DETECTORS & DYNAMIC LANES)
# -------------------------

import os
import sys
import random
import socket
import numpy as np
import matplotlib.pyplot as plt
import xml.etree.ElementTree as ET
import traci

# -------------------------
# Project paths
# -------------------------
project_path = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main"
os.chdir(project_path)

sumoConfig = os.path.join(project_path, "RL.sumocfg")
RL_add_file = os.path.join(project_path, "RL_fixed.add.xml")  # fixed aggregated detectors

# -------------------------
# Function to find free TraCI port
# -------------------------
def find_free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 0))  # OS selects a free port
    port = s.getsockname()[1]
    s.close()
    return port

TRACI_PORT = find_free_port()
print("Using free TraCI port:", TRACI_PORT)

# -------------------------
# SUMO path check
# -------------------------
if 'SUMO_HOME' not in os.environ:
    sys.exit("Please declare SUMO_HOME environment variable")
sys.path.append(os.path.join(os.environ['SUMO_HOME'], 'tools'))

sumoBinary = r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo-gui.exe"

sumoCmd = [
    sumoBinary,
    "-c", sumoConfig,
    "--step-length", "0.1",
    "--remote-port", str(TRACI_PORT),
    "--additional-files", RL_add_file
]

# -------------------------
# RL Parameters
# -------------------------
TOTAL_STEPS = 10000
ALPHA = 0.1
GAMMA = 0.9
EPSILON = 0.1
ACTIONS = [0, 1]  # 0 = do nothing, 1 = switch phase
MIN_GREEN_STEPS = 100
last_switch_step = -MIN_GREEN_STEPS
Q_table = {}

# -------------------------
# Load detectors dynamically from additional file
# -------------------------
def load_detectors(xml_file, max_detectors=500):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    all_lanes = [det.attrib["lane"] for det in root.findall("laneAreaDetector")]
    if len(all_lanes) > max_detectors:
        print(f"Too many detectors ({len(all_lanes)}), using first {max_detectors}")
        all_lanes = all_lanes[:max_detectors]
    return all_lanes

detectors = load_detectors(RL_add_file)
print(f"Using {len(detectors)} aggregated detectors")

# -------------------------
# Start SUMO with TraCI
# -------------------------
traci.start(sumoCmd)
tls_ids = traci.trafficlight.getIDList()
if not tls_ids:
    sys.exit("❌ No traffic lights found!")
traffic_light_id = tls_ids[0]
print("Using traffic light:", traffic_light_id)

# -------------------------
# Helper functions
# -------------------------
def get_max_Q_value(state):
    if state not in Q_table:
        Q_table[state] = np.zeros(len(ACTIONS))
    return np.max(Q_table[state])

def get_reward(state):
    return -float(sum(state[:-1]))  # negative total queue

def get_queue_length(detector_id):
    return traci.lanearea.getLastStepVehicleNumber(detector_id)

def get_current_phase():
    return traci.trafficlight.getPhase(traffic_light_id)

def get_state():
    q = [get_queue_length(d) for d in detectors]
    current_phase = get_current_phase()
    return tuple(q + [current_phase])

def apply_action(action, step):
    global last_switch_step
    if action == 0:
        return
    if step - last_switch_step >= MIN_GREEN_STEPS:
        program = traci.trafficlight.getAllProgramLogics(traffic_light_id)[0]
        next_phase = (get_current_phase() + 1) % len(program.phases)
        traci.trafficlight.setPhase(traffic_light_id, next_phase)
        last_switch_step = step

def update_Q_table(state, action, reward, new_state):
    if state not in Q_table:
        Q_table[state] = np.zeros(len(ACTIONS))
    old_q = Q_table[state][action]
    future_q = get_max_Q_value(new_state)
    Q_table[state][action] = old_q + ALPHA * (reward + GAMMA * future_q - old_q)

def get_action(state):
    if random.random() < EPSILON:
        return random.choice(ACTIONS)
    if state not in Q_table:
        Q_table[state] = np.zeros(len(ACTIONS))
    return int(np.argmax(Q_table[state]))

# -------------------------
# RL Simulation Loop
# -------------------------
step_history, reward_history, queue_history = [], [], []
cumulative_reward = 0.0

print("\n== Starting RL Simulation with Aggregated Detectors ==")
for step in range(TOTAL_STEPS):
    state = get_state()
    action = get_action(state)
    apply_action(action, step)
    traci.simulationStep()
    new_state = get_state()
    reward = get_reward(new_state)
    cumulative_reward += reward
    update_Q_table(state, action, reward, new_state)

    step_history.append(step)
    reward_history.append(cumulative_reward)
    queue_history.append(sum(new_state[:-1]))

    if step % 100 == 0:
        print(f"Step {step}, Reward: {reward:.2f}, Cumulative: {cumulative_reward:.2f}")

# -------------------------
# Visualization
# -------------------------
plt.figure(figsize=(10,6))
plt.plot(step_history, reward_history, label="Cumulative Reward")
plt.xlabel("Step")
plt.ylabel("Cumulative Reward")
plt.legend()
plt.grid(True)
plt.show()

plt.figure(figsize=(10,6))
plt.plot(step_history, queue_history, label="Total Queue")
plt.xlabel("Step")
plt.ylabel("Queue Length")
plt.legend()
plt.grid(True)
plt.show()

# -------------------------
# Close SUMO
# -------------------------
traci.close()
print("✅ Simulation completed")
