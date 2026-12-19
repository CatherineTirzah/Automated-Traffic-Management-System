import xml.etree.ElementTree as ET

# Paths to your files
network_file = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main\map.net.xml"

detector_file = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main\RL_fixed.add.xml"
output_file = r"D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main\RL_fixed_corrected_auto.add.xml"

# Load network lanes
net_tree = ET.parse(network_file)
net_root = net_tree.getroot()
network_lanes = set()
for lane in net_root.findall("lane"):
    network_lanes.add(lane.attrib['id'])

# Load detectors
det_tree = ET.parse(detector_file)
det_root = det_tree.getroot()

fixed_count = 0

for detector in det_root.findall(".//inductionLoop"):  # change to your detector type if needed
    lane_id = detector.attrib['lane']
    if lane_id not in network_lanes:
        # Try to find a closest match by removing trailing indices after '_'
        base_id = lane_id.split('_')[0]
        matches = [l for l in network_lanes if l.startswith(base_id)]
        if matches:
            new_lane = matches[0]  # pick first match
            print(f"Fixing detector {detector.attrib['id']}: {lane_id} -> {new_lane}")
            detector.set('lane', new_lane)
            fixed_count += 1
        else:
            print(f"No match found for detector {detector.attrib['id']} lane {lane_id}")

# Save corrected detector file
det_tree.write(output_file, encoding="UTF-8", xml_declaration=True)
print(f"\nDone! {fixed_count} detectors were corrected.")
print(f"Corrected detector file saved as: {output_file}")
