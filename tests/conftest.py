import os
import pytest

# Set env before handlers are imported
os.environ.setdefault("BUCKET_NAME", "images-bucket")
os.environ.setdefault("TABLE_NAME", "ImagesTable")

@pytest.fixture(autouse=True)
def env_setup(monkeypatch):
    # Use moto's default; no endpoint_url here (moto intercepts)
    monkeypatch.setenv("BUCKET_NAME", "images-bucket")
    monkeypatch.setenv("TABLE_NAME", "ImagesTable")
