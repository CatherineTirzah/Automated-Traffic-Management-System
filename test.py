# -------------------------
# DYNAMIC VEHICLE TYPES AND RANDOM TRIPS GENERATOR
# -------------------------

import os
import subprocess
import sys

# -------------------------
# Project path
# -------------------------
project_path = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main"
os.chdir(project_path)

# SUMO_HOME check
if 'SUMO_HOME' not in os.environ:
    sys.exit("Please set SUMO_HOME environment variable")

sumo_tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
randomTrips_script = os.path.join(sumo_tools, 'randomTrips.py')

# -------------------------
# 1. Generate vehicle_types.add.xml
# -------------------------
vehicle_types_file = os.path.join(project_path, "vehicle_types.add.xml")
vehicle_types_content = """<additional>
    <vType id="car" vClass="passenger" accel="2.6" decel="4.5" length="5.0" minGap="2.5" maxSpeed="13.9" color="1,0,0"/>
    <vType id="bus" vClass="bus" accel="1.2" decel="2.5" length="12.0" minGap="3.0" maxSpeed="12.0" color="0,0,1"/>
    <vType id="truck" vClass="truck" accel="1.0" decel="2.0" length="18.0" minGap="3.5" maxSpeed="10.0" color="0,1,0"/>
</additional>"""

with open(vehicle_types_file, "w") as f:
    f.write(vehicle_types_content)

print(f"✅ Generated vehicle types file: {vehicle_types_file}")

# -------------------------
# 2. Generate map.rou.xml using randomTrips
# -------------------------
net_file = os.path.join(project_path, "map.net.xml")
route_file = os.path.join(project_path, "map.rou.xml")
num_trips = 2000  # Change this number as needed

command = [
    sys.executable,  # Python interpreter
    randomTrips_script,
    "-n", net_file,
    "-o", route_file,
    "-r", str(num_trips),
    "--additional-files", vehicle_types_file,  # include custom vehicle types
    "--trip-attributes", "departLane='best' departSpeed='max'"
]

print("\n== Generating random trips, this may take a while ==")
subprocess.run(command, check=True)
print(f"✅ Generated random trips file: {route_file}")
