# Hostinger Docker Manager deployment

The Compose project uses published container images; Docker Manager does not need to build an image. Use a dedicated project name. Submit `hostinger.compose.yml` and set:

```dotenv
APP_HOST=your-public-hostname
APP_REVISION=full-git-commit-sha
```

The hostname must reach the VPS's existing Traefik instance, with the `websecure` entry point, Docker discovery, and the `letsencrypt` resolver. The project does not publish its own host ports. Only the app is registered with Traefik.

On first startup the app pins its checkout to `APP_REVISION`, downloads the checksum-verified multilingual E5 index, and imports the full source corpus into HydraDB. For optional live answers, add `LLM_API_KEY` in the Docker Manager project's environment variables. The deployed model is OpenAI `gpt-6-luna`. Without a key, the workspace still provides evidence retrieval. Benchmark Arena reads the existing benchmark artifacts, which retain their recorded model and settings.

To check the public deployment:

```sh
curl -fsS "https://$APP_HOST/api/status"
curl -fsS "https://$APP_HOST/api/investigate" \
  -H 'Content-Type: application/json' \
  -d '{"question":"When does SRO 182-AIN/2010 take effect under the baggage rules?",
       "date":"2010-07-01","systems":["temporal_graph_v2"],"generate":false}'
```

The graph token is generated inside a private named volume. Keep the data and token volumes when updating the stack. The graph has no host-facing port.
