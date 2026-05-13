# e-boekhouden-mcp

> **Disclaimer:** This project is in no way affiliated with, endorsed by, or
> associated with e-Boekhouden.nl or its maker. It is an independent,
> community-built tool that happens to talk to their public REST API.

An [MCP](https://modelcontextprotocol.io) server that exposes the
[e-boekhouden.nl](https://www.e-boekhouden.nl) REST API as tools so AI
assistants (Claude, etc.) can read and write your bookkeeping data.

> **100% AI-generated, 0% code reviewed.**
> This project was built entirely through Claude Code. It works, but treat it
> accordingly: read the code before you trust it with your financial data.

---

## Security warning — protect your API token

Your `EBOEKHOUDEN_ACCESS_TOKEN` grants full access to your administration.

- **Never commit it to Git.** Once pushed to a public repo it will be found by
  scanners within minutes and misused.
- Store it only in your `.env` file (already in `.gitignore`) or pass it
  through your MCP client's environment configuration.
- Rotate it immediately if you suspect it leaked.

---

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended)
- An e-boekhouden.nl account with API access enabled
  (Settings → Koppelen → API-sleutel)

---

## Installation

```bash
git clone https://github.com/adriaandejonge/e-boekhouden-mcp.git
cd e-boekhouden-mcp
uv sync
```

Copy the example env file and fill in your token:

```bash
cp .env.example .env
# then edit .env
```

`.env`:

```dotenv
EBOEKHOUDEN_ACCESS_TOKEN=your_api_token_here
EBOEKHOUDEN_SOURCE=MCP
```

`EBOEKHOUDEN_SOURCE` is a label (max 10 chars) that appears in the e-Boekhouden
session log so you can tell API calls apart from browser sessions.

---

## MCP configuration

Add the server to your MCP client config. For **Claude Desktop**
(`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "e-boekhouden": {
      "command": "uv",
      "args": [
        "run",
        "--directory", "/absolute/path/to/e-boekhouden-mcp",
        "e-boekhouden-mcp"
      ],
      "env": {
        "EBOEKHOUDEN_ACCESS_TOKEN": "your_api_token_here",
        "EBOEKHOUDEN_SOURCE": "MCP"
      }
    }
  }
}
```

Passing the token via `env` in the MCP config is the safest approach — you
never need to write it to disk at all. If you prefer a `.env` file, omit the
`env` block; the server loads `.env` automatically on startup.

For **Claude Code** (`.claude/settings.json` in your project or
`~/.claude/settings.json` globally):

```json
{
  "mcpServers": {
    "e-boekhouden": {
      "command": "uv",
      "args": [
        "run",
        "--directory", "/absolute/path/to/e-boekhouden-mcp",
        "e-boekhouden-mcp"
      ]
    }
  }
}
```

---

## Available tools

| Area | Tools |
|---|---|
| Session | `logout` |
| Administrations | `list_administrations`, `list_linked_administrations` |
| Cost centers | `list_cost_centers`, `get_cost_center`, `create_cost_center`, `update_cost_center`, `delete_cost_center` |
| Email templates | `list_email_templates` |
| Relations | `list_relations`, `get_relation`, `create_relation`, `update_relation` |
| Ledgers | `list_ledgers`, `get_ledger`, `create_ledger`, `update_ledger` |
| Products/Services | `list_products`, `get_product`, `create_product`, `update_product` |
| Invoices | `list_invoices`, `get_invoice`, `create_invoice` |
| Mutations | `list_mutations`, `get_mutation`, `create_mutation` |
| Members | `list_members`, `get_member`, `create_member`, `update_member` |

---

## Known missing functionality

The e-boekhouden.nl REST API does not currently expose everything the web app
can do. Notable gaps:

- **Digital archive / attachments** — uploading or downloading receipts,
  invoices, and other documents is not available through the API.
  If you have found an undocumented endpoint for this, please open an issue or
  PR — we would love to know.
- Quote (offerte) management
- Bank import / reconciliation flows
- Some advanced reporting endpoints

---

## Building AgentSkills around this MCP

Raw MCP tools are building blocks. The real value comes from wrapping them in
higher-level **AgentSkills** (custom Claude Code slash commands) tailored to
your own bookkeeping process. Some examples:

- `/process-expenses` — read a folder of receipts, create mutations, and
  archive them
- `/monthly-close` — summarise mutations for a period, flag anomalies
- `/send-invoices` — iterate open invoices and trigger email delivery
- `/sync-relations` — reconcile your CRM export with e-boekhouden relations

See the [Claude Code skills documentation](https://docs.anthropic.com/claude-code)
for how to build and share skills.

---

## Contributing

PRs and issues are welcome, especially for:

- Missing API endpoints (please link the official API docs)
- Bug reports with minimal reproduction steps
- Additional AgentSkill examples

---

## License

[MIT](LICENSE)
