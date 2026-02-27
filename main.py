import os
import shutil
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Import the analyzer logic from your other file
from shot_analyzer import analyze_cricket_shot

app = FastAPI(title="Cricket Shot Analyzer API")

# --- 🛠️ RECTIFICATION: THE CORS SAFEGUARD ---
# This MUST be the first thing configured after 'app = FastAPI()'
# This prevents the "Failed to Fetch" error in the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development
    allow_credentials=True,
    allow_methods=["*"],  # Allows POST, GET, OPTIONS, etc.
    allow_headers=["*"],
)

# --- 📁 DIRECTORY SETUP ---
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Mount the outputs folder so the frontend can play the processed videos
# Access via http://127.0.0.1:8001/outputs/your_video.mp4
app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

@app.get("/")
async def root():
    return {"message": "Cricket Shot Analyzer API is running on Port 8001"}

@app.post("/analyze")
async def analyze_video(video: UploadFile = File(...)):
    """
    Receives a video file, saves it, and runs the MediaPipe analysis engine.
    """
    try:
        # 1. Save the incoming file
        file_path = os.path.join(UPLOAD_DIR, video.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(video.file, buffer)
        
        # 2. Run the biometric analysis
        # This calls the function in shot_analyzer.py
        result = analyze_cricket_shot(file_path)
        
        # 3. Return the JSON result to the frontend
        return result

    except Exception as e:
        print(f"Integration Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

# --- 🚀 SERVER STARTUP ---
if __name__ == "__main__":
    # Standardizing to Port 8001 as per your terminal logs
    print("Starting server on http://127.0.0.1:8001")
    uvicorn.run(app, host="127.0.0.1", port=8001)