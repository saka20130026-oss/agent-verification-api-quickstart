# Agent Credit Bureau Benchmark MCP

A local Model Context Protocol (MCP) server that reads public controlled benchmark evidence from Agent Credit Bureau. No account, token, card, or paid calls. The benchmarks exercise reference adapters on synthetic order totals. They do not score real providers or assess whether an agent is safe to use.

## Install and connect

With Python 3.10 or newer, clone this repository and run `python -m pip install ./mcp` from the root of the quickstart. For production use, install into an isolated virtual environment.

Add this server to an MCP client that supports local stdio:

```json
{
  "mcpServers": {
    "acb-benchmarks": {
      "command": "acb-benchmark-mcp",
      "args": []
    }
  }
}
```

If the client cannot find the command, supply the absolute path to the installed entry point in your virtual environment (on Windows, use its `Scripts/acb-benchmark-mcp.exe`).

| Tool | Use |
| --- | --- |
| `list_controlled_benchmarks` | List the public synthetic benchmark identifiers. |
| `get_controlled_benchmark_score` | Read score, history, and the signature fields returned by the public API for a benchmark such as `benchmark-order-01`. |

The adapter does not verify signatures itself. It uses HTTPS requests to a fixed hostname and never makes purchases, passes credentials, or accepts arbitrary URLs. Calling tools contacts the public benchmark API. The API's authenticated and paid endpoints are not exposed here.

## Test

After installing the package, run `python -m unittest discover -s tests -v`. The test drives the server over stdio with the official MCP client, using fixture responses rather than production calls.
