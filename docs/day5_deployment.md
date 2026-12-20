# L10 Azure deployment

## Azure AI Foundry

Set these environment variables:

- `MODE=live`
- `PROJECT=sales-proposal`
- `AZURE_FOUNDRY_ENDPOINT=<your Foundry project or model endpoint>`
- `AZURE_FOUNDRY_API_KEY=<key stored in Key Vault or supplied by managed identity>`
- `AZURE_FOUNDRY_API_VERSION=2024-10-21`
- `LLM_MODEL=<your Foundry deployment name>`

Example Azure setup:

```env
MODE=live
PROJECT=sales-proposal
AZURE_FOUNDRY_ENDPOINT=https://<resource-name>.openai.azure.com/
AZURE_FOUNDRY_API_KEY=<your-key>
AZURE_FOUNDRY_API_VERSION=2024-10-21
LLM_MODEL=<your-Azure-deployment-name>
```

Never commit keys. Use Azure Key Vault and managed identity for a real deployment.

## Containers

Deploy the FastAPI agent to Azure Container Apps first. Deploy Express and React through the same Container Apps environment or separate public endpoints. Set `AGENT_URL` in Express to the agent internal service URL.

## Health check

```bash
curl https://<agent-host>/health
```

Expected status:

```json
{"status":"ok","mode":"live","project":"sales-proposal","day":"day5"}
```

## Rollback

Keep the previous container image revision. Route 100% traffic back to it, verify `/health`, and redeploy only after smoke tests pass.
