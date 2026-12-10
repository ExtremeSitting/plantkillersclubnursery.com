#!/usr/bin/env bash
# Desktop reminder to renew the HTTPS certificate for www.plantkillersclubnursery.com.
# Reads the live site's certificate (no keys needed) and notifies when it has
# 30 days or fewer left. Run daily by the systemd user timer pkcn-cert-reminder.timer.
set -uo pipefail
DOMAIN="www.plantkillersclubnursery.com"
WARN_DAYS=30
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

end="$(echo | timeout 20 openssl s_client -connect "$DOMAIN:443" -servername "$DOMAIN" 2>/dev/null \
        | openssl x509 -noout -enddate 2>/dev/null | cut -d= -f2)"
if [[ -z "$end" ]]; then
  notify-send -u critical "HTTPS check failed: $DOMAIN" \
    "Couldn't read the site's certificate. It may have expired or the site may be down."
  exit 0
fi
days=$(( ( $(date -d "$end" +%s) - $(date +%s) ) / 86400 ))
if (( days <= WARN_DAYS )); then
  urgency=normal; (( days <= 7 )) && urgency=critical
  notify-send -u "$urgency" "Renew HTTPS for $DOMAIN ($days days left)" \
    "In a shell with .envrc loaded, run:  $SCRIPT_DIR/https-cert.sh"
fi
