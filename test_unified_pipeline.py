
from src.pipeline import query_vehicle_manual


# ==========================================
# TEST 1: TORQUE EXTRACTION
# ==========================================

torque_query = (
    "What is the torque specification for the "
    "front brake caliper guide pin bolts "
    "of the 2014 Ford F-150?"
)

torque_result = query_vehicle_manual(torque_query)

print("\n===== TEST 1: TORQUE EXTRACTION =====")
import json

print(json.dumps(torque_result, indent=2))


# ==========================================
# TEST 2: FLUID CAPACITY EXTRACTION
# ==========================================

fluid_query = (
    "According to Section 206-03 Front Disc Brake, "
    "what is the brake fluid capacity for the "
    "2014 Ford F-150?"
)

fluid_result = query_vehicle_manual(fluid_query)

print("\n===== TEST 2: FLUID CAPACITY EXTRACTION =====")
import json

# Test 2: Print the fluid capacity result
print(json.dumps(fluid_result, indent=2))


# ==========================================
# TEST 3: PART NUMBER EXTRACTION
# ==========================================

part_query = (
    "What is the part number of the HCU "
    "(Hydraulic Control Unit) for the 2014 Ford F-150?"
)

part_result = query_vehicle_manual(part_query)

print("\n===== TEST 3: PART NUMBER EXTRACTION =====")
import json

print(json.dumps(part_result, indent=2))
