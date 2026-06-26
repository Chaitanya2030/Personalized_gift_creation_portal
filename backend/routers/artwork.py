from fastapi import APIRouter, File, Form, UploadFile
from typing import List, Optional
import os
import shutil
import uuid
import logging
from backend.services.prompt_builder import build_system_prompt
from backend.services.gemini_service import generate_image, suggest_copy_lines

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

router = APIRouter()

@router.post("/suggest-copy")
async def suggest_copy(
    relationship: str = Form(...),
    occasion: str = Form(...),
    description: str = Form(...)
):
    try:
        suggestions = await suggest_copy_lines(relationship, occasion, description)
        return {
            "status": "success",
            "suggestions": suggestions
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@router.post("/generate-artwork")
async def generate_artwork(
    relationship: str = Form(...),
    occasion: str = Form(...),
    description: str = Form(...),
    copy_text: str = Form(""),
    reference_images: Optional[List[UploadFile]] = File(None)
):
    try:
        logger.info(f"Request received: {relationship} - {occasion}")
        
        # 1. Save uploaded files
        saved_file_paths = []
        if reference_images:
            for file in reference_images:
                # Basic validation
                if file.filename and file.filename.split('.')[-1].lower() in ['jpg', 'jpeg', 'png', 'webp']:
                    file_ext = file.filename.split('.')[-1]
                    file_name = f"{uuid.uuid4().hex}.{file_ext}"
                    file_path = os.path.join("backend", "uploads", file_name)
                    with open(file_path, "wb") as buffer:
                        shutil.copyfileobj(file.file, buffer)
                    saved_file_paths.append(file_path)
                    logger.info(f"File uploaded: {file_path}")

        # 2. Build Art Director instructions
        base_prompt = build_system_prompt(relationship, occasion, description, copy_text)
        logger.info("Base instructions built")

        # 3. Call Gemini Image Generation in a single multimodal step
        logger.info("Gemini image request started (One-Step Multimodal Gen)")
        generated_filename = await generate_image(base_prompt, saved_file_paths)
        logger.info("Gemini image response received")
        
        # 4. Return URL
        image_url = f"/generated/{generated_filename}"
        logger.info(f"Image saved: {image_url}")
        
        return {
            "status": "completed",
            "image_url": image_url
        }
        
    except Exception as e:
        logger.error(f"Error generating artwork: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }
