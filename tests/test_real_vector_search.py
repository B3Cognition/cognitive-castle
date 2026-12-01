"""Verify LanceDB vector retrieval with Castle's default production embedder."""

import math

import pytest


@pytest.mark.model_integration
def test_pinned_bge_m3_vector_search(tmp_path, monkeypatch):
    from huggingface_hub import snapshot_download

    from cognitive_castle.backends.lancedb_backend import LanceDBBackend

    snapshot = snapshot_download(
        "BAAI/bge-m3",
        revision="5617a9f61b028005a4858fdac845db406aefb181",
        token=False,
        allow_patterns=[
            "1_Pooling/config.json",
            "config*.json",
            "modules.json",
            "pytorch_model.bin",
            "sentence_bert_config.json",
            "sentencepiece.bpe.model",
            "special_tokens_map.json",
            "tokenizer*.json",
        ],
    )
    monkeypatch.setenv("CASTLE_EMBEDDER_MODEL", snapshot)
    monkeypatch.delenv("CASTLE_EMBEDDER_DIM", raising=False)
    backend = LanceDBBackend()
    try:
        collection = backend.get_collection(str(tmp_path), "castle_drawers", create=True)
        collection.add(
            ids=["decision", "other"],
            documents=[
                "Atlas chose SQLite as the embedded database to support offline persistence.",
                "The orchard crew harvests apples and pears in autumn.",
            ],
        )
        result = collection.query(
            query_texts=["Which database did Atlas choose for offline storage?"],
            n_results=2,
            include=["distances", "embeddings"],
        )
        assert result.ids == [["decision", "other"]]
        assert result.distances[0][0] < result.distances[0][1]
        vector = result.embeddings[0][0]
        assert len(vector) == 1024
        assert math.isclose(math.hypot(*vector), 1.0, abs_tol=1e-4)
    finally:
        backend.close()
