# Deployment verification

Use this checklist after starting Machineuse with Docker Compose. It helps confirm that the main services are reachable before you connect an automation client.

## Before you start

- Confirm that Docker is running.
- Review the `environment` and `ports` settings in the selected Compose file.
- Change any default password before exposing a service beyond your local machine.
- Note the ports used by the API, the user interface and any browser containers.

## Checks

1. From the repository root, check the stack you started. Both configurations use host port 8000, so choose one:
   - Single node: `docker compose -f docker-compose.yml ps --all` should show `machineuse-api`. If you started it with the `with-postgres` profile, use `docker compose -f docker-compose.yml --profile with-postgres ps --all` and check `postgres` too.
   - Distributed: `docker compose -f docker-compose.distributed.yml ps --all` should show `control-plane`, `worker-1`, `worker-2` and `postgres`.
2. Confirm the expected services are running and their health checks pass. Run `curl -f http://localhost:8000/health` on the host. Expect a successful exit and a health response from the API or control plane.
3. Optional UI check: neither Compose file starts a UI service. For a local check with Node.js and npm installed, follow the [UI setup](../machineuse-ui/README.md): run `npm install` and `npm run dev` in `machineuse-ui/`, then open the local URL printed by Vite. Confirm the page loads and can reach the API.
4. Create or request a browser session and confirm that it reaches a ready state.
5. Close the session and confirm that its resources are released.
6. Check `docker compose -f docker-compose.yml logs --tail=100 machineuse-api` for repeated restarts or connection errors. For the distributed stack, use `docker compose -f docker-compose.distributed.yml logs --tail=100 control-plane worker-1 worker-2`.

## If a check fails

Record the service name, the command you ran, the relevant log lines and whether the problem affects a local or distributed setup. Remove passwords, tokens and private addresses before sharing logs in an issue.
