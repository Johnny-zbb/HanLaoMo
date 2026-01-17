from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import HanLiAgent
import tts_service
import uvicorn
import shutil
import os
import uuid
import json

app = FastAPI()

# CRUD Setup
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Agent
agent = HanLiAgent()

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class ChatRequest(BaseModel):
    message: str
    image_url: str = None

from fastapi.responses import StreamingResponse

@app.post("/chat")
async def chat_endpoint(message: str = Form(...), file: UploadFile = File(None)):
    image_url = None
    
    if file:
        file_ext = file.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        # Note: In production, upload to cloud storage and get URL
        # For now, we assume agent handles local logic or we skip vision for local upload in specific way
        pass

    async def sse_generator():
        full_response_text = ""
        try:
            for chunk_str in agent.chat_stream(message, image_url):
                # chunk_str is a JSON string. Parse it to extract text for TTS.
                try:
                    data = json.loads(chunk_str)
                    if data.get("type") == "text":
                        full_response_text += data.get("content", "")
                except:
                    pass
                
                # Yield the original chunk immediately
                yield f"data: {chunk_str}\n\n"
        except Exception as e:
            print(f"Stream Error: {e}")
            yield f'data: {json.dumps({"type": "text", "content": "(系统错误: 流式传输中断)"}, ensure_ascii=False)}\n\n'

        # Stream finished, generate audio if we have text
        if full_response_text:
            try:
                print(f"Generating TTS for: {full_response_text[:50]}...")
                audio_file = await tts_service.generate_audio(full_response_text)
                audio_url = f"/audio/{os.path.basename(audio_file)}"
                yield f'data: {json.dumps({"type": "audio", "url": audio_url}, ensure_ascii=False)}\n\n'
            except Exception as e:
                print(f"TTS Error: {e}")
        
        yield "data: [DONE]\n\n"

    return StreamingResponse(sse_generator(), media_type="text/event-stream")

from fastapi.staticfiles import StaticFiles
app.mount("/audio", StaticFiles(directory="audio_cache"), name="audio")
app.mount("/generated_images", StaticFiles(directory="generated_images"), name="generated_images")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
