
from src.ingestion.cleaner import clean_text

sample_text = """
    z Verify the customer concern.

    z Front wheel bearing(s).

    The stabilizer bar must be inspected.

    Part Number: W715/82
    Torque: 85 Nm
"""

cleaned = clean_text(sample_text)

print(cleaned)

# Suspected bullet markers should be removed
assert "z Verify" not in cleaned
assert "z Front" not in cleaned

# Legitimate technical words must survive
assert "stabilizer bar" in cleaned

# Technical specifications must survive
assert "W715/82" in cleaned
assert "85 Nm" in cleaned

print("\nAll artifact-removal checks passed!")
