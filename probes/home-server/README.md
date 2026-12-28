# Media and file servers

Select the services you need on the target. Neither set changes the default SDK.

| Set | Services |
| --- | --- |
| [media-server](../../profiles/package-sets/media-server.txt) | MPD with ympd, MiniDLNA, Gonic for Subsonic clients and rclone for WebDAV |
| [nas](../../profiles/package-sets/nas.txt) | Samba, rclone, restic, Syncthing, rsync and smartmontools |

Use the [SDK client](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/bootstrap-client.md) to inspect the target plan first.

```sh
ember-sdk show --target aarch64 --set media-server
ember-sdk plan --target aarch64 --set media-server --set nas
ember-sdk install --target aarch64 --set media-server --set nas
```

Omit either set for a smaller installation. Both sets share one rclone package.
For WebDAV alone select `--package net/rclone`. The SDK installs the packages in
the target sysroot. Deployment, accounts, shares and startup remain under your
control. Bind to loopback while setting up authentication. Give the media services
read access only to the intended media directories. Keep backups on independent
storage and verify a restore before relying on them.

## Scope of the checks

A loopback test can check file contents after transfer and restore, client
requests, media indexing and software decoding. Check throughput and transcoding
on the intended board. Use a spare disk to test SMART access, the filesystem
and recovery after interrupted writes. Replication alone does not protect
against accidental deletion.
