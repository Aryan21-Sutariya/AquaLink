import faiss
import numpy as np
import os

print("1. Loading the un-normalized FAISS index...")
base_path = os.path.dirname(__file__)
index_path = os.path.join(base_path, "saved/aqualink_production.index")

old_index = faiss.read_index(index_path)
num_vectors = old_index.ntotal
dimension = old_index.d

print(f"-> Extracted {num_vectors} vectors of {dimension} dimensions.")

print("2. Normalizing all vectors (Scaling length to 1.0)...")
# Extract the raw vectors from the database
raw_vectors = old_index.reconstruct_n(0, num_vectors)

# Perform L2 Normalization mathematically
norms = np.linalg.norm(raw_vectors, axis=1, keepdims=True)
normalized_vectors = raw_vectors / norms

print("3. Building and saving the fixed index...")
new_index = faiss.IndexFlatIP(dimension)
new_index.add(normalized_vectors)

faiss.write_index(new_index, index_path)
print("✅ FIXED! The database is now ready for production.")