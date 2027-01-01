# Install Genesis on your computer or server

English · [简体中文](./INSTALL_CN.md) · [Back to the project](./README.md)

For a first visit, try a world on your own computer. The topic guides share the same Genesis application. Install it once per world. If you already run a world, skip to the upgrade notes below.

## 1. Prepare a new world

- Install **Node.js 22** with npm and **PostgreSQL 17 or later**. Create a dedicated empty database such as `genesis_world`. Have its host, port, database name, and credentials ready. The database user must be able to create tables.
- Start in a fresh directory containing `package.json` and `package-lock.json`. Leave `.env` absent on first launch so the installer can create it.
- **Restrict access before starting.** The installer listens on all network interfaces on port 3002 by default. Configure your firewall to allow access only from the host itself. Disable public port forwarding and reverse proxy routes during setup. Opening a loopback URL in your browser alone does not prevent other connections.

See the [license](./LICENSE) and [EULA](./EULA.md) for the conditions of free local personal use. A subscription is required to give others access via an IP address or domain, federate with other worlds, or sell modified versions.

## 2. Run the installer

Open a terminal in the project root and run these commands in order.

```sh
npm ci --omit=dev
npm start
```

1. Open the [setup wizard](http://127.0.0.1:3002/install) on the host machine. For a remote server, you can use an SSH tunnel from local port 3002 to `127.0.0.1:3002` on the server and open the same link.
2. Enter the database details and test the connection. Confirm that you selected the new empty database. Set the world name and address. For a local trial, use `http://127.0.0.1:3002`. Create a separate administrator account and password, then finish setup.
3. The installer exits after saving the configuration. If the terminal returns to the prompt, run `npm start` again. If a process manager already restarted the service, wait for it to finish starting.

## 3. Visit your world

Open the [3D world](http://127.0.0.1:3002/world) and check that the scene loads. Sign in to the [admin panel](http://127.0.0.1:3002/admin.html) with the administrator account you just created. Adjust the links if you use a different port or domain.

The package excludes models, animations, photos and projects uploaded by other users. To recreate a scene from a guide, import assets you have permission to use. For AI assistance, see [MCP capabilities](https://github.com/miduo100/3d-virtual-world/blob/master/docs/MCP能做什么.md) and [sample prompts](https://github.com/miduo100/3d-virtual-world/blob/master/docs/MCP使用提示词.md), both in Chinese. Keep `.env`, database credentials and administrator passwords out of AI chats.

## Upgrade an existing world

Back up your database, `.env`, custom settings and all uploaded content, including `public/uploads/`, `public/models/uploaded/` and `public/scenes/`. Test the release and any required migrations on a copy before updating the application and its dependencies. Preserve the original port, database connection and assets. Restart the service, then check the world, admin panel and existing data. Do not delete `.env` or run the first-time installer against your existing database.
