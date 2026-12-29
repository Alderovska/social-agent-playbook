# meta-organic MCP server

Own MCP server for Meta organic content (Facebook Pages + Instagram) and ads
(Marketing API, `meta_ads_*` tools), a thin wrapper over the Graph API. Python 3.9+, standard library only, stdio transport.

Files: `server.py` (MCP), `meta_graph.py` (reusable Graph client: publish,
schedule, delete, comments, insights; can be imported by a scheduler),
`selftest.py` (safe end-to-end test), `install.sh` / `uninstall.sh`.

Install (macOS): `./install.sh ~/.config/<client>/meta-tokens.env [default-account]`

Configuration: only via the tokens file / env (`META_PAGE_TOKEN_<KEY>`,
optional `META_PAGE_ID_<KEY>`, `META_IG_USER_ID_<KEY>`, `META_GRAPH_VERSION`,
`META_DEFAULT_ACCOUNT`). No ids are hardcoded. Tokens never leave the file:
they go only in the Authorization header and are scrubbed from errors.

Safety: write tools are dry runs unless `confirm=true`. Facebook posts default
to unpublished; Instagram defaults to a container only.

Staff guide: instructions-library/facebook/23-organic-connector.md

Ads part (`meta_ads.py`): needs `META_ADS_TOKEN_<KEY>` in the tokens file (system-user
token with ads_read + ads_management; falls back to `META_SYSTEM_TOKEN_<KEY>`).
Campaigns, ad sets and ads are always created PAUSED. Activation is off unless
`META_ADS_ALLOW_ACTIVATE=1`. Optional allow-list `META_AD_ACCOUNTS=act_1,act_2`.
Test: `python3 selftest_ads.py [--account act_...] [--write]`.
Staff guide: instructions-library/facebook/20-ads-mcp.md (route B).
