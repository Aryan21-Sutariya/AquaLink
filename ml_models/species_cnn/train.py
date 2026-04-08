# ml_models/species_cnn/train.py
import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingWarmRestarts
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import json, os
from model import AquaLinkSpeciesCNN

# ── Config ──
DATA_DIR = "../../data/dataset"
SAVE_PATH = "../saved/species_cnn.pt"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using: {DEVICE}")

# ── Transforms ──
transform_train = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, hue=0.2),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

transform_val = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

# ── Datasets ──
train_ds = datasets.ImageFolder(f"{DATA_DIR}/train", transform_train)
val_ds   = datasets.ImageFolder(f"{DATA_DIR}/val",   transform_val)
test_ds  = datasets.ImageFolder(f"{DATA_DIR}/test",  transform_val)

train_loader = DataLoader(train_ds, batch_size=32, shuffle=True,  num_workers=4)
val_loader   = DataLoader(val_ds,   batch_size=32, shuffle=False, num_workers=4)
test_loader  = DataLoader(test_ds,  batch_size=32, shuffle=False, num_workers=4)

NUM_CLASSES = len(train_ds.classes)
print(f"Classes: {NUM_CLASSES}")

# ── Model ──
model = AquaLinkSpeciesCNN(NUM_CLASSES).to(DEVICE)
criterion = nn.CrossEntropyLoss(label_smoothing=0.1)


# ── Training Loop ──
def train_loop(epochs, optimizer, scheduler=None, tag=""):
    best_acc = 0
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for images, labels in train_loader:
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        if scheduler:
            scheduler.step()

        # Validate
        model.eval()
        correct = total = 0
        with torch.no_grad():
            for images, labels in val_loader:
                out = model(images.to(DEVICE))
                correct += (out.argmax(1) == labels.to(DEVICE)).sum()
                total += labels.size(0)
        acc = 100 * correct / total
        print(f"[{tag}] Epoch {epoch+1}/{epochs} | Loss: {total_loss:.2f} | Val Acc: {acc:.2f}%")

        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), SAVE_PATH)
            print(f"  Saved best model: {acc:.2f}%")

    return best_acc


# ══ PHASE 1: Freeze backbone, train head only ══
print("\n=== PHASE 1: Head only ===")
for param in model.features.parameters():
    param.requires_grad = False

optimizer = optim.Adam(model.classifier.parameters(), lr=1e-3)
acc1 = train_loop(5, optimizer, tag="Phase1")
print(f"Phase 1 best: {acc1:.2f}%")


# ══ PHASE 2: Unfreeze last 3 blocks ══
print("\n=== PHASE 2: Last 3 blocks ===")
for block in list(model.features.children())[-3:]:
    for p in block.parameters():
        p.requires_grad = True

optimizer = optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=1e-4
)
acc2 = train_loop(10, optimizer, tag="Phase2")
print(f"Phase 2 best: {acc2:.2f}%")


# ══ PHASE 3: Unfreeze all + cosine LR ══
print("\n=== PHASE 3: Full model + Cosine LR ===")
for param in model.parameters():
    param.requires_grad = True

optimizer = optim.Adam(model.parameters(), lr=1e-5)
scheduler = CosineAnnealingWarmRestarts(optimizer, T_0=10, T_mult=2)
acc3 = train_loop(10, optimizer, scheduler, tag="Phase3")
print(f"Phase 3 best: {acc3:.2f}%")

print(f"\nFinal best accuracy: {acc3:.2f}%")
print(f"Model saved to: {SAVE_PATH}")