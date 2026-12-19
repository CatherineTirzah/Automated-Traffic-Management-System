import xml.etree.ElementTree as ET
import os

project_path = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main"

net_file = os.path.join(project_path, "map.net.xml")
add_file = os.path.join(project_path, "RL.add.xml")
fixed_add_file = os.path.join(project_path, "RL_fixed.add.xml")

# Parse net.xml to get lane lengths
lane_lengths = {}
tree = ET.parse(net_file)
root = tree.getroot()

for lane in root.findall(".//lane"):
    lane_id = lane.get("id")
    length = float(lane.get("length"))
    lane_lengths[lane_id] = length

# Parse RL.add.xml and fix detector positions
tree_add = ET.parse(add_file)
root_add = tree_add.getroot()

for detector in root_add.findall(".//laneAreaDetector"):
    lane = detector.get("lane")
    pos = float(detector.get("pos"))

    if lane in lane_lengths:
        max_len = lane_lengths[lane]
        if pos >= max_len:
            new_pos = max_len - 1 if max_len > 1 else 0
            print(f"Fixing {detector.get('id')}: {pos} -> {new_pos}")
            detector.set("pos", str(new_pos))

# Save fixed file
tree_add.write(fixed_add_file)
print(f"✅ Fixed RL.add.xml saved as {fixed_add_file}")
