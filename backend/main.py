import uvicorn
from fastapi import FastAPI, HTTPException, Query
# --- NEW: Import CORSMiddleware ---
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field


import io
import logging
import tempfile
import os
import requests
import json
import time
import re
import base64
import html
from PIL import Image


# You will need to install these dependencies: pip install cairosvg httpx python-pptx pillow

import httpx

import asyncio
import traceback

# --- Application Setup ---
app = FastAPI(
    title="Ultimate Creative Diagram API",
    description="Generates stunning, seamless diagrams with perfectly integrated logos and professional styling.",
    version="11.0.0 (Advanced Visuals)",
)

# --- NEW: Add CORS Middleware ---
# This allows web applications from any origin to access your API.
# For production, you might want to restrict this to specific domains.

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://diagramcreationtool.netlify.app",
    ],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)



# --- Configuration & Setup ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
IMAGE_CACHE_DIR = "image_cache"
PROCESSED_CACHE_DIR = "processed_cache"
os.makedirs(IMAGE_CACHE_DIR, exist_ok=True)
os.makedirs(PROCESSED_CACHE_DIR, exist_ok=True)
HTTP_CLIENT = httpx.AsyncClient(timeout=45.0)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- Pydantic Models ---
class DiagramRequest(BaseModel):
    description: str = Field(..., min_length=10, max_length=4000, description="The detailed workflow.")

# --- Image Processing Functions ---
def remove_background_and_clean(image_path: str, target_size: tuple = (120, 120)) -> str:
    """Remove background, borders, and clean up the image for seamless integration."""
    try:
        with Image.open(image_path) as img:
            # Convert to RGBA if not already
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # Remove white/light backgrounds
            img = remove_white_background(img)
            
            # Remove any existing borders/frames
            img = remove_borders(img)
            
            # Enhance and clean the logo
            img = enhance_logo_quality(img)
            
            # Resize while maintaining aspect ratio
            img = resize_with_padding(img, target_size)
            
            # Create processed filename
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            processed_path = os.path.join(PROCESSED_CACHE_DIR, f"{base_name}_processed.png")
            
            # Save with high quality
            img.save(processed_path, "PNG", optimize=True, quality=95)
            logger.info(f"Processed and saved clean logo to: {processed_path}")
            return processed_path
            
    except Exception as e:
        logger.error(f"Error processing image {image_path}: {e}")
        return image_path  # Return original if processing fails

def remove_white_background(img: Image.Image, threshold: int = 240) -> Image.Image:
    """Remove white and light gray backgrounds."""
    import numpy as np
    data = np.array(img)
    
    # Create mask for pixels that are close to white
    if len(data.shape) == 3:
        # RGB image
        mask = np.all(data[:, :, :3] > threshold, axis=2)
    else:
        # Grayscale
        mask = data > threshold
    
    # Set transparent where background is white-ish
    if img.mode == 'RGBA':
        data[mask] = [255, 255, 255, 0]  # Fully transparent
    
    return Image.fromarray(data, img.mode)

def remove_borders(img: Image.Image, border_threshold: int = 10) -> Image.Image:
    """Remove any borders or frames around the logo."""
    import numpy as np
    # Convert to array for processing
    data = np.array(img)
    
    # Find the bounding box of non-transparent pixels
    if img.mode == 'RGBA':
        alpha = data[:, :, 3]
        coords = np.column_stack(np.where(alpha > 0))
        
        if len(coords) > 0:
            y_min, x_min = coords.min(axis=0)
            y_max, x_max = coords.max(axis=0)
            
            # Add small padding to avoid cutting the logo
            padding = 2
            y_min = max(0, y_min - padding)
            x_min = max(0, x_min - padding)
            y_max = min(img.height, y_max + padding)
            x_max = min(img.width, x_max + padding)
            
            # Crop to the content area
            img = img.crop((x_min, y_min, x_max, y_max))
    
    return img

