# Backend/speciesId/model_loader.py
# Singleton that loads the trained AquaLinkSpeciesCNN once and exposes
# a predict() function used by the FastAPI routes.

import json
import os
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms
from dotenv import load_dotenv

from speciesId.model_arch import AquaLinkSpeciesCNN

load_dotenv()

# ── Paths (resolved relative to this file's directory) ──────────────────────
_HERE = Path(__file__).parent
MODEL_PATH      = (_HERE / os.getenv("MODEL_PATH", "../../ml_models/saved/species_cnn.pt")).resolve()
CLASS_NAMES_PATH = (_HERE / os.getenv("CLASS_NAMES_PATH", "../../data/class_names.json")).resolve()

# ── Common-name & taxonomy metadata for the 46 trained species ───────────────
# Format: "class_label": ("Common Name", "Family", ["tag1","tag2"])
SPECIES_META = {
    "Abudefduf_vaigiensis":         ("Sergeant Major",           "Pomacentridae",  ["Coral Reefs", "Indo-Pacific"]),
    "Aplocheilus_lineatus":          ("Striped Panchax",          "Aplocheilidae",  ["Freshwater", "South Asia"]),
    "Boleophthalmus_boddarti":       ("Boddart's Goggle-eyed Goby","Gobiidae",      ["Mudflats", "Coastal"]),
    "Caranx_ignobilis":              ("Giant Trevally",           "Carangidae",     ["Coastal", "Indo-Pacific"]),
    "Chaetodon_collare":             ("Pakistani Butterflyfish",  "Chaetodontidae", ["Coral Reefs", "Indo-Pacific"]),
    "Channa_punctata":               ("Spotted Snakehead",        "Channidae",      ["Freshwater", "South Asia"]),
    "Coryphaena_hippurus":           ("Mahi-mahi",                "Coryphaenidae",  ["Open Ocean", "Pelagic"]),
    "Cyprinus_carpio":               ("Common Carp",              "Cyprinidae",     ["Freshwater", "Widespread"]),
    "Dawkinsia_filamentosa":         ("Filament Barb",            "Cyprinidae",     ["Freshwater", "South Asia"]),
    "Diodon_hystrix":                ("Spot-fin Porcupinefish",   "Diodontidae",    ["Coral Reefs", "Tropical"]),
    "Etheostoma_caeruleum":          ("Rainbow Darter",           "Percidae",       ["Freshwater", "North America"]),
    "Glossogobius_giuris":           ("Tank Goby",                "Gobiidae",       ["Estuarine", "South Asia"]),
    "Haludaria_fasciata":            ("Melon Barb",               "Cyprinidae",     ["Freshwater", "South Asia"]),
    "Istiblennius_dussumieri":       ("Dussumier's Blenny",       "Blenniidae",     ["Intertidal", "Indo-Pacific"]),
    "Istiophorus_platypterus":       ("Indo-Pacific Sailfish",    "Istiophoridae",  ["Open Ocean", "Pelagic"]),
    "Lates_calcarifer":              ("Barramundi",                "Latidae",        ["Estuarine", "Indo-Pacific"]),
    "Mola_mola":                     ("Ocean Sunfish",            "Molidae",        ["Open Ocean", "Pelagic"]),
    "Odonus_niger":                  ("Redtooth Triggerfish",     "Balistidae",     ["Coral Reefs", "Indo-Pacific"]),
    "Oncorhynchus_mykiss":           ("Rainbow Trout",            "Salmonidae",     ["Freshwater", "Cold Waters"]),
    "Oncorhynchus_nerka":            ("Sockeye Salmon",           "Salmonidae",     ["Marine", "Migratory"]),
    "Oncorhynchus_tshawytscha":      ("Chinook Salmon",           "Salmonidae",     ["Marine", "Migratory"]),
    "Phyllopteryx_taeniolatus":      ("Weedy Sea Dragon",         "Syngnathidae",   ["Temperate", "Australia"]),
    "Pterois_miles":                 ("Devil Firefish",           "Scorpaenidae",   ["Coral Reefs", "Invasive"]),
    "Salvelinus_fontinalis":         ("Brook Trout",              "Salmonidae",     ["Freshwater", "Cold Waters"]),
    "Scatophagus_argus":             ("Spotted Scat",             "Scatophagidae",  ["Estuarine", "Indo-Pacific"]),
    "Xenentodon_cancila":            ("Freshwater Garfish",       "Belonidae",      ["Freshwater", "South Asia"]),
    "Xiphias_gladius":               ("Swordfish",                "Xiphiidae",      ["Open Ocean", "Migratory"]),
    "Zanclus_cornutus":              ("Moorish Idol",             "Zanclidae",      ["Coral Reefs", "Indo-Pacific"]),
    "amphiprion_ocellaris":          ("Clownfish",                "Pomacentridae",  ["Coral Reefs", "Tropical"]),
    "anabas_testudineus":            ("Climbing Perch",           "Anabantidae",    ["Freshwater", "South Asia"]),
    "aplocheilus_panchax":           ("Blue Panchax",             "Aplocheilidae",  ["Freshwater", "South Asia"]),
    "channa_striata":                ("Striped Snakehead",        "Channidae",      ["Freshwater", "South Asia"]),
    "diodon_holocanthus":            ("Long-spine Porcupinefish", "Diodontidae",    ["Coral Reefs", "Tropical"]),
    "etroplus_suratensis":           ("Green Chromide",           "Cichlidae",      ["Estuarine", "South Asia"]),
    "gymnothorax_favagineus":        ("Laced Moray",              "Muraenidae",     ["Coral Reefs", "Indo-Pacific"]),
    "gymnothorax_pseudothyrsoideus": ("Highfin Moray",            "Muraenidae",     ["Reef Ledges", "Indo-Pacific"]),
    "istigobius_ornatus":            ("Ornate Goby",              "Gobiidae",       ["Coastal", "Indo-Pacific"]),
    "lutjanus_argentimaculatus":     ("Mangrove Red Snapper",     "Lutjanidae",     ["Mangroves", "Estuarine"]),
    "oncorhynchus_keta":             ("Chum Salmon",              "Salmonidae",     ["Marine", "Migratory"]),
    "oreochromis_mossambicus":       ("Mozambique Tilapia",       "Cichlidae",      ["Freshwater", "Africa"]),
    "oreochromis_niloticus":         ("Nile Tilapia",             "Cichlidae",      ["Freshwater", "Widespread"]),
    "poecilia_reticulata":           ("Guppy",                    "Poeciliidae",    ["Freshwater", "Tropical"]),
    "pseudetroplus_maculatus":       ("Orange Chromide",          "Cichlidae",      ["Estuarine", "South Asia"]),
    "rachycentron_canadum":          ("Cobia",                    "Rachycentridae", ["Open Ocean", "Coastal"]),
    "terapon_jarbua":                ("Thornfish",                "Terapontidae",   ["Estuarine", "Indo-Pacific"]),
    "wallago_attu":                  ("Wallago Catfish",          "Siluridae",      ["Freshwater", "South Asia"]),
}

