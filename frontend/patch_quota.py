"""
Simple patch to fix hardcoded quota limit in frontend
"""

import re

# Read the file
with open('src/App.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the hardcoded '3' with dynamic quota.limit
old_text = "You have used all 3 diagrams for today. Your quota will reset in 24 hours."
new_text = "You have used all {quota?.limit || 20} diagrams for today. Your quota will reset in 24 hours."

content = content.replace(old_text, new_text)

# Also fix the remainingDiagrams calculation
old_calc = "const remainingDiagrams = quota ? (3 - quota.diagramCount) : 3;"
new_calc = "const remainingDiagrams = quota ? quota.remaining : 20;"

content = content.replace(old_calc, new_calc)

# Write back
with open('src/App.js', 'w', encoding='utf-8') as f:
    f.write(content)

print("[SUCCESS] Frontend quota display fixed!")
print("Changed hardcoded '3' to use dynamic quota.limit value")
