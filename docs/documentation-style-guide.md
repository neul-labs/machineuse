# Documentation style guide

This guide keeps the machineuse API, CLI, architecture, installation, and operations documentation consistent as the system evolves.

## Choose the right document

- For the published site, put commands in [the CLI reference](../documentation/docs/user-guide/cli-reference.md) and HTTP examples in [the API reference](../documentation/docs/user-guide/api-reference.md). Check the navigation in `documentation/mkdocs.yml` when adding a page.
- Keep implementation notes in the developer references for the [CLI](cli.md) and [API](api.md).
- Put design decisions and component boundaries in the architecture documents.
- Put setup steps in `docs/installation.md` and contributor workflow in `docs/development.md`.
- Link to the detailed document instead of repeating the same explanation.

## Write clearly

- State the audience and required access at the start of a guide.
- Use short sentences, active verbs, and sentence case headings.
- Define queue, snapshot, scheduling, and distributed system terms on first use.
- Mark proposals and feasibility notes as proposals, not current behaviour.

## Commands and examples

- Put commands, endpoints, flags, and configuration keys in code formatting.
- Show the expected output or status after an example command.
- Use placeholder hosts, tokens, and machine names in examples.
- Note when a command changes state or affects a running machine.

## Architecture notes

- Name the component that owns each responsibility.
- Describe failure behaviour, retries, and ordering where they matter.
- Update diagrams and linked documents when an interface changes.
- Record superseded designs as historical instead of presenting them as current.

## Review checklist

- Check links between the README, API, CLI, and architecture documents.
- Confirm that metrics and monitoring names match the implementation.
- Test installation and CLI examples where possible.
- Remove secrets, private addresses, and customer data from examples.
