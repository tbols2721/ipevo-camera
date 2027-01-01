# Agent guide

Read README.md and PRIVACY.md before working on the camera plugin.

- server.py exposes the local stdio MCP interface; camera.py and controls.py handle capture and Linux V4L2/GStreamer controls. Keep .mcp.json, .codex-plugin/ and .agents/plugins/ interfaces consistent.
- Use supported driver-advertised controls and explicit camera selection. Never enable background capture, networking, or covert observation. Do not photograph, store or send personal documents or change device settings without authorization.
- Run `/usr/bin/python3 -m unittest -v` with the documented system Python/GStreamer dependencies. Prefer synthetic GStreamer sources and mocked discovery; do not require a physical camera in CI. Report real hardware tests separately.
- Preserve the stdio protocol (diagnostics on stderr), saved output location/privacy contract, licenses, secret scan and CodeQL gates. Do not commit images, device-specific identifiers, personal data, credentials or generated captures.
