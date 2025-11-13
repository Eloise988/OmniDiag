import google.generativeai as genai

def analyze_input(model, message=None, image=None):
    """
    Handles multimodal input (text + image) and returns Gemini's diagnostic response.
    """
    input_data = []

    if message:
        input_data.append(message)
    if image:
        image_bytes = image.read()
        input_data.append({
            "mime_type": image.mimetype,
            "data": image_bytes
        })

    response = model.generate_content(input_data)
    return response.text
