# Public REALITY subscriptions

Only public VLESS + REALITY TCP entries from [morpheusadam/v2ray-config](https://github.com/morpheusadam/v2ray-config) are permitted. See LICENSE. No personal subscriptions, tokens or passwords. Operators are third parties and are not authenticated by this project. Avoid sensitive traffic.

- [Combined](https://raw.githubusercontent.com/alisayah4350/HajAli-VPN-Free/main/sub.txt)
- [Primary](https://raw.githubusercontent.com/alisayah4350/HajAli-VPN-Free/main/primary.txt)
- [Backup](https://raw.githubusercontent.com/alisayah4350/HajAli-VPN-Free/main/backup.txt)

Import the combined URL as a remote subscription. The QR encodes only that URL.

![Subscription QR](subscription.png)

Scheduled at 00:17, 06:17, 12:17 and 18:17 UTC. Run manually under Actions. See the latest run before relying on freshness. GitHub can delay schedules. Edit the workflow for timing and update.py for sources, filtering and limits. Never add private URLs.

The job also runs after changes to update.py or the refresh workflow. Use Xray 26.12.22 with flat VLESS settings. Run python test_selection.py before deploying.

Previously published entries compete alongside public feed candidates. A SOCKS5h screen checks Google and Cloudflare. Three new sessions must each pass both requests plus a 250 KB transfer down and 100 KB up. Scores out of 100 combine success (30), shortest/longest round time (25), median effective download (20), median HTTPS delay (15), and median effective upload (10). Half-credit points are 4 Mbps, 0.5 seconds and 2 Mbps. Minimum 60 points and all rounds successful. These are runner measurements. DNS for destinations is delegated to the proxy, so curl local DNS timing cannot measure remote DNS.

Keep qualified incumbents, fill failed slots, then replace at most two healthy entries per run with improvements of at least three points. Rank the seven distinct IPs by score. First is Primary, second is Backup-01. The two individual files mirror these. If fewer than seven qualify the job fails without replacing any list. Existing files can therefore go stale. Public third-party servers may be unreliable and their operators are not verified.

Field measurements take precedence for 48 hours after a local review. The optional route-priority.json contains only hashes of normalized public shares, a timestamp and their order. No client identifiers, measurements or network addresses are recorded there. An entry must still qualify on the runner before selection. Failed field routes are excluded during that window. Protected incumbents that miss qualification get another complete three-round assessment. If any still fail, the update stops without publishing an unmeasured replacement. This can temporarily preserve a stale route. After expiry the runner ranking applies. A runner cannot measure the route from a phone. Keep the Base64 payload free of trailing whitespace for older Hiddify clients.
