import os
import uuid
import datetime
import logging
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

def _get_client():
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT") 
    location = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    if project_id:
        return genai.Client(vertexai=True, project=project_id, location=location)
    return genai.Client(vertexai=True, location=location)

import json

async def suggest_copy_lines(relationship: str, occasion: str, description: str) -> list[str]:
    logger.info("Generating copy lines via Gemini flash-8b...")
    client = _get_client()
    
    prompt = f"""You are an expert copywriter for a personalized gift company.
Based on the following details, write exactly 4 short, emotional, or catchy copy lines (taglines/quotes) that could be printed on the gift.
Keep them under 10 words each.

Recipient: {relationship}
Occasion: {occasion}
Context: {description}

Return ONLY a valid JSON array of 4 strings. Do not include markdown formatting or extra text."""
    
    try:
        response = client.models.generate_content(
            model='google/gemini-2.5-flash',
            contents=prompt,
        )
        text = response.text.strip()
        # Clean up possible markdown code blocks
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        suggestions = json.loads(text)
        logger.info(f"Generated suggestions: {suggestions}")
        return suggestions
    except Exception as e:
        logger.error(f"Error generating copy lines: {str(e)}")
        # Fall back to safe defaults if JSON parsing fails
        return ["I love you", "Happy memories", "Always together", "For you"]

async def generate_image(prompt: str, reference_image_paths: list[str] = None) -> str:
    # Use Vertex AI backend with Application Default Credentials
    client = _get_client()
    
    contents = [prompt]
    
    try:
        if reference_image_paths:
            for path in reference_image_paths:
                # Vertex AI does not support the File API, so we send files as inline bytes
                with open(path, "rb") as f:
                    image_bytes = f.read()
                
                mime_type = "image/jpeg"
                if path.lower().endswith(".png"):
                    mime_type = "image/png"
                elif path.lower().endswith(".webp"):
                    mime_type = "image/webp"

                contents.append(
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
                )

        date_str = datetime.datetime.now().strftime("%Y%m%d")
        unique_id = uuid.uuid4().hex[:6]
        output_filename = f"gift_{date_str}_{unique_id}.png"
        output_path = os.path.join("backend", "generated", output_filename)

        logger.info("Sending prompt to Gemini Nano Banana model via Vertex AI")
        
        generate_content_config = types.GenerateContentConfig(
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
            ],
            image_config=types.ImageConfig(
                aspect_ratio="1:1",
                image_size="1K",
                output_mime_type="image/png",
            ),
            response_modalities=["TEXT", "IMAGE"]
        )
        
        response = client.models.generate_content_stream(
            model='google/gemini-2.5-flash-image',
            contents=contents,
            config=generate_content_config
        )
        
        image_saved = False
        with open(output_path, "wb") as f:
            for chunk in response:
                if getattr(chunk, 'candidates', None):
                    for candidate in chunk.candidates:
                        if candidate.content and candidate.content.parts:
                            for part in candidate.content.parts:
                                if hasattr(part, 'inline_data') and part.inline_data:
                                    f.write(part.inline_data.data)
                                    image_saved = True
                                elif hasattr(part, 'text') and part.text:
                                    logger.debug(f"Text chunk received: {part.text}")
                
                # Check for standard generate_images output format as fallback
                elif hasattr(chunk, 'generated_images'):
                    for img in chunk.generated_images:
                        if hasattr(img, 'image') and hasattr(img.image, 'image_bytes'):
                            f.write(img.image.image_bytes)
                            image_saved = True
                            
                # Check for inline_data directly on chunk (another stream variant)
                elif hasattr(chunk, 'inline_data') and chunk.inline_data:
                    f.write(chunk.inline_data.data)
                    image_saved = True

        if not image_saved:
            # Clean up the empty file
            if os.path.exists(output_path):
                os.remove(output_path)
            raise Exception("No image data received from the model")

        return output_filename

    except Exception as e:
        logger.error(f"Gemini API Error: {str(e)}")
        raise