# ── Image transform (must match training pipeline) ───────────────────────────
_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

# ── Singleton state ──────────────────────────────────────────────────────────
_model       = None
_class_names = None
_device      = None
_loaded_at   = None


def _load():
    """Load model and class names once into module-level globals."""
    global _model, _class_names, _device, _loaded_at

    with open(CLASS_NAMES_PATH, "r") as f:
        _class_names = json.load(f)

    _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    _model  = AquaLinkSpeciesCNN(num_classes=len(_class_names))
    state   = torch.load(MODEL_PATH, map_location=_device, weights_only=True)
    _model.load_state_dict(state)
    _model.eval()
    _model.to(_device)
    _loaded_at = time.time()


def get_model_info() -> dict:
    """Return metadata about the loaded model (for /health endpoint)."""
    if _model is None:
        _load()
    return {
        "modelVersion":  "AquaLinkSpeciesCNN-EfficientNetB0-CBAM",
        "numClasses":    len(_class_names),
        "device":        str(_device),
        "loadedAt":      _loaded_at,
        "status":        "online",
    }


def get_class_list() -> list:
    """Return the full list of class labels."""
    if _class_names is None:
        _load()
    return _class_names


def predict(image_bytes: bytes, top_k: int = 5) -> dict:
    """
    Run inference on raw image bytes.

    Returns a dict with 'predictions' list (top_k entries) and timing info.
    """
    if _model is None:
        _load()

    t0 = time.time()

    # Decode & preprocess
    from io import BytesIO
    img = Image.open(BytesIO(image_bytes)).convert("RGB")
    tensor = _TRANSFORM(img).unsqueeze(0).to(_device)

    # Inference
    with torch.no_grad():
        logits = _model(tensor)
        probs  = F.softmax(logits, dim=1)[0]

    top_probs, top_idxs = torch.topk(probs, k=min(top_k, len(_class_names)))

    elapsed_ms = round((time.time() - t0) * 1000, 1)

    predictions = []
    for rank, (prob, idx) in enumerate(zip(top_probs.tolist(), top_idxs.tolist()), start=1):
        label = _class_names[idx]
        meta  = SPECIES_META.get(label, ("Unknown", "Unknown", []))
        predictions.append({
            "rank":           rank,
            "scientificName": label.replace("_", " ").title() if "_" in label else label,
            "classLabel":     label,
            "commonName":     meta[0],
            "family":         meta[1],
            "tags":           meta[2],
            "confidence":     round(prob * 100, 2),
        })

    return {
        "predictions":      predictions,
        "topPrediction":    predictions[0] if predictions else None,
        "processingTimeMs": elapsed_ms,
        "modelVersion":     "AquaLinkSpeciesCNN-EfficientNetB0-CBAM",
    }
