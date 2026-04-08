# ml_models/species_cnn/evaluate.py
import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
from sklearn.metrics import classification_report, confusion_matrix
import json, matplotlib.pyplot as plt, seaborn as sns
from model import AquaLinkSpeciesCNN

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
classes = json.load(open("../../data/class_names.json"))

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

test_ds = datasets.ImageFolder("../../data/dataset/test", transform)
test_loader = DataLoader(test_ds, batch_size=32)

model = AquaLinkSpeciesCNN(len(classes))
model.load_state_dict(torch.load("../saved/species_cnn.pt", map_location=DEVICE))
model.eval().to(DEVICE)

all_preds, all_labels = [], []
with torch.no_grad():
    for images, labels in test_loader:
        out = model(images.to(DEVICE))
        all_preds.extend(out.argmax(1).cpu().numpy())
        all_labels.extend(labels.numpy())

# Print full report — show this to prof
print(classification_report(
    all_labels, all_preds,
    target_names=classes,
    digits=4
))

# Save accuracy per class chart
report = classification_report(
    all_labels, all_preds,
    target_names=classes,
    output_dict=True
)
accs = {k: v["precision"] for k, v in report.items() if k in classes}
plt.figure(figsize=(14, 6))
plt.bar(list(accs.keys())[:20], list(accs.values())[:20], color="teal")
plt.xticks(rotation=45, ha="right", fontsize=8)
plt.title("Per-Species Accuracy (Top 20)")
plt.tight_layout()
plt.savefig("accuracy_chart.png", dpi=150)
print("Chart saved: accuracy_chart.png")