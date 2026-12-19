import xml.etree.ElementTree as ET

# Path to your .add.xml file
file_path = r'D:\CCP 2025 5th sem\TRAFFIC MANAGEMENT SYS\traffic_sim_durai\traffic_simulator-main\RL_fixed.add.xml'

# Parse XML
tree = ET.parse(file_path)
root = tree.getroot()

# Loop through all laneAreaDetector elements
for detector in root.findall('laneAreaDetector'):
    if 'file' not in detector.attrib:
        # Add a default file attribute, you can change the value if needed
        detector.set('file', 'detectors_output.xml')

# Save the modified XML
tree.write(file_path)
print("Added missing 'file' attributes to laneAreaDetector elements.")
