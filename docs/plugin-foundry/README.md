# ASH Plugin Foundry

The ASH Plugin Foundry is the birthplace and stewardship workflow for ASH tools and public-facing plugins. It turns a proposed tool into a reviewed, documented, versioned package with clear data boundaries and an accountable release path.

## Foundry lifecycle

1. **Seed** — record the user problem, intended audience, and the smallest useful capability.
2. **Shape** — define inputs, outputs, data sources, permissions, and failure behavior.
3. **Build** — implement one focused capability behind a stable contract.
4. **Prove** — test normal, invalid, empty, stale, denied, and degraded cases.
5. **Review** — verify provenance, privacy, accessibility, security, licensing, and claims.
6. **Package** — version the plugin, publish documentation, support, privacy, and terms pages.
7. **Release** — submit to the intended directory; publication occurs only after platform review and publisher authorization.
8. **Tend** — monitor changes, respond to issues, rotate credentials, and retire unsafe or unsupported capabilities.

A ZIP, a private ChatGPT plugin, a GitHub repository, and a publicly listed plugin are different release states. Never label one as another.

## Foundry principles

- Small, composable tools; explicit contracts.
- Source provenance and uncertainty remain visible.
- Least privilege and read-only by default.
- No credentials, private keys, seed phrases, or personal data in source control.
- Sandbox and synthetic fixtures before external integrations.
- No silent provider failover for consequential actions.
- Human review for publication and irreversible operations.
- Natural-world information is contextual and source-attributed; it is not represented as guaranteed ecological, medical, legal, or safety advice.

## First portfolio

See catalog.yaml for initial plugin concepts, intended capability boundaries, and release states. These are design seeds, not claims that the integrations already exist.

## Financial foundation

ASH Finance follows the provider-neutral ASH Financial Tunnel model:
- providers are candidates until official developer access and capability tests are verified;
- environment states are explicit: INTERNAL_SIMULATOR, SANDBOX, TESTNET, LIVE;
- default execution is SIMULATION_ONLY;
- transaction previews bind amount, destination, provider, network, fees, expiry, and risk checks;
- any material change invalidates prior approval;
- settlement is verified against authoritative provider status and reconciled to an append-only ledger.

No real-money movement is enabled by this portfolio declaration.
