# Public REALITY subscriptions

Only public VLESS + REALITY TCP entries from [morpheusadam/v2ray-config](https://github.com/morpheusadam/v2ray-config) are permitted. See LICENSE. No personal subscriptions, tokens or passwords. Operators are third parties and are not authenticated by this project. Avoid sensitive traffic.

- [Combined](https://raw.githubusercontent.com/alisayah4350/HajAli-VPN-Free/main/sub.txt)
- [Primary](https://raw.githubusercontent.com/alisayah4350/HajAli-VPN-Free/main/primary.txt)
- [Backup](https://raw.githubusercontent.com/alisayah4350/HajAli-VPN-Free/main/backup.txt)

Import the combined URL as a remote subscription. The QR encodes only that URL.

![Subscription QR](subscription.png)

Scheduled at 00:17, 06:17, 12:17 and 18:17 UTC. Run manually under Actions. See the latest run before relying on freshness. GitHub can delay schedules. Edit the workflow for timing and update.py for sources, filtering and limits. Never add private URLs.

One candidate per public IPv4. Each must pass HTTPS via a temporary loopback proxy to Google generate_204 and Cloudflare trace. Sorted by combined request time, not bandwidth or phone latency. Seven results in sub.txt, Primary and Backup-01 through Backup-06. primary.txt and backup.txt mirror the first two individually. Each HTTPS check allows 22 seconds with a 12-second connection limit. If fewer than seven pass, the job fails and the previous files stay in place, potentially stale. No guarantee of availability or security. Only a client with access to the actual carrier can select the best local route.
