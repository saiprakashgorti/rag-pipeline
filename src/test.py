from src.embeddings.open_source import STEmbeddings 
import numpy as np


def main():
    embeddings = STEmbeddings()
    texts = [
        "The quick brown fox jumps over the lazy dog.",
        "A fast dark-colored fox leaped above a sleepy canine.",
        "I love pizza."
    ]
    vectors = embeddings.embed_texts(texts)
    print("Vectors:")
    print("Vectors:", len(vectors), "Dim:", len(vectors[0]))
    
    v0, v1, v2 = map(np.array, vectors)
    print("cos(text0, text1) ~", float(v0 @ v1))  # should be high (~0.8+)
    print("cos(text0, text2) ~", float(v0 @ v2))

if __name__ == "__main__":
    main()