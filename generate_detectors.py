import os
import xml.etree.ElementTree as ET

# -------------------------
# Project path
# -------------------------
project_path = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main"
net_file = os.path.join(project_path, "map.net.xml")            # Your SUMO network
output_add_file = os.path.join(project_path, "RL_fixed.add.xml")  # Output additional file

# -------------------------
# Parameters
# -------------------------
detector_length = 30     # Length of detector in meters
detector_pos = 50        # Position from the start of the lane
detector_freq = 1        # Update frequency in seconds
max_detectors = 500      # Max detectors to create

# -------------------------
# Parse the network and get lanes
# -------------------------
net_tree = ET.parse(net_file)
net_root = net_tree.getroot()

all_lanes = []

for edge in net_root.findall("edge"):
    for lane in edge.findall("lane"):
        lane_id = lane.attrib["id"]
        all_lanes.append(lane_id)

if len(all_lanes) > max_detectors:
    print(f"Too many lanes ({len(all_lanes)}), only using first {max_detectors}")
    all_lanes = all_lanes[:max_detectors]

# -------------------------
# Create additional file
# -------------------------
additional = ET.Element("additional")

for i, lane_id in enumerate(all_lanes):
    detector = ET.SubElement(additional, "laneAreaDetector")
    detector.attrib = {
        "id": f"det_{i}",
        "lane": lane_id,
        "pos": str(detector_pos),
        "length": str(detector_length),
        "freq": str(detector_freq)
    }

# -------------------------
# Write to XML
# -------------------------
tree = ET.ElementTree(additional)
tree.write(output_add_file, encoding="UTF-8", xml_declaration=True)

print(f"✅ Generated {output_add_file} with {len(all_lanes)} detectors")