def enhance_logo_quality(img: Image.Image) -> Image.Image:
    """Enhance the logo for better visual quality."""
    from PIL import ImageEnhance
    # Sharpen the image slightly
    enhancer = ImageEnhance.Sharpness(img)
    img = enhancer.enhance(1.2)
    
    # Increase contrast slightly
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.1)
    
    # Ensure colors are vibrant
    enhancer = ImageEnhance.Color(img)
    img = enhancer.enhance(1.1)
    
    return img

def resize_with_padding(img: Image.Image, target_size: tuple) -> Image.Image:
    """Resize image while maintaining aspect ratio and adding transparent padding."""
    # Calculate scaling factor
    scale = min(target_size[0] / img.width, target_size[1] / img.height)
    new_width = int(img.width * scale)
    new_height = int(img.height * scale)
    
    # Resize the image
    img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Create new image with target size and transparent background
    result = Image.new('RGBA', target_size, (255, 255, 255, 0))
    
    # Center the resized image
    x_offset = (target_size[0] - new_width) // 2
    y_offset = (target_size[1] - new_height) // 2
    
    result.paste(img_resized, (x_offset, y_offset), img_resized if img_resized.mode == 'RGBA' else None)
    
    return result

async def create_custom_icon_with_ai(concept: str, style: str = "minimal") -> bytes | None:
    """Generate a clean, minimal icon using AI with specific styling instructions."""
    try:
        logger.info(f"Generating custom minimal icon for: '{concept}'")
        # NOTE: The following URL is an example and might need adjustment based on the actual Imagen API endpoint.
        # This example uses a hypothetical Imagen 3 endpoint structure.
        api_url = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-002:predict?key={GEMINI_API_KEY}"
        
        # --- UPDATED: Enhanced prompt for seamless integration AND contextual relevance ---
        if style == "minimal":
            prompt = f"""
            Create a single, ultra-minimal, vector-style icon for a professional tech architecture diagram.
            The concept to represent is: '{concept}'.
            **Instructions:**
            - Use simple, clean, geometric shapes.
            - Use solid, flat colors. Two to three colors maximum.
            - **Crucially, the icon's design must visually represent the concept of '{concept}'.**
            - Absolutely no borders, no text, no shadows, no gradients.
            - The background MUST be transparent.
            - Output a perfect square icon.
            """
        elif style == "modern":
            prompt = f"A modern, professional icon for '{concept}'. Clean lines, contemporary design, tech industry standard. Flat design with subtle depth. No borders, transparent background, optimized for diagrams."
        else:
            prompt = f"A professional, clean logo icon for '{concept}'. Minimal design, no background, no borders, optimized for integration in technical diagrams."
        
        payload = {
            "instances": [{"prompt": prompt}],
            "parameters": {
                "sampleCount": 1,
                "aspectRatio": "1:1",
                "safetyFilterLevel": "block_few",
                "personGeneration": "dont_allow"
            }
        }
        
        response = await HTTP_CLIENT.post(api_url, json=payload)
        response.raise_for_status()
        result = response.json()
        
        if result.get("predictions"):
            b64_data = result["predictions"][0]["bytesBase64Encoded"]
            return base64.b64decode(b64_data)
        else:
            raise ValueError("Imagen API response did not contain predictions.")
            
    except Exception as e:
        logger.error(f"Custom icon generation failed for '{concept}': {e}")
        return None

