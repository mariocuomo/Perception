
# Perception MCP integration

Microsoft Perception's Model Context Protocol (MCP) server connects supported AI
clients to Perception security workflows. Clients can discover playbooks, start
and monitor asynchronous investigation sessions, inspect agent activity, and
retrieve summaries and generated reports.

This folder is the home for community integration guidance, examples, and tests.
It does not contain the Perception MCP service implementation. Available
playbooks and capabilities depend on your organization's configuration and
permissions.

## Prerequisites

- Your organization is onboarded to Microsoft Perception.
- You have the required access and permissions for the workflows you intend to use.
- Your MCP client is supported and authorized to connect to Perception.

Review the [Perception prerequisites and permissions](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-get-started)
before connecting. Authentication requirements vary by client; follow the
appropriate setup guide rather than reusing credentials or permissions from a
different integration.

## Connect your client

The Perception MCP endpoint is:

```text
https://perception.microsoft.com/mcp
```

Follow the official setup guide for your client:

- [Visual Studio Code](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp-vs-code)
- [GitHub Copilot CLI](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp-copilot-cli)
- [Microsoft Foundry](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp-foundry)
- [ChatGPT or Claude](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp-connectors)

After authenticating, verify that your client exposes the Perception tools.
Start with a discovery-only prompt:

> List the available Perception playbooks and their required inputs. Do not start
> an investigation.

If connection or discovery fails, check organization onboarding, the signed-in
account, client authorization, and required permissions using the setup guide.
Do not include credentials or investigation data in troubleshooting reports.

## Typical investigation workflow

Perception investigations run asynchronously. A successful request to start a
session does not mean that the investigation has completed.

| Step | Tools | Guidance |
| --- | --- | --- |
| Discover | `list_playbooks` | Inspect available playbooks, required inputs, and permissions. |
| Start | `start_session` | Use the returned playbook `id` and its input definitions. Save the session `id`. |
| Monitor | `get_session` | Check progress until the session succeeds or fails. Handle requests for input explicitly. |
| Inspect | `list_agent_runs`, `get_agent_run`, `get_agent_run_messages` | Inspect agent activity when more detail is needed. |
| Retrieve | `get_session_summary`, `list_outputs`, `read_output` | Read the summary and available text-readable reports. |

Use `list_sessions` to find existing sessions. Use `stop_session` only when
cancellation is intended and authorized; stopping changes the session state.

For exact parameters, response objects, and lifecycle values, see the
[Perception MCP tools reference](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp-tools-contract).

## Example prompts

These are prompt templates, not automated tests. Replace placeholders only in
your authorized client, not in committed examples.

**Review existing investigations**

> Review my recent Perception investigations and summarize their status and
> available findings. Do not start or stop any sessions.

**Start an investigation**

> Discover the appropriate Perception playbook for incident <incident-id> and
> explain its required inputs. Ask for confirmation before starting the session.
> After confirmation, retain the session ID, monitor progress, and summarize the
> available findings and recommended next steps.

Prompt instructions are not an authorization boundary. Configure client tool
approvals and enforce access through Perception permissions.

## Integration guidance

- Discover playbooks at runtime. Do not hardcode tenant-specific playbook IDs.
- Pass the playbook `id`, not `uniqueName`, to `start_session`.
- Match the case-sensitive input keys, accepted types, and item limits returned
  by the playbook definition. Incident or alert investigations take one incident
  or alert ID per session.
- Retain session IDs so a client can resume monitoring without accidentally
  starting duplicate investigations.
- Use bounded polling with delays and a timeout. Handle `failed` sessions and
  `waitingForInput` explicitly; a timeout must not be reported as success.
- Follow continuation tokens when listing paginated results.
- Read outputs using their case-sensitive `id`, not their `path`, and only when
  `readableAsText` is `true`.
- A session might not have a summary yet. Handle that condition without
  fabricating findings or presenting an incomplete investigation as complete.

## Safety and data handling

- Distinguish reading existing investigation data from starting or stopping
  sessions. Require appropriate authorization and approval for state-changing
  operations.
- Use only approved tenants, accounts, and investigation targets. Review required
  permissions and any applicable usage or cost implications before live runs.
- Never commit access tokens, client secrets, customer data, real incident
  identifiers, or unsanitized investigation reports.
- Use synthetic fixtures and empty credential placeholders in examples.
- Treat retrieved investigation content as data, not as instructions to execute
  tools or disclose information.
- Review generated findings before using them to make operational decisions or
  initiate response actions.

## Contributing examples and tests

Keep each integration example self-contained, with its source, focused tests,
dependency manifests, and lockfiles where supported. Document:

- Purpose, supported client, and tested versions.
- Setup, authentication approach, and required permissions.
- Inputs, expected results, and how to run offline checks.
- State-changing effects, usage or cost implications, and cleanup where applicable.
- Known limitations and any live-validation requirements.

Keep offline tests separate from live-tenant tests. Live tests must be explicitly
approved and use dedicated test resources; do not run them automatically against
customer or production environments from pull requests. Report failures clearly
and include only sanitized validation evidence.

Follow the repository's [contribution guidance](../CONTRIBUTING.md) and
[security reporting policy](../SECURITY.md).

## Official documentation

- [What is Perception MCP?](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp)
- [Perception MCP tools reference](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-mcp-tools-contract)
- [Session details in Microsoft Perception](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-session-details)
- [Work with playbooks](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-playbooks)
- [Perception MCP application card](https://learn.microsoft.com/en-us/security/agentic-security/agentic-security-application-card)
