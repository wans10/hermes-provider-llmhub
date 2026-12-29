# LLM Hub for Hermes Agent

This community plugin registers one model provider, `llmhub`. It uses the Hermes Chat Completions transport for streaming inference. Discovery lists the model IDs enabled for the active key and advertised for the OpenAI chat endpoint. It excludes known Gemini image-generation routes. The list does not guarantee tool calling or vision on every model.

## Setup

1. Use Hermes Agent 1.1.0 or later with the Python plugin SDK. Review the plugin before installing it.
2. Run `hermes plugins install wans10/hermes-provider-llmhub` in the profile where you want the provider. If your Hermes version asks for activation, follow its plugin prompt.
3. Create a dedicated, limited [LLM Hub API key](https://www.llmhub.com.cn/keys) and configure `LLMHUB_API_KEY` through Hermes in that profile. Do not paste the key into a conversation, command history or issue.
4. Run `hermes model`, choose **LLM Hub**, and select a model your key can use. For agent tasks, choose a model that supports tools. A chat request can incur charges.

If the list is empty, check the key permissions and the [model listing](https://docs.llmhub.com.cn/395160168e0). The plugin's discovery request only runs against the default LLM Hub URL. Requests for custom base URLs are outside its scope. It does not share a cached list between credentials.

## Data flow and charges

This integration is submitted on behalf of LLM Hub, a third-party commercial gateway. It is independent of Nous Research and the model vendors.

- Model discovery sends the Hermes-supplied Bearer key to `https://api.llmhub.com.cn/v1/models`. Redirects are disabled for this request.
- When selected, Hermes sends the key and request content to LLM Hub at `https://api.llmhub.com.cn/v1` by default. Content can include prompts, conversation history, file excerpts, tool definitions and tool results. LLM Hub routes inference to upstream providers. Their policies may apply.
- Model and auxiliary requests may be billed to the LLM Hub account. Review [rates](https://www.llmhub.com.cn/pricing), [privacy](https://www.llmhub.com.cn/privacy-policy), [terms](https://www.llmhub.com.cn/user-agreement) and the [chat API](https://docs.llmhub.com.cn/395160172e0) before use.
- The plugin does not store credentials, read local files, install background services, register tools, run shell commands, send analytics or update itself. Hermes manages credential storage and the conversation.

## Verify locally

Use the Hermes Python environment. From this repository, run `python -m unittest discover -s tests`. The tests mock the catalog and do not use a paid account. To check the manifest and SDK, run `hermes plugins manifest . --check` and `hermes plugins validate . --require-sdk`.

To remove the integration, select a different provider, run `hermes plugins remove llmhub` and remove or revoke the dedicated key.
