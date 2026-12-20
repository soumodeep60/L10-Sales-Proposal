"""All settings come from the repo-root .env file (copy .env.example to .env).

JS view: this is like reading process.env in a Node config.js.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]          # repo root (capstone-starter/)
load_dotenv(ROOT / ".env")

MODE = os.getenv("MODE", "mock")                     # CHANGE: "mock" (no keys needed) or "live"
PROJECT = os.getenv("PROJECT", "sales-proposal")     # L10 Sales Proposal Builder

# Large model (LLM). Azure OpenAI is used when AZURE_OPENAI_ENDPOINT is set.
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")         # on Azure: your deployment name
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_FOUNDRY_ENDPOINT",
                                  os.getenv("AZURE_OPENAI_ENDPOINT", ""))
AZURE_OPENAI_API_KEY = os.getenv("AZURE_FOUNDRY_API_KEY",
                                 os.getenv("AZURE_OPENAI_API_KEY", ""))
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_FOUNDRY_API_VERSION",
                                      os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"))
AZURE_FOUNDRY_ENDPOINT = os.getenv("AZURE_FOUNDRY_ENDPOINT", "")
AZURE_FOUNDRY_API_KEY = os.getenv("AZURE_FOUNDRY_API_KEY", "")

# Small model (SLM) served by vLLM or Ollama. Both speak the OpenAI API, so only the base URL changes.
SLM_BASE_URL = os.getenv("SLM_BASE_URL", "http://localhost:8000/v1")   # vLLM default; Ollama: http://localhost:11434/v1
SLM_API_KEY = os.getenv("SLM_API_KEY", "not-needed")
SLM_MODEL = os.getenv("SLM_MODEL", "microsoft/Phi-3-mini-4k-instruct")
SLM_CONTEXT_WINDOW = int(os.getenv("SLM_CONTEXT_WINDOW", "4096"))      # tokens the SLM can read at once

PROJECTS_DIR = ROOT / "projects"
REPORTS_DIR = ROOT / "reports"
MODELS_FILE = ROOT / "config" / "models.yaml"