def create_geometric_fallback_icon(label: str, node_id: str) -> str:
    """Creates a simple geometric icon as a last resort."""
    from PIL import ImageDraw
    path = os.path.join(PROCESSED_CACHE_DIR, f"fallback_{node_id}.png")
    img = Image.new('RGBA', (120, 120), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    # Simple hash to get a color
    hash_val = hash(node_id)
    r = (hash_val & 0xFF0000) >> 16
    g = (hash_val & 0x00FF00) >> 8
    b = hash_val & 0x0000FF
    
    # Draw a shape
    if len(label) % 2 == 0:
        draw.rectangle([15, 15, 105, 105], fill=(r, g, b, 255))
    else:
        draw.ellipse([15, 15, 105, 105], fill=(r, g, b, 255))
        
    img.save(path, "PNG")
    return path

# --- Helper Functions ---
def get_image_from_cache(name: str, processed: bool = False) -> str | None:
    sanitized_name = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    
    if processed:
        local_path = os.path.join(PROCESSED_CACHE_DIR, f"{sanitized_name}_processed.png")
    else:
        local_path = os.path.join(IMAGE_CACHE_DIR, f"{sanitized_name}.png")
    
    if os.path.exists(local_path):
        logger.info(f"Image '{name}' found in cache at {local_path}.")
        return local_path
    return None

def save_image_to_cache(name: str, image_data: bytes, processed: bool = False) -> str:
    sanitized_name = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    
    if processed:
        local_path = os.path.join(PROCESSED_CACHE_DIR, f"{sanitized_name}_processed.png")
    else:
        local_path = os.path.join(IMAGE_CACHE_DIR, f"{sanitized_name}.png")
    
    with open(local_path, "wb") as f:
        f.write(image_data)
    logger.info(f"Successfully saved image for '{name}' to {local_path}")
    return local_path

# --- NEW: Advanced Logo Provider Configuration ---
# Logo.dev publishable token (safe for client or server-side CDN usage)
LOGO_DEV_TOKEN = os.getenv("LOGO_DEV_TOKEN", "pk_X-1ZO13GSgeOoUrIuJ6GMQ")
# Brandfetch is a high-quality alternative, enable if you get an API key
BRANDFETCH_API_KEY = os.getenv("BRANDFETCH_API_KEY", "")
# Clearbit is deprecated but can be a final fallback
CLEARBIT_ENABLED = True

# Common company name -> domain overrides to improve hit-rate
COMPANY_DOMAIN_OVERRIDES = {
    "google": "google.com",
    "microsoft": "microsoft.com",
    "aws": "amazon.com",
    "amazon": "amazon.com",
    "openai": "openai.com",
    "meta": "meta.com",
    "facebook": "meta.com",
    "oracle": "oracle.com",
    "ibm": "ibm.com",
    "snowflake": "snowflake.com",
    "datadog": "datadoghq.com",
}

# --- NEW: Intelligent Logo Fetching Logic ---

def guess_company_domain(company_name: str) -> str:
    """Guess a company's domain from its name, with overrides."""
    name_key = re.sub(r'[^a-z0-9]+', '', company_name.lower())
    if name_key in COMPANY_DOMAIN_OVERRIDES:
        return COMPANY_DOMAIN_OVERRIDES[name_key]
    return f"{name_key}.com"

async def fetch_logo_from_brandfetch(domain: str) -> bytes | None:
    """Fetch logo via Brandfetch API (high quality)."""
    import cairosvg
    if not BRANDFETCH_API_KEY:
        return None
    try:
        headers = {"Authorization": f"Bearer {BRANDFETCH_API_KEY}"}
        # This endpoint retrieves the highest quality logo, preferring SVG
        url = f"https://api.brandfetch.io/v2/brands/{domain}"
        r = await HTTP_CLIENT.get(url, headers=headers, follow_redirects=True)
        if r.status_code == 200:
            brand_data = r.json()
            # Prioritize SVG icon format for best quality, then fall back
            for image_info in brand_data.get("logos", []):
                for format_info in image_info.get("formats", []):
                    if format_info.get("format") == "svg" and format_info.get("src"):
                        svg_url = format_info["src"]
                        svg_res = await HTTP_CLIENT.get(svg_url)
                        if svg_res.status_code == 200:
                           # Convert SVG to PNG for consistent processing
                           return cairosvg.svg2png(bytestring=svg_res.content, output_width=256)
            # If no SVG, try the first available PNG
            for image_info in brand_data.get("logos", []):
                    for format_info in image_info.get("formats", []):
                        if format_info.get("format") == "png" and format_info.get("src"):
                            png_url = format_info["src"]
                            png_res = await HTTP_CLIENT.get(png_url)
                            if png_res.status_code == 200:
                                return png_res.content
    except Exception as e:
        logger.warning(f"Brandfetch lookup for {domain} failed: {e}")
    return None

async def fetch_logo_from_logodev(domain: str) -> bytes | None:
    """Fetch logo from Logo.dev image CDN."""
    if not LOGO_DEV_TOKEN:
        return None
    try:
        url = f"https://img.logo.dev/{domain}?token={LOGO_DEV_TOKEN}&size=256&format=png"
        r = await HTTP_CLIENT.get(url, follow_redirects=True)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image/") and len(r.content) > 800:
            return r.content
    except Exception:
        pass
    return None

async def fetch_logo_from_clearbit(domain: str) -> bytes | None:
    """Fetch logo from Clearbit public endpoint (deprecated fallback)."""
    if not CLEARBIT_ENABLED:
        return None
    try:
        url = f"https://logo.clearbit.com/{domain}"
        r = await HTTP_CLIENT.get(url, follow_redirects=True)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image/") and len(r.content) > 800:
            return r.content
    except Exception:
        pass
    return None

async def fetch_best_company_logo(company_name: str) -> bytes | None:
    """Try Brandfetch -> Logo.dev -> Clearbit to find the best logo."""
    domain = guess_company_domain(company_name)
    logger.info(f"Searching for logo for '{company_name}' with domain '{domain}'")
    
    # Prioritized search order for best quality
    logo_data = await fetch_logo_from_brandfetch(domain)
    if logo_data:
        logger.info(f"✅ Found high-quality logo on Brandfetch for {domain}")
        return logo_data
        
    logo_data = await fetch_logo_from_logodev(domain)
    if logo_data:
        logger.info(f"✅ Found logo on Logo.dev for {domain}")
        return logo_data
        
    logo_data = await fetch_logo_from_clearbit(domain)
    if logo_data:
        logger.info(f"✅ Found logo on Clearbit for {domain}")
        return logo_data
        
    logger.warning(f"❌ Could not find any logo for {company_name}")
    return None

async def get_enhanced_fontawesome_icon(concept: str) -> bytes | None:
    """Get Font Awesome icon and process it for seamless integration."""
    import google.generativeai as genai
    import cairosvg
    try:
        logger.info(f"Fallback: Getting enhanced Font Awesome icon for '{concept}'")
        genai.configure(api_key=GEMINI_API_KEY)
        text_model = genai.GenerativeModel('gemini-2.0-flash')
        prompt = f"Give me a single, best-fit Font Awesome (v6, solid) icon name for the concept: '{concept}'. Your answer must be only the icon name, e.g., 'database' or 'network-wired'."
        response = await text_model.generate_content_async(prompt)
        icon_name = response.text.strip()

        logger.info(f"Attempting to download Font Awesome icon: '{icon_name}'")
        url = f"https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/svgs/solid/{icon_name}.svg"
        svg_response = await HTTP_CLIENT.get(url)
        
        if svg_response.status_code == 200:
            # Convert SVG to PNG with transparent background
            png_data = cairosvg.svg2png(
                bytestring=svg_response.content,
                output_width=120,
                output_height=120,
                background_color="transparent"
            )
            
            # Further process the icon for seamless integration
            temp_path = os.path.join(IMAGE_CACHE_DIR, f"temp_{icon_name}.png")
            with open(temp_path, "wb") as f:
                f.write(png_data)
            
            processed_path = remove_background_and_clean(temp_path)
            
            # Read the processed image
            with open(processed_path, "rb") as f:
                processed_data = f.read()
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
            return processed_data
        else:
            logger.warning(f"Could not download Font Awesome icon '{icon_name}'. Status: {svg_response.status_code}")
            return None
    except Exception as e:
        logger.error(f"Error in enhanced Font Awesome fallback for '{concept}': {e}")
        return None

def create_editable_ppt_from_graph_data(nodes, edges, clusters, image_path_map, dot_code: str) -> bytes:
    """Creates an editable PowerPoint presentation with seamlessly integrated logos."""
    import graphviz
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.dml.color import RGBColor
    logger.info("Generating editable PPTX with seamless logo integration...")
    try:
        source = graphviz.Source(dot_code, engine='dot')
        plain_layout = source.pipe(format='plain').decode('utf-8')
    except Exception as e:
        logger.error(f"Failed to get layout from Graphviz for PPTX: {e}")
        png_bytes = render_graphviz_diagram(dot_code)
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.shapes.add_picture(io.BytesIO(png_bytes), Inches(0.5), Inches(0.5), height=Inches(6.5))
        ppt_stream = io.BytesIO()
        prs.save(ppt_stream)
        ppt_stream.seek(0)
        return ppt_stream.getvalue()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Set a clean background
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(248, 250, 252)  # Very light gray
    
    lines = plain_layout.split('\n')
    graph_info = lines[0].split()
    dpi = 72.0
    graph_width_pt = float(graph_info[2])
    graph_height_pt = float(graph_info[3])
    
    slide_width_pt = prs.slide_width.pt
    slide_height_pt = prs.slide_height.pt
    
    scale_x = slide_width_pt / graph_width_pt
    scale_y = slide_height_pt / graph_height_pt
    scale = min(scale_x, scale_y) * 0.9

    offset_x = (slide_width_pt - (graph_width_pt * scale)) / 2
    offset_y = (slide_height_pt - (graph_height_pt * scale)) / 2

    def transform(x_pt, y_pt, w_pt=0, h_pt=0):
        new_x = (x_pt * scale) + offset_x - (w_pt * scale / 2)
        new_y = slide_height_pt - ((y_pt * scale) + offset_y) - (h_pt * scale / 2)
        return Inches(new_x / dpi), Inches(new_y / dpi)

    node_data_map = {node['id']: node for node in nodes}

    # Add edges first (so they appear behind nodes)
    for line in lines:
        parts = line.split()
        if len(parts) >= 6 and parts[0] == 'edge':
            # Draw connection lines manually for better control
            pass  # Could implement custom edge drawing here

    # Add nodes with seamless logo integration
    for line in lines:
        parts = line.split()
        if not parts or parts[0] != 'node':
            continue
        
        node_id = parts[1].strip('"')
        x_pt, y_pt = float(parts[2]), float(parts[3])
        w_pt, h_pt = float(parts[4]), float(parts[5])
        
        tx, ty = transform(x_pt, y_pt, w_pt, h_pt)
        tw, th = Inches(w_pt * scale / dpi), Inches(h_pt * scale / dpi)
        
        node_label = node_data_map.get(node_id, {}).get('label', '')

        if node_id in image_path_map:
            # Create a rounded rectangle background for the node
            shape = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, tx, ty, tw, th
            )
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor(255, 255, 255)  # White background
            shape.line.color.rgb = RGBColor(226, 232, 240)  # Light border
            shape.line.width = Pt(1)
            
            # Add the processed logo (now seamless)
            logo_size = min(tw * 0.6, th * 0.4)
            logo_x = tx + (tw - logo_size) / 2
            logo_y = ty + Inches(0.1)
            
            slide.shapes.add_picture(
                image_path_map[node_id], 
                logo_x, logo_y, 
                width=logo_size
            )
            
            # Add label below the logo
            text_box = slide.shapes.add_textbox(
                tx, ty + th * 0.7, tw, th * 0.25
            )
            tf = text_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = node_label
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = RGBColor(45, 55, 72)
        else:
            # Text-only node with modern styling
            shape = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, tx, ty, tw, th
            )
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor(237, 242, 247)  # Light blue-gray
            shape.line.color.rgb = RGBColor(160, 174, 192)
            shape.line.width = Pt(1.5)
            
            text_frame = shape.text_frame
            text_frame.word_wrap = True
            p = text_frame.paragraphs[0]
            p.text = node_label
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = RGBColor(45, 55, 72)

    ppt_stream = io.BytesIO()
    prs.save(ppt_stream)
    ppt_stream.seek(0)
    return ppt_stream.getvalue()

