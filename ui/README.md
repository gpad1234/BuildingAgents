# Building Agents Learning UI

A React learning companion for `BuildingAgents`. It includes:

- an overview of the agent loop and repository mental model;
- a progress-tracked 11-chapter learning path based on `guide.md`;
- searchable scenario cards for framework examples, domain agents, protocols, observability, and fine-tuning;
- copyable setup and run commands.

## Start

From the repository root:

```bash
cd ui
./start-ui.sh
```

Then open **http://127.0.0.1:5173**.

The launcher uses the project-local Node runtime downloaded under `ui/.tools`; it does not install Node system-wide.

## Build

```bash
cd ui
export PATH="$PWD/.tools/node-v22.24.0-darwin-x64/bin:$PATH"
export NPM_CONFIG_CACHE="$PWD/.npm-cache"
npm run build
```

The production bundle is written to `ui/dist/`.

## Progress

Completed chapters are stored in browser `localStorage` under `building-agents-ui:progress`. Clearing site data resets progress.
