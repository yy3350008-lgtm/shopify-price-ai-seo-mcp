FROM python:3.12-slim
LABEL io.modelcontextprotocol.server.name="io.github.yy3350008-lgtm/shopify-price-ai-seo-mcp"
LABEL org.opencontainers.image.source="https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp"
LABEL org.opencontainers.image.description="Zero-dependency MCP Server & CLI for Shopify Price/Stock Monitoring and AI SEO / GEO Auditing"
LABEL org.opencontainers.image.licenses="MIT"

WORKDIR /app
COPY pyproject.toml README.md LICENSE shopify_seo_mcp.py ./
COPY examples ./examples

RUN useradd --create-home --shell /bin/sh mcpuser && chown -R mcpuser:mcpuser /app
USER mcpuser

ENTRYPOINT ["python", "/app/shopify_seo_mcp.py", "mcp"]
