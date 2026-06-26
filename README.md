# Idealake Personalized Gift Creation Portal

A powerful AI-driven personalized gift creation studio. This application allows users to select a relationship, occasion, and provide a textual description. It then uses Gemini 2.5 Flash models via Vertex AI to generate catchy copy lines and a stunning, highly detailed product mockup image (Mug, T-Shirt, Frame, etc.).

## Prerequisites
- Python 3.9+
- Google Cloud Platform (GCP) Project with Vertex AI API enabled.
- Google Cloud CLI (`gcloud`) installed for authentication.

## Local Setup Instructions

**1. Clone the repository**
```bash
git clone https://github.com/Chaitanya2030/Personalized_gift_creation_portal.git
cd Personalized_gift_creation_portal
```

**2. Create a virtual environment**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up Environment Variables**
Copy the example environment file and fill in your details:
```bash
cp .env.example .env
```
Edit `.env` to include your specific `GOOGLE_CLOUD_PROJECT` ID and preferred `GOOGLE_CLOUD_LOCATION` (default is usually `us-central1`).

**5. Authenticate with Google Cloud Vertex AI**
Since this project uses Google Vertex AI, you need to authenticate your local machine using Application Default Credentials (ADC).
```bash
gcloud auth application-default login
```
*Note: Ensure your GCP account has the necessary permissions to use Vertex AI models (e.g., Vertex AI User role).*

**6. Run the Application**
Start the FastAPI backend and serve the frontend:
```bash
uvicorn backend.main:app --reload
```

**7. Access the Studio**
Open your web browser and navigate to:
[http://localhost:8000/studio.html](http://localhost:8000/studio.html)

## Architecture
- **Frontend**: Vanilla HTML/JS with Tailwind CSS. Acts as a multi-step design wizard.
- **Backend**: FastAPI.
  - `/suggest-copy`: Uses `gemini-2.5-flash` to generate typography ideas instantly.
  - `/generate-artwork`: Uses `gemini-2.5-flash-image` to generate a photo-realistic merchandise mockup based on Art Director prompting logic.
