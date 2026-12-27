# Frequently asked questions

## What is MachineUse?

MachineUse is a system for distributed container management for browser automation at scale. It brings together an API, a command line interface and a user interface for managing browser sessions across containers.

## How do I run it locally?

Follow the setup instructions in the README. The repository includes Docker Compose files for a local setup and for a distributed setup, so choose the one that matches what you are testing.

## Which Compose file should I use?

Use `docker-compose.yml` for a single host setup. Use `docker-compose.distributed.yml` when you are testing the distributed configuration described in the documentation.

## A container fails to start. What should I check?

Check the container logs first, then confirm that the required ports are free and that any environment variables described in the README are set. Rebuilding the image can help if dependencies or the Dockerfile have changed since your last build.

## Where is the documentation?

Start with the README, then look in `docs/` and `documentation/` for guides covering the API, CLI and user interface.

## How do I report a bug?

Open a GitHub issue with your operating system, Docker version, the Compose file you used, the command you ran and the relevant log output. Remove tokens, passwords and other secrets before posting.

## How can I contribute?

Read `CONTRIBUTING.md` before opening a pull request. Keep changes focused, explain how you tested them and link the related issue where there is one.
