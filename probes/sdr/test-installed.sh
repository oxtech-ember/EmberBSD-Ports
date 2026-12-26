#!/bin/sh
# SPDX-License-Identifier: MIT
# Check the installed EmberBSD 11.2 SDR runtime with a synthetic IIO endpoint.
set -eu

fail()
{
	printf 'FAIL: %s\n' "$*" >&2
	exit 1
}

[ "$(id -un)" = nobody ] || fail 'Run this script as nobody.'
[ "$(uname -s)" = NetBSD ] || fail 'This check requires NetBSD.'
case "$(uname -r)" in
	11.2*) ;;
	*) fail "This check requires NetBSD 11.2; found $(uname -r)." ;;
esac

prefix=/usr/pkg
soapy=$prefix/bin/SoapySDRUtil
iioinfo=$prefix/bin/iio_info
module=$prefix/lib/SoapySDR/modules0.9/libPlutoSDRSupport.so

for path in \
	"$soapy" \
	"$iioinfo" \
	"$module" \
	"$prefix/lib/libSoapySDR.so.0.9" \
	"$prefix/lib/libiio.so.0" \
	"$prefix/lib/libiio.so.1" \
	"$prefix/lib/libad9361.so.0"
do
	[ -f "$path" ] || fail "Missing installed file: $path"
done

umask 077
work=$(mktemp -d "${TMPDIR:-/tmp}/ember-sdr-check.XXXXXX") || fail 'Cannot create a temporary directory.'
cleanup()
{
	rm -f "$work/fixture.xml" "$work/ldd-iioinfo" "$work/ldd-module" "$work/ldd-iio-compat"
	rmdir "$work"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# Both APIs receive only this local XML emulator URI. The plugin does not scan.
cat > "$work/fixture.xml" <<'EOF'
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE context [
<!ELEMENT context (context-attribute|device)*>
<!ATTLIST context name CDATA #REQUIRED version-major CDATA #IMPLIED version-minor CDATA #IMPLIED version-git CDATA #IMPLIED description CDATA #IMPLIED>
<!ELEMENT context-attribute EMPTY>
<!ATTLIST context-attribute name CDATA #REQUIRED value CDATA #REQUIRED>
<!ELEMENT device (channel|buffer)*>
<!ATTLIST device id CDATA #REQUIRED name CDATA #IMPLIED>
<!ELEMENT channel (scan-element|attribute)*>
<!ATTLIST channel id CDATA #REQUIRED type CDATA #REQUIRED>
<!ELEMENT scan-element EMPTY>
<!ATTLIST scan-element index CDATA #REQUIRED format CDATA #REQUIRED>
<!ELEMENT attribute EMPTY>
<!ATTLIST attribute name CDATA #REQUIRED value CDATA #IMPLIED>
<!ELEMENT buffer EMPTY>
<!ATTLIST buffer index CDATA #REQUIRED direction CDATA #REQUIRED>
]>
<context name="emu" version-major="1" version-minor="0" version-git="fixture" description="Synthetic Pluto check">
  <context-attribute name="fixture_id" value="installed-runtime-check"/>
  <device id="iio:device0" name="ad9361-phy">
    <channel id="voltage0" type="input">
      <attribute name="rf_port_select" value="A_BALANCED"/>
      <attribute name="gain_control_mode" value="manual"/>
      <attribute name="hardwaregain" value="10"/>
      <attribute name="sampling_frequency" value="1000000"/>
    </channel>
    <channel id="voltage0" type="output">
      <attribute name="rf_port_select" value="A"/>
      <attribute name="sampling_frequency" value="1000000"/>
    </channel>
    <channel id="altvoltage0" type="output">
      <attribute name="frequency" value="915000000"/>
      <attribute name="powerdown" value="1"/>
    </channel>
    <channel id="altvoltage1" type="output">
      <attribute name="frequency" value="915000000"/>
      <attribute name="powerdown" value="1"/>
    </channel>
  </device>
  <device id="iio:device1" name="cf-ad9361-lpc">
    <channel id="voltage0" type="input">
      <scan-element index="0" format="le:S12/16&gt;&gt;0"/>
      <attribute name="sampling_frequency" value="1000000"/>
    </channel>
    <channel id="voltage1" type="input">
      <scan-element index="1" format="le:S12/16&gt;&gt;0"/>
      <attribute name="sampling_frequency" value="1000000"/>
    </channel>
    <buffer index="0" direction="in"/>
  </device>
  <device id="iio:device2" name="cf-ad9361-dds-core-lpc">
    <channel id="voltage0" type="output"><scan-element index="0" format="le:S12/16&gt;&gt;0"/></channel>
    <channel id="voltage1" type="output"><scan-element index="1" format="le:S12/16&gt;&gt;0"/></channel>
    <buffer index="0" direction="out"/>
  </device>
</context>
EOF

export LD_BIND_NOW=1
uri="emu:$work/fixture.xml"

printf '%s\n' '== iio_info synthetic XML context =='
"$iioinfo" -u "$uri"

printf '%s\n' '== SoapySDR plugin information =='
"$soapy" --info
"$soapy" --check=plutosdr

printf '%s\n' '== Soapy Pluto probe on the same synthetic context =='
"$soapy" --probe="driver=plutosdr,uri=$uri"

printf '%s\n' '== Installed shared-library resolution =='
ldd "$iioinfo" > "$work/ldd-iioinfo"
ldd "$module" > "$work/ldd-module"
ldd "$prefix/lib/libiio.so.0" > "$work/ldd-iio-compat"
cat "$work/ldd-iioinfo" "$work/ldd-module" "$work/ldd-iio-compat"
for dependency in libiio.so.1; do
	grep -F "$prefix/lib/$dependency" "$work/ldd-iioinfo" >/dev/null || \
		fail "$iioinfo does not resolve $dependency from $prefix/lib."
done
for dependency in libSoapySDR.so.0.9 libiio.so.0 libad9361.so.0; do
	grep -F "$prefix/lib/$dependency" "$work/ldd-module" >/dev/null || \
		fail "$module does not resolve $dependency from $prefix/lib."
done

printf '%s\n' 'PASS: installed SoapySDR, Pluto module, AD9361 library, and libiio ABI 0/1 resolve with the XML emulator.'
