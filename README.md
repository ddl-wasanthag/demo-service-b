# Service B

Middle of the chain. Called by Service A; calls Service C.  
Also handles the bi-directional return call from Service C via `/ping`.

See the [top-level README](../README.md) for full deployment instructions.

## Endpoints

| Method | Path     | Description                                               |
|--------|----------|-----------------------------------------------------------|
| GET    | `/`      | Health check                                              |
| GET    | `/hello` | Called by A — calls Service C, returns combined response  |
| GET    | `/ping`  | Called by C (bi-directional leg) — responds without calling back |

## Environment variables

| Variable        | Required | Description                                        |
|-----------------|----------|----------------------------------------------------|
| `SERVICE_TOKEN` | Yes      | Shared secret for authenticating service requests  |
| `SERVICE_C_URL` | Yes      | Vanity URL of Service C, e.g. `https://<host>/apps/demo-service-c` |
| `PORT`          | No       | Port to listen on (default: `8888`)                |
| `VERIFY_SSL`    | No       | Set to `false` to disable SSL verification (not recommended in production) |
