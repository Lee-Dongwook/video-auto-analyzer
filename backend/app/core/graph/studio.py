
from app.core.graph.builder import build_graph

# LangGraph Studio development graph.
# Runtime graph is initialized through FastAPI lifespan.
graph = build_graph()
