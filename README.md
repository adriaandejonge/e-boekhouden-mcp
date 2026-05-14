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

## Known API limitations

These are confirmed gaps discovered through live use. They reflect the state of
the e-boekhouden.nl REST API, not this MCP server — there is nothing to fix here
unless the upstream API adds the endpoints.

### Mutations are immutable via API

`/v1/mutation` only supports `GET` (list/get) and `POST` (create). There is no
`PUT`, `PATCH`, or `DELETE`. Once a mutation is created through the API you
cannot correct it programmatically — you must edit or delete it through the
e-boekhouden web interface.

This means: if you book a mutation with a wrong amount, wrong ledger, or a typo
in the description, there is no way to fix it without leaving the API. Keep
drafts and validate carefully before calling `create_mutation`.

### Filter operators must be in the query key, not the value

The API documentation describes filter syntax as `?parameter[gt]=value`, but
this is easy to get wrong. If you pass the operator as a value prefix
(`?date=[gt]2026-01-01`) you get an HTTP 400 with `"Invalid argument(s) for
filter."` This MCP server handles the translation automatically via
`_expand_filters()` in `client.py` — pass `"[gte]2026-01-01"` as the value and
it will be rewritten to the correct query key before the request is sent.

### `create_mutation` quirks

- **`ledgerId` is required** at the top level (the header/contra account). The
  API rejects mutations without it even though the field is not always mentioned
  in documentation examples.
- **`relationId` must be top-level** for type 1 (inkoopfactuur) and inside each
  row for type 4 (betaling factuur). For types 5 and 6, the API rejects
  `relationId` entirely — omit it.
- **`creditDebit` is not accepted** in row objects. The API derives the debit/
  credit direction from the mutation type and ledger; passing it explicitly
  causes a validation error.
- **Description is capped at 50 characters** (API-enforced, silently truncated
  or rejected depending on the endpoint).

### Other missing functionality

- **Digital archive / attachments** — uploading or downloading receipts and
  invoices is not available through the API. If you find an undocumented
  endpoint for this, please open an issue or PR.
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