# --- API Endpoint ---
@app.post("/generate-ultimate-diagram", summary="Generate a seamless professional diagram")
async def generate_ultimate_diagram(
    request: DiagramRequest,
    format: str = Query("png", enum=["png", "pptx"], description="Output format for the diagram.")
):
    logger.info(f"Received request for seamless professional diagram in {format.upper()} format.")
    import google.generativeai as genai
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        # Using a valid, current model name
        text_model = genai.GenerativeModel('gemini-2.0-flash')

        prompt_text = f"""
        Act as a Principal Solutions Architect creating a client-presentable diagram. Transform the description into a structured graph with EVERY node having a visual icon/logo.
        
        **CRITICAL INSTRUCTIONS:**
        1. **ANALYZE AND STRUCTURE:** Parse the description to identify ALL nodes (components/steps), edges (connections), and logical clusters.
        2. **GENERATE STRUCTURED JSON:** Output ONLY valid JSON with these exact keys:
           - `"nodes"`: Array of objects with `id` (sanitized identifier) and `label` (display name)
           - `"edges"`: Array of objects with `source` and `target` node IDs
           - `"clusters"`: Dict of cluster_id -> {{'label': 'name', 'nodes': [node_ids]}}
           - `"company_map"`: Dict mapping node_ids to company names for logo lookup
           - `"concept_map"`: Dict mapping node_ids to descriptive concepts for icon generation
        
        3. **MANDATORY VISUAL REQUIREMENTS:**
           - **EVERY SINGLE NODE** must appear in EITHER company_map OR concept_map (no exceptions)
           - For company_map: Use exact company names (google, microsoft, aws, openai, etc.)
           - For concept_map: Create vivid, specific descriptions for icon generation
           - Examples for concept_map: "file upload cloud storage", "speech waveform audio", "document text processing", "human person review", "json data structure", "artificial intelligence brain", "playbook document manual"
        
        4. **OPTIMIZATION FOR CLIENT PRESENTATION:**
           - Use clear, professional labels (2-4 words max)
           - Group logically related components into clusters
           - Prioritize well-known company logos when possible
           - Create descriptive concepts that will generate recognizable icons
        
        **User's Description:** {request.description}
        """
        
        response = await text_model.generate_content_async(prompt_text)
        
        raw_text = response.text
        try:
            # Find the start and end of the JSON object
            start = raw_text.index('{')
            end = raw_text.rindex('}') + 1
            cleaned_response_text = raw_text[start:end]
            data = json.loads(cleaned_response_text)
            
            nodes, edges, clusters, company_map, concept_map = (
                data['nodes'], data['edges'], data.get('clusters', {}),
                data.get('company_map', {}), data.get('concept_map', {})
            )
        except (ValueError, json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse JSON from text LLM: {{e}}\nReceived: {{raw_text}}")
            raise HTTPException(status_code=500, detail="Error parsing structure from AI.")

        image_path_map = {}
        
        # Process images for seamless integration - ENSURE EVERY NODE GETS AN ICON
        for node in nodes:
            node_id = node['id']
            node_label = node['label']
            processed_path = None
            
            logger.info(f"Processing visual for node: {node_id} - {node_label}")
            
            # --- UPDATED: Use the new intelligent logo pipeline ---
            if node_id in company_map:
                company_name = company_map[node_id]
                processed_path = get_image_from_cache(company_name, processed=True)
                
                if not processed_path:
                    raw_path = get_image_from_cache(company_name, processed=False)
                    if not raw_path:
                        try:
                            logo_bytes = await fetch_best_company_logo(company_name)
                            if logo_bytes:
                                raw_path = save_image_to_cache(company_name, logo_bytes)
                        except Exception as e:
                            logger.error(f"Failed to fetch logo for {company_name}: {e}")
                    
                    if raw_path:
                        processed_path = remove_background_and_clean(raw_path)

            # Try AI-generated custom icon if no company logo
            if not processed_path and node_id in concept_map:
                concept_prompt = concept_map[node_id]
                processed_path = get_image_from_cache(f"custom_{concept_prompt}", processed=True)
                
                if not processed_path:
                    try:
                        logger.info(f"Generating custom icon for: '{concept_prompt}'")
                        
                        styles_to_try = ["minimal", "modern", "professional"]
                        
                        for style in styles_to_try:
                            custom_icon_data = await create_custom_icon_with_ai(concept_prompt, style)
                            if custom_icon_data:
                                raw_path = save_image_to_cache(f"custom_{concept_prompt}_{style}", custom_icon_data)
                                processed_path = remove_background_and_clean(raw_path)
                                logger.info(f"Successfully generated {style} icon for '{concept_prompt}'")
                                break
                            else:
                                logger.warning(f"Failed to generate {style} icon for '{concept_prompt}', trying next style...")
                                await asyncio.sleep(1)  # Brief pause between attempts
                                
                    except Exception as e:
                        logger.warning(f"Custom icon generation failed for '{concept_prompt}': {e}")
            
            # FALLBACK 1: Enhanced Font Awesome (if still no icon)
            if not processed_path:
                logger.info(f"Using Font Awesome fallback for: {node_label}")
                icon_data = await get_enhanced_fontawesome_icon(node_label)
                if icon_data:
                    processed_path = save_image_to_cache(f"fa_processed_{node_label}", icon_data, processed=True)

            # FALLBACK 2: Generate based on node label if still no icon
            if not processed_path:
                logger.info(f"Using label-based icon generation for: {node_label}")
                try:
                    label_based_concept = f"professional icon representing {node_label} in business technology"
                    custom_icon_data = await create_custom_icon_with_ai(label_based_concept, "minimal")
                    if custom_icon_data:
                        raw_path = save_image_to_cache(f"label_{node_label}", custom_icon_data)
                        processed_path = remove_background_and_clean(raw_path)
                except Exception as e:
                    logger.warning(f"Label-based icon generation failed for '{node_label}': {e}")
            
            # FALLBACK 3: Create a simple geometric icon if all else fails
            if not processed_path:
                logger.warning(f"Creating geometric fallback icon for: {node_label}")
                processed_path = create_geometric_fallback_icon(node_label, node_id)
            
            # Ensure every node gets an icon
            if processed_path:
                image_path_map[node_id] = processed_path
                logger.info(f"✅ Successfully assigned icon to: {node_label}")
            else:
                logger.error(f"❌ FAILED to create any icon for: {node_label}")

        logger.info(f"📊 FINAL SUMMARY: Successfully created icons for {len(image_path_map)}/{len(nodes)} nodes")
        if len(image_path_map) != len(nodes):
            missing_nodes = [node['label'] for node in nodes if node['id'] not in image_path_map]
            logger.warning(f"❌ Missing icons for: {missing_nodes}")
        else:
            logger.info("✅ ALL NODES HAVE ICONS - Ready for client presentation!")
        
        # Generate diagram with seamless integration
        dot_code = build_seamless_dot_code(nodes, edges, clusters, image_path_map)
        logger.info("Rendering final diagram with seamless logo integration...")
        image_bytes = render_graphviz_diagram(dot_code)
        
        # Generate filename and save locally
        slug = re.sub(r'[^a-z0-9]+', '_', request.description.lower()).strip('_')[:50]
        filename_base = f"{slug or 'diagram'}_{int(time.time())}"

        save_local_copy(f"{filename_base}.png", image_bytes)

        if format == "pptx":
            logger.info("Generating seamless editable PowerPoint presentation...")
            ppt_bytes = create_editable_ppt_from_graph_data(nodes, edges, clusters, image_path_map, dot_code)
            save_local_copy(f"{filename_base}.pptx", ppt_bytes)
            
            return StreamingResponse(
                io.BytesIO(ppt_bytes),
                media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                headers={"Content-Disposition": f"attachment; filename={filename_base}.pptx"}
            )
        else:
            return StreamingResponse(
                io.BytesIO(image_bytes), 
                media_type="image/png", 
                headers={"Content-Disposition": f"attachment; filename={filename_base}.png"}
            )

    except Exception as e:
        tb_str = traceback.format_exc()
        logger.error(f"An unexpected error occurred: {e}\nTraceback:\n{tb_str}")
        raise HTTPException(status_code=500, detail="An internal server error occurred.")

def build_seamless_dot_code(nodes, edges, clusters, image_path_map, structure_only=False):
    """Build DOT code optimized for seamless logo integration."""
    dot_lines = [
        'digraph G {',
        # Enhanced settings for professional appearance
        '    rankdir="LR";',
        '    dpi="300";',
        '    fontname="Inter, Helvetica, Arial";',
        '    bgcolor="white";',
        '    node [shape=box, style="rounded,filled", fontname="Inter", fontsize=12, penwidth=0, margin=0.2];',
        '    edge [fontname="Inter", fontsize=9, penwidth=2.5, color="#4A5568", arrowsize=0.8];',
        '    graph [splines=ortho, ranksep=1.2, nodesep=0.8, pad=0.5];'
    ]
    
    node_definitions = {}
    
    for node in nodes:
        node_id, node_label_raw = node['id'], node['label']
        quoted_id = f'"{node_id}"'
        label = html.escape(node_label_raw)
        
        if structure_only:
            node_definitions[node_id] = f'    {quoted_id} [label="", style=invis];'
        elif node_id in image_path_map:
            # Seamless image integration - no borders, clean background
            abs_path = os.path.abspath(image_path_map[node_id])
            node_definitions[node_id] = f'''    {quoted_id} [
                label=<<table border="0" cellborder="0" cellspacing="0" cellpadding="4">
                    <tr><td><img src="{abs_path}" scale="true"/></td></tr>
                    <tr><td><font point-size="11" color="#2D3748"><b>{label}</b></font></td></tr>
                </table>>,
                shape=none, 
                style=filled,
                fillcolor="white",
                penwidth=1.5,
                color="#E2E8F0"
            ];'''
        else:
            # Modern text-only nodes
            node_definitions[node_id] = f'''    {quoted_id} [
                label="{label}", 
                style="rounded,filled",
                fillcolor="#F7FAFC",
                color="#CBD5E0",
                fontcolor="#2D3748",
                penwidth=1.5
            ];'''

    # Handle clusters with modern styling
    nodes_in_clusters = set()
    for i, (cluster_id, data) in enumerate(clusters.items()):
        dot_lines.append(f'    subgraph cluster_{i} {{')
        if not structure_only:
            label = f'<<font point-size="14" color="#4A5568"><b>{html.escape(data["label"])}</b></font>>'
            dot_lines.append(f'        label = {label};')
            dot_lines.append('        style="rounded,filled";')
            dot_lines.append('        color="#A0AEC0";')
            dot_lines.append('        fillcolor="#F7FAFC";')
            dot_lines.append('        penwidth=2;')
        else:
            dot_lines.append('        label="";')
            
        for node_id_or_obj in data["nodes"]:
            node_id = node_id_or_obj
            if isinstance(node_id_or_obj, dict):
                node_id = node_id_or_obj.get('id')
            
            if node_id and node_id in node_definitions:
                dot_lines.append(node_definitions[node_id])
                nodes_in_clusters.add(node_id)
        dot_lines.append('    }')
    
    # Add remaining nodes
    for node_id, definition in node_definitions.items():
        if node_id not in nodes_in_clusters:
            dot_lines.append(definition)
    
    # Add edges with modern styling
    for edge in edges:
        source, target = edge["source"], edge["target"]
        dot_lines.append(f'    "{source}" -> "{target}" [color="#4A5568", penwidth=2];')
        
    dot_lines.append('}')
    return "\n".join(dot_lines)

def render_graphviz_diagram(dot_code):
    """Render diagram with high quality settings."""
    import graphviz
    try:
        source = graphviz.Source(dot_code, engine='dot')
        return source.pipe(format='png')
    except Exception as e:
        logger.error(f"Graphviz rendering failed: {e}\nDOT Code:\n{dot_code}")
        raise HTTPException(status_code=500, detail="Server-side error rendering diagram.")

def save_local_copy(filename: str, file_bytes: bytes):
    """Save generated files locally."""
    try:
        logger.info(f"Saving generated file to ./{filename}")
        with open(filename, "wb") as f:
            f.write(file_bytes)
    except Exception as e:
        logger.error(f"Failed to save file locally: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)