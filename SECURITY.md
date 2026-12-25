# Security

To report a security issue in this plugin, in the `swarmrender` command line tool or in SwarmRender's API, email support@swarmrender.com with the details and the steps to reproduce. Please don't open a public issue for it.

The plugin holds no credentials and runs no code by itself. It connects to `https://api.swarmrender.com/mcp`, and you sign in through SwarmRender in the browser (OAuth). The key that creates belongs to your account, and you can revoke it in your [dashboard](https://swarmrender.com/dashboard/developers).

The skills use the `swarmrender` command line tool for files on your computer. It sends only files a scene uses, checks that each is the kind of file the scene says it is, and asks before it sends anything from outside the scene's folder.
