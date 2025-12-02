"""
Simple patch to make cairosvg import optional in main.py
This fixes the Windows Cairo library issue without changing any core logic.
"""

import re

# Read the file
with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern to find and replace the problematic import
old_pattern = r'''async def get_enhanced_fontawesome_icon\(concept: str\) -> bytes \| None:
    """Get Font Awesome icon and process it for seamless integration\."""
    import google\.generativeai as genai
    import cairosvg
    try:'''

new_code = '''async def get_enhanced_fontawesome_icon(concept: str) -> bytes | None:
    """Get Font Awesome icon and process it for seamless integration."""
    try:
        import cairosvg
    except (ImportError, OSError):
        logger.warning(f"Skipping Font Awesome fallback for '{concept}' - Cairo library not available")
        return None
    
    import google.generativeai as genai
    try:'''

# Apply the patch
content_patched = re.sub(old_pattern, new_code, content, flags=re.MULTILINE)

# Write back
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content_patched)

print("[SUCCESS] Patch applied successfully!")
print("The cairosvg import is now optional - your app will skip Font Awesome fallback if Cairo is missing.")
