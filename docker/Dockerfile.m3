# Module 3 image: the gigkit sandbox plus what the course MCP servers need.
FROM agent-sandbox:gigkit
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir fastmcp mcp sqlite-vec sentence-transformers uvicorn starlette
ENV HF_HOME=/opt/hf
RUN python3 -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
ENV HF_HUB_OFFLINE=1
