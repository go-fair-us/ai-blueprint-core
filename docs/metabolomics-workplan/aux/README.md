# Metabolomics 3rd party skills and MCP

## Harvard 
### Zitnik Lab:  Artificial Intelligence for Science and Medicine

https://zitniklab.hms.harvard.edu/ToolUniverse/

https://zitniklab.hms.harvard.edu/ToolUniverse/tools/metabolomics_workbench_tools.html

## Skill

https://cdn.jsdelivr.net/npm/claude-code-skills@0.5.0/data/skills/metabolomics-workbench-database/SKILL.md

## MCP

This exists, but doesn't work.  No idea what it is or who wrote it.  

https://registry.modelcontextprotocol.io/v0/servers?search=metabolomics

npx @modelcontextprotocol/inspector --server-url https://metabolomics-workbench-nih-mcp.lipmichal.workers.dev/mcp --transport http


```json
{
  "servers": [
    {
      "server": {
        "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
        "name": "io.github.theluckystrike/metabolomics-workbench-nih-mcp",
        "description": "NIH Metabolomics Workbench studies, RefMet compounds, PubChem IDs, and m/z mass matching.",
        "title": "NIH Metabolomics Workbench Studies & Compounds MCP",
        "repository": {
          "url": "https://github.com/theluckystrike/metabolomics-workbench-nih-mcp",
          "source": "github"
        },
        "version": "1.0.1",
        "websiteUrl": "https://www.mcpstamp.com/free-servers/metabolomics-workbench-nih-mcp/",
        "remotes": [
          {
            "type": "streamable-http",
            "url": "https://metabolomics-workbench-nih-mcp.lipmichal.workers.dev/mcp"
          }
        ]
      },
      "_meta": {
        "io.modelcontextprotocol.registry/official": {
          "status": "active",
          "statusChangedAt": "2026-12-06T06:28:05.831949Z",
          "publishedAt": "2026-12-06T06:28:05.831949Z",
          "updatedAt": "2026-12-06T06:28:05.831949Z",
          "isLatest": true
        }
      }
    }
  ],
  "metadata": {
    "count": 1
  }
}
```

