# Connected example

These two files are one nested model. The root defines the block; its child graph
implements the block's operation and returns its public results. Context/code are
omitted to focus on connections and refinement. In an initialized model, the root
block uses `context: "goal.md"`. Create goal.md, glossary.md and adr/ as specified
by the [portable schema](../assets/SCHEMA.md#scaffold-and-documents).
This example adds no rules beyond that schema.

`graph.json`:

```json
{
  "version": 7,
  "id": "review-workflow",
  "owner": null,
  "nodes": [
    {
      "id": "review",
      "type": "start",
      "name": "Review package",
      "connections": [
        {
          "type": "transition",
          "target": {
            "graph": "graph.json",
            "node": "apply-package",
            "operation": "apply"
          }
        }
      ]
    },
    {
      "id": "apply-package",
      "type": "block",
      "name": "Apply package",
      "operations": [
        {
          "id": "apply",
          "name": "Apply reviewed package",
          "results": [
            {
              "id": "applied",
              "name": "Package applied"
            },
            {
              "id": "conflict",
              "name": "Preconditions changed"
            },
            {
              "id": "write-error",
              "name": "Writing failed; review required"
            }
          ]
        }
      ],
      "subgraph": "apply-package/graph.json",
      "connections": [
        {
          "type": "transition",
          "on": "applied",
          "target": {
            "graph": "graph.json",
            "node": "accepted"
          }
        },
        {
          "type": "transition",
          "on": "conflict",
          "target": {
            "graph": "graph.json",
            "node": "review-needed"
          }
        },
        {
          "type": "transition",
          "on": "write-error",
          "target": {
            "graph": "graph.json",
            "node": "failed"
          }
        }
      ]
    },
    {
      "id": "accepted",
      "type": "outcome",
      "name": "Accepted",
      "connections": []
    },
    {
      "id": "review-needed",
      "type": "outcome",
      "name": "Renew review",
      "connections": []
    },
    {
      "id": "failed",
      "type": "outcome",
      "name": "Inspect write failure",
      "connections": []
    },
    {
      "id": "workspace-files",
      "type": "block",
      "name": "Workspace files",
      "connections": []
    }
  ],
  "knowledge": {
    "goal": "goal.md",
    "adrs": [],
    "glossary": "glossary.md"
  }
}
```

`apply-package/graph.json`:

```json
{
  "version": 7,
  "id": "apply-package-internals",
  "owner": {
    "graph": "../graph.json",
    "node": "apply-package"
  },
  "nodes": [
    {
      "id": "apply",
      "type": "start",
      "name": "Apply reviewed package",
      "connections": [
        {
          "type": "transition",
          "target": {
            "graph": "graph.json",
            "node": "current"
          }
        }
      ]
    },
    {
      "id": "current",
      "type": "decision",
      "name": "Check current hashes",
      "cases": [
        {
          "id": "fresh",
          "name": "All expected hashes match"
        },
        {
          "id": "stale",
          "name": "At least one expected hash differs"
        }
      ],
      "connections": [
        {
          "type": "reads",
          "target": {
            "graph": "../graph.json",
            "node": "workspace-files"
          }
        },
        {
          "type": "transition",
          "on": "fresh",
          "target": {
            "graph": "graph.json",
            "node": "write-files",
            "operation": "write"
          }
        },
        {
          "type": "transition",
          "on": "stale",
          "target": {
            "graph": "graph.json",
            "node": "conflict"
          }
        }
      ]
    },
    {
      "id": "write-files",
      "type": "block",
      "name": "Write files",
      "operations": [
        {
          "id": "write",
          "name": "Write reviewed files",
          "results": [
            {
              "id": "written",
              "name": "Writing completed"
            },
            {
              "id": "failed",
              "name": "Writing failed"
            }
          ]
        }
      ],
      "connections": [
        {
          "type": "writes",
          "target": {
            "graph": "../graph.json",
            "node": "workspace-files"
          }
        },
        {
          "type": "transition",
          "on": "written",
          "target": {
            "graph": "graph.json",
            "node": "applied"
          }
        },
        {
          "type": "transition",
          "on": "failed",
          "target": {
            "graph": "graph.json",
            "node": "write-error"
          }
        }
      ]
    },
    {
      "id": "applied",
      "type": "outcome",
      "name": "Package applied",
      "connections": []
    },
    {
      "id": "conflict",
      "type": "outcome",
      "name": "Preconditions changed",
      "connections": []
    },
    {
      "id": "write-error",
      "type": "outcome",
      "name": "Writing failed; review required",
      "connections": []
    }
  ]
}
```
