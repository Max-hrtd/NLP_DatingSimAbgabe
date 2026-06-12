from rag import RAGPipeline


def test_return_type_is_string():
    pipeline = RAGPipeline()
    result = pipeline.query("max", "irgendwas")
    assert isinstance(result, str)


def test_unknown_character_returns_empty_string():
    pipeline = RAGPipeline()
    result = pipeline.query("unknown_character_xyz", "test")
    assert result == ""
