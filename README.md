# SwarmRender skills for AI agents

Ask your agent to preview a scene and get a quote before rendering. For example, try this from your project directory.

> Check scene.blend for missing assets. Show me frames 1 and 48 and quote the full animation at Standard. Wait for my approval.

For confidential work, tell the agent to use a [private lane](https://swarmrender.com/docs/lanes) **before the first upload**. The default community lane uses other people's GPUs.

## Install

### Claude Code

Install the plugin to add the skills and the SwarmRender MCP server.

```bash
claude plugin marketplace add mesmerlord/swarmrender-plugin && claude plugin install swarmrender@swarmrender
```

Run `/mcp`, select `plugin:swarmrender:swarmrender` and choose **Authenticate**. Sign in through the browser and click **Allow**.

### Gemini CLI

```bash
gemini extensions install https://github.com/mesmerlord/swarmrender-plugin
```

Run `/mcp auth swarmrender` to sign in.

### Codex, Cursor, Copilot and other skills clients

```bash
npx skills add mesmerlord/swarmrender-plugin
npx swarmrender login
```

For local files, all clients use the [SwarmRender CLI](https://swarmrender.com/docs/cli). It requires Node.js 22.15 or later. If you also use the [MCP server](https://swarmrender.com/docs/mcp), sign in to both with the same account so your agent can open the scenes it uploads.

## Choose a skill

| Skill | Example request |
| --- | --- |
| [`swarmrender`](skills/swarmrender/SKILL.md) | Check robot.blend, preview the opening shot and compare prices for each preset. |
| [`direct`](skills/direct/SKILL.md) | Animate a chess king tipping over in nine seconds. Show me the camera angles before rendering. |
| [`render-my-blend`](skills/render-my-blend/SKILL.md) | Check the linked libraries in my .blend and quote the animation using my scene's sample settings. |
| [`ad-variants`](skills/ad-variants/SKILL.md) | Make five color variants of this product shot. Show me the combined budget before starting any renders. |

## Review files and settings

For `outside_files`, check the folders your agent lists before authorizing `--from` for each one. The permission applies to referenced files in that folder for one command. Ask your agent to use `--option name=value` for app settings listed by `swarmrender runtimes`.

If the agent reports `opens_private_files`, omit the lane to keep the files private. Only the owner should use `--lane community --open-private` with a dashboard API key.

## Approve a render

Scene checks, previews and quotes are free. The skills instruct the agent to show you the quote and wait for approval. Review the preset and total credit limit, including any contingency above `max_credits`.

SwarmRender reserves the approved budget and charges for the time finished frames used. Download those frames even if the job stops. Check [`problem.code`](https://swarmrender.com/docs/quotes#when-it-reaches-the-limit) before resuming. Only `over_max_credits` needs a higher total.

## License

[MIT](LICENSE). See [SECURITY.md](SECURITY.md) to report a problem privately.
