import torch
import faiss
import pickle
import os
from pathlib import Path
import torch.nn.functional as F
from PIL import Image
import torchvision.transforms as T

print("Loading AquaLink Nexus AI Engine (Frozen DINOv2)...")
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# 1. Load the frozen foundation model (No .ckpt needed! Extremely stable for web servers)
model = torch.hub.load('facebookresearch/dinov2', 'dinov2_vits14')
model.eval().to(device)

# 2. Load FAISS database (All 382 Species)
base_path = Path(__file__).resolve().parent
index_path = str(base_path / "saved" / "aqualink_production.index")
metadata_path = str(base_path / "saved" / "aqualink_metadata.pkl")

faiss_index = faiss.read_index(index_path)

with open(metadata_path, "rb") as f:
    faiss_metadata = pickle.load(f)

# 3. Image preprocessing
transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225))
])

def identify_uploaded_fish(file_stream):
    """Processes an image from FastAPI and returns JSON results for React"""
    image = Image.open(file_stream).convert("RGB")
    input_tensor = transform(image).unsqueeze(0).to(device)
    
    with torch.no_grad():
        features = model(input_tensor)
        query_embed = F.normalize(features, p=2, dim=1).cpu().numpy().astype('float32')
        
    similarities, indices = faiss_index.search(query_embed, 10)
    
    # Format results, removing duplicates
    results = []
    seen_species = set()
    
    for i in range(10):
        species_name = faiss_metadata[indices[0][i]].title()
        if species_name not in seen_species:
            score = float(similarities[0][i])
            results.append({
                "species_id": species_name.lower().replace(" ", "_"),
                "species_name": species_name,
                "confidence": round(score * 100, 1)
            })
            seen_species.add(species_name)
            if len(results) == 5: # Return Top 5 unique matches
                break
                
    # Anomaly/Open-Set Logic for Production
    top_score = results[0]["confidence"]
    if top_score < 65.0:
        return {
            "status": "warning", 
            "message": "Low confidence. Species may be uncatalogued or image quality is poor.",
            "predictions": results
        }
        
    return {
        "status": "success",
        "message": "Species identified successfully.",
        "predictions": results
    }