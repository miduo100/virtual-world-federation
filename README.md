# Genesis · Connect two independently hosted 3D worlds

English · [简体中文](./README_CN.md)

You run a tea garden on your server. A friend runs an art gallery on another. Visitors can meet by the pond, head over to see the exhibition and come back for tea. **[Genesis](https://github.com/miduo100/3d-virtual-world) federation lets visitors travel under their own identity while each host keeps control of their site, content and database.**

![Visitors travel between a tea garden and a gallery running on separate domains](./images/visit.svg)

To move from the garden gate to the pond, use **Local Teleport**. Opening an interactive work hosted on the same site also stays local. Use the steps below when the destination runs its own Genesis installation.

**[Install Genesis](./INSTALL.md)** This repository includes the complete Genesis core, which you can run on your own computer or server. To try cross-world travel, each host can use this code to set up a world with its own database.

## Check both sites

This walkthrough assumes each site works independently and opens its main 3D world at the root URL. Replace the example domains with your own. **Connecting worlds requires a subscription.** See the [Genesis license](https://github.com/miduo100/3d-virtual-world/blob/master/LICENSE).

| World | Public URL | Host's role |
| --- | --- | --- |
| Tea Garden | `https://garden.example.org` | Send the request and start the first trip |
| Art Gallery | `https://gallery.example.org` | Review the request and check the return trip |

1. In each admin console, save the site's own name and public URL under **World details & teleportation** or **World Basic Settings** in earlier versions. Use the root URL without a page path such as `/world`.
2. Make sure each server can reach the other. Open `/api/federation/info` on both sites. Check that each `world.worldUrl` matches its public URL and that the two `world.worldId` values differ. Exchange and verify both URLs and IDs through a channel you already use to contact each other.

If either site reports a local or private address, check its public URL and reverse proxy settings. See the [world URL setup guide in Chinese](https://github.com/miduo100/3d-virtual-world/blob/master/部署-世界URL设置指南.md).

## Send an invitation from the garden

Both hosts open **Federation & Teleport → Trusted Worlds** in their admin consoles.

1. **Art Gallery** checks the **Trust Approval Switch**. We recommend enabling it and saving the change so the host can review each request. With approval off, the site automatically accepts eligible requests.
2. **Tea Garden** selects **Add World**, enters the gallery's root URL and clicks **Handshake**.
3. **Art Gallery** refreshes **Pending Trust Requests**, checks the name, URL and ID against the details provided by the garden host, then clicks **Approve**.
4. **Both hosts** refresh their lists of trusted worlds. The garden may already list the gallery while approval is pending. Wait until both lists show the other site with the correct URL and ID.

## Make a round trip before placing a portal

Sign in to the garden's `/world` page with an ordinary test account. Open **Federation Teleport**, click **Teleport** next to Art Gallery and confirm. Check that the browser has switched to the gallery's domain, that your character has arrived at its spawn point and that you are signed in. Use the same menu to return to the garden. **Verify both arrivals before inviting visitors.**

To let visitors leave directly from the pond, open **Federation & Teleport → Portals → Create** in the garden. Choose **Cross-Server Teleport**, enter the pond's coordinates in the garden and pick Art Gallery from the trusted worlds. Keep the destination's spawn point as the landing location, activate the portal and save. The gallery host can create a separate portal for the return trip.

## What travels with a visitor?

The destination uses the visitor's email address to find or create a local account. Shared details can include the email address, character name, real name and bio if supplied. Tell visitors what may be shared and test with a dedicated account that contains no personal details. Character appearance depends on the destination's ability to load the model and animations. Each site keeps its own saves, leaderboards and admin permissions.

If the other world appears in the list but the trip fails, check that the destination approved the source. Compare both current world IDs again. A new installation can change a world's ID even if the domain stays the same. Verify the change with the other host before rebinding. When reporting a problem, share only the root URL and error message. The travel link contains temporary sign-in credentials.
