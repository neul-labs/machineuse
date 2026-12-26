# Deployment verification

Use this checklist after starting Machineuse with Docker Compose. It helps confirm that the main services are reachable before you connect an automation client.

## Before you start

- Confirm that Docker is running.
- Copy the example environment file and review every value.
- Change any default password before exposing a service beyond your local machine.
- Note the ports used by the API, the user interface and any browser containers.

## Checks

1. Start the stack with the Compose file that matches your setup.
2. List the containers and confirm that each expected service is running.
3. Open the user interface and confirm that the page loads without errors.
4. Check the API health or documentation route named in the README.
5. Create or request a browser session and confirm that it reaches a ready state.
6. Close the session and confirm that its resources are released.
7. Review the service logs for repeated restarts or connection errors.

## If a check fails

Record the service name, the command you ran, the relevant log lines and whether the problem affects a local or distributed setup. Remove passwords, tokens and private addresses before sharing logs in an issue.
