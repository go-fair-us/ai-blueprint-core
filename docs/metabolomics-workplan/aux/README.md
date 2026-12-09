# Metabolomics 3rd party skills and MCP

## Harvard 
### Zitnik Lab:  Artificial Intelligence for Science and Medicine

https://zitniklab.hms.harvard.edu/ToolUniverse/

https://zitniklab.hms.harvard.edu/ToolUniverse/tools/metabolomics_workbench_tools.html

## Skill

https://cdn.jsdelivr.net/npm/claude-code-skills@0.5.0/data/skills/metabolomics-workbench-database/SKILL.md

## MCP

## MCP servers that reference the Metabolomics Workbench

1. **NIH Metabolomics Workbench Studies & Compounds MCP**
   - Directory page: https://www.mcpstamp.com/free-servers/metabolomics-workbench-nih-mcp/
   - Hosted endpoint: https://mcp-cluster-16.lipmichal.workers.dev/metabolomics-workbench-nih-mcp/mcp
   - Registry ID: `io.github.theluckystrike/metabolomics-workbench-nih-mcp`
   - Dedicated to MW, community-made. Its 5 read-only tools cover study summary, study factors, compound by PubChem CID, RefMet name, and m/z + adduct. Published Dec 6, 2026.

2. **mwb-api**
   - https://github.com/kevincoakley/mcp/tree/main/mwb-api
   - Dedicated to MW, written by Kevin Coakley (SDSC) in Python. Its 13 tools are all on the study side of the API, with no compound or RefMet tools.

3. **metabolome-mcp**
   - https://github.com/contextualizer-ai/metabolome-mcp
   - Dedicated to MW, from the contextualizer-ai org, in Python. Its 3 tools cover study samples and factors, analysis IDs, and mwTab output.

4. **ToolUniverse**
   - https://github.com/mims-harvard/ToolUniverse
   - A broad server from the Harvard Zitnik lab, with about 1,850 stars. Its 8 MW tools cover studies, compounds, RefMet, m/z, exact mass, phenotype, and gene/protein lookups.

5. **scikit (biorouter)**
   - https://github.com/achillesrasquinha/scikit
   - A broad server over 299 life-science APIs. Its 2 MW operations are study title search and RefMet lookup.

6. **Biomedical Knowledge Lookup**
   - https://github.com/JonasHeinickeBio/biomedical-knowledge-lookup
   - A broad server over 106 sources. Its MW adapter does RefMet matching, study search, and study details.

### Related: CFDE MCP (does not call the MW API)
- **cfde-mcp**, from the CFDE Data Resource Center (Ma'ayan Lab): https://github.com/MaayanLab/DRC-Portals/tree/main/cfde-mcp
- Hosted endpoint: https://mcp.cfde.cloud/mcp (requires an API key)


### Other notes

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

