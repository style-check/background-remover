from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from rembg import remove
from PIL import Image
from io import BytesIO

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in production, replace with ["http://127.0.0.1:5500"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Background remover API is running"}

@app.post("/remove-bg/")
async def remove_bg(
    file: UploadFile = File(...),
    output_format: str = Form("png"),  # "png" or "jpeg"
    background_color: str = Form(None) # e.g. "#FFFFFF" for white
):
    # Open uploaded image
    img = Image.open(file.file).convert("RGB")

    # Remove background (returns RGBA)
    cutout = remove(img)

    # If background color is provided, apply it regardless of format
    if background_color:
        background_color = background_color.lstrip("#")
        bg_color = tuple(int(background_color[i:i+2], 16) for i in (0, 2, 4))

        new_img = Image.new("RGB", cutout.size, bg_color)
        new_img.paste(cutout, (0, 0), cutout)

        buffer = BytesIO()
        new_img.save(buffer, format=output_format.upper(), quality=95 if output_format.lower() == "jpeg" else None)
        buffer.seek(0)
        return StreamingResponse(buffer, media_type=f"image/{output_format.lower()}")

    # If no background color →
    # - JPEG: white background
    # - PNG: keep transparency
    if output_format.lower() == "jpeg":
        new_img = Image.new("RGB", cutout.size, (255, 255, 255))
        new_img.paste(cutout, (0, 0), cutout)
        buffer = BytesIO()
        new_img.save(buffer, format="JPEG", quality=95)
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="image/jpeg")
    else:
        buffer = BytesIO()
        cutout.save(buffer, format="PNG")
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="image/png")
