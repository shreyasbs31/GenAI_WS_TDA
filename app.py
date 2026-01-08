import streamlit as st
import requests
import io
import random
from PIL import Image

# --- PAGE CONFIG ---
st.set_page_config(page_title="AI Art Studio", page_icon="🎨", layout="centered")

# --- HEADER ---
st.title("🎨 AI Art Studio")
st.markdown("Generate **unlimited** images for free using Pollinations.ai")

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Style Selector
    style = st.selectbox(
        "Choose Art Style",
        ["Cyberpunk", "3D Disney", "Anime", "Oil Painting", "Realistic", "Pixel Art", "No Style"]
    )
    
    # Model Selector
    model = st.radio("AI Model", ["flux", "turbo"], captions=["High Quality (Slower)", "Fast (Lower Quality)"])
    
    st.divider()
    st.caption("ℹ️ 'flux' is the best open-source model right now. 'turbo' is good for quick testing.")

# --- MAIN INPUT ---
prompt = st.text_area("Describe your image:", height=100, placeholder="A futuristic city made of crystal...")

# --- PROMPT LOGIC ---
# Define style modifiers
style_map = {
    "Cyberpunk": ", cyberpunk, neon lights, futuristic, highly detailed, dark atmosphere",
    "3D Disney": ", pixar style, 3d render, unreal engine 5, cute, expressive, 4k",
    "Anime": ", anime style, studio ghibli, vibrant colors, intricate details",
    "Oil Painting": ", oil painting texture, van gogh style, thick brushstrokes, artistic",
    "Realistic": ", photorealistic, 8k, cinematic lighting, shot on 35mm lens",
    "Pixel Art": ", pixel art, 8-bit, retro game style",
    "No Style": ""
}

# --- GENERATION ---
if st.button("Generate Art 🚀", type="primary"):
    if not prompt:
        st.warning("Please type a description first!")
    else:
        # 1. Build the Prompt
        final_prompt = prompt + style_map[style]
        
        # 2. Add a random seed (This ensures you get a NEW image every time you click)
        seed = random.randint(1, 100000)
        
        # 3. Construct the URL
        # We encode the prompt to ensure spaces and special characters don't break the link
        encoded_prompt = requests.utils.quote(final_prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?model={model}&width=1024&height=1024&seed={seed}&nologo=true"
        
        try:
            with st.spinner(f"Creating your {style} masterpiece... (This usually takes 5-10s)"):
                
                # 4. Call the API
                response = requests.get(url, timeout=30) # 30s timeout so it doesn't hang forever
                
                if response.status_code == 200:
                    # Success! Display image
                    image_bytes = io.BytesIO(response.content)
                    img = Image.open(image_bytes)
                    
                    st.image(img, caption=f"Generated using {model}", use_container_width=True)
                    
                    # Download Button
                    st.download_button("Download Image", data=image_bytes, file_name=f"ai_art_{seed}.jpg", mime="image/jpeg")
                else:
                    st.error(f"Server Error: {response.status_code}. Try clicking Generate again.")
                    
        except requests.exceptions.Timeout:
            st.error("The request timed out. Pollinations might be busy. Try again in 10 seconds.")
        except Exception as e:
            st.error(f"An error occurred: {e}")