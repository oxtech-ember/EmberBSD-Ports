#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
# Run as an ordinary user on a target with the OpenSSL build of curl.
set -eu
test "$#" -eq 1 || { echo "usage: $0 HTTPS_URL" >&2; exit 2; }
case "$1" in
https://*) ;;
*) echo "expected an HTTPS URL" >&2; exit 2 ;;
esac
test "$(id -u)" != 0 || { echo "run as an ordinary user" >&2; exit 2; }

# Check the dependency even if another application installed the CA store.
/usr/sbin/pkg_info -n curl | grep -Fxq 'mozilla-rootcerts-openssl>=2.29nb2'
/usr/sbin/pkg_info -e 'mozilla-rootcerts-openssl>=2.29nb2' >/dev/null
result=$(env -i PATH=/usr/pkg/bin:/usr/bin:/bin LD_BIND_NOW=1 \
    /usr/pkg/bin/curl -qfsS --max-time 30 -o /dev/null \
    -w '%{response_code} %{ssl_verify_result}' "$1")
test "$result" = '200 0' || { echo "unexpected HTTP and TLS results: $result" >&2; exit 1; }
echo "Verified HTTPS with the installed curl trust store."
