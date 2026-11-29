"""Crée (si besoin) et met à jour les 3 Spaces Docker sur Hugging Face.

Usage :  HF_TOKEN=hf_xxx HF_USERNAME=moi python scripts/deploy_hf.py
Configure aussi les variables CATALOGUE_URL / NOTIFICATIONS_URL du service Commandes
pour qu'il appelle les autres Spaces par HTTP.
"""
import os
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {"catalogue": "pme-catalogue", "commandes": "pme-commandes", "notifications": "pme-notifications"}

token, user = os.environ["HF_TOKEN"], os.environ["HF_USERNAME"]
api = HfApi(token=token)


def url(space):
    return f"https://{user.lower()}-{space}.hf.space"


for folder, space in SERVICES.items():
    repo = f"{user}/{space}"
    api.create_repo(repo, repo_type="space", space_sdk="docker", exist_ok=True)
    if folder == "commandes":
        api.add_space_variable(repo, "CATALOGUE_URL", url(SERVICES["catalogue"]))
        api.add_space_variable(repo, "NOTIFICATIONS_URL", url(SERVICES["notifications"]))
    api.upload_folder(repo_id=repo, repo_type="space", folder_path=str(ROOT / folder),
                      ignore_patterns=["tests/*", "__pycache__/*", "*.pyc", "data/*.db"],
                      commit_message=f"Deploy {folder}")
    print(f"✅ {folder:14s} -> {url(space)}")
