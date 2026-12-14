# MCP Server for Veryfi Document Processing

## Overview

A Model Context Protocol (MCP) server implementation that integrates with Veryfi for data extraction from documents


## Setup

### Get your Veryfi client_id and API key
Log into [https://app.veryfi.com](https://app.veryfi.com), then navigate to [https://app.veryfi.com/api/settings/keys/](https://app.veryfi.com/api/settings/keys/)

### Client-scoped keys (recommended)

Client-scoped API keys start with `vrfk_`. They are sent as
`Authorization: Bearer <key>`, so you only need `VERYFI_CLIENT_ID` and
`VERYFI_API_KEY`; `VERYFI_USERNAME` is not required.

```bash
VERYFI_CLIENT_ID="your-client-id"
VERYFI_API_KEY="vrfk_your-client-scoped-key"
```

### Legacy keys

Legacy API keys (any key that does not start with `vrfk_`) keep working. They are
sent as `Authorization: apikey <username>:<key>`, so `VERYFI_USERNAME` is required:

```bash
VERYFI_CLIENT_ID="your-client-id"
VERYFI_USERNAME="your-username"
VERYFI_API_KEY="your-legacy-api-key"
```

With either key type the server always sends your `CLIENT-ID` header.


### With Claude Desktop

Modify claude_desktop_config.json to include this:

Do not set environment variables here. It will cause confusion if the enviroment
variables used by the MCP server differ from those used by your other code.

Instead, setting them in your execution environmont or using a .env file.

```
{
    "mcpServers": {
        "veryfi": {
            "command": "uv",
            "args": [
                "--directory",
                "path/to/mcp-server",
                "run",
                "src/server.py"
            ],
            "env": {}
        }
    }
}
```


## Development Setup

### Local Development

1. Clone the repository
2. Create a `.env` file with the following variables:

   ```bash
   VERYFI_CLIENT_ID="veryfi-client-id-goes-here"
   VERYFI_API_KEY="vrfk_veryfi-client-scoped-key-goes-here"
   # Only needed for legacy (non-vrfk_) API keys:
   # VERYFI_USERNAME="veryfi-username-goes-here"
   ```

Alternatively, you can set your environment variables
in your execution environment. For example, on a Mac,
append this to your ~/.zprofile
```bash
export VERYFI_CLIENT_ID="veryfi-client-id-goes-here"
export VERYFI_API_KEY="vrfk_veryfi-client-scoped-key-goes-here"
# Only needed for legacy (non-vrfk_) API keys:
# export VERYFI_USERNAME="veryfi-username-goes-here"
```


3. Install dependencies:

   ```bash
   pip install uv
   uv sync
   ```

4. Run the server locally:

   ```bash
   uv run mcp dev src/server.py
   ```

### Testing

Run the test suite with:

```bash
uv run pytest
```

