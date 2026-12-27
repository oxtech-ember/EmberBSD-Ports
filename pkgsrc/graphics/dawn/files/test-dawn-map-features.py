#!/usr/bin/env python3
"""Test the Raven2 feature guard from the unified Dawn patch."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DEFAULT_PATCH = HERE / "patch-netbsd-platform-mappable-memory"
PROVIDER_PATCH = HERE.parent / "patches" / "patch-netbsd-platform-mappable-memory"
PHYSICAL_PATH = "src/dawn/native/vulkan/PhysicalDeviceVk.cpp"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def extract_guard(patch_text):
    marker = f"--- a/{PHYSICAL_PATH}\n"
    require(marker in patch_text, "patch has no PhysicalDeviceVk.cpp diff")
    physical = patch_text.split(marker, 1)[1].split("\n--- a/", 1)[0]
    match = re.search(r"(?ms)^@@.*?@@\n(.*?)(?=^@@|\Z)", physical)
    require(match is not None, "patch has no first PhysicalDeviceVk.cpp hunk")
    added = [line[1:] for line in match.group(1).splitlines()
             if line.startswith("+") and not line.startswith("+++")]
    joined = "\n".join(added)
    require("const bool netbsdRaven2MapStorageBroken =" in joined,
            "patch has no NetBSD Raven2 predicate")
    require("IsAmdMesa() && GetVendorId() == 0x1002 && GetDeviceId() == 0x15d8;" in joined,
            "patch predicate no longer identifies AMD Mesa Raven2")
    require("if (!netbsdRaven2MapStorageBroken &&" in joined,
            "patch does not gate extended map features with Raven2 predicate")
    require("!gpu_info::IsNvidia(GetVendorId()) && SupportsBufferMapExtendedUsages(mDeviceInfo)) {" in joined,
            "patch changed the existing NVIDIA or capability checks")
    return added


def check_toggle_contract(patch_text):
    required = (
        "VulkanUseHostMemoryForMappableBuffers",
        "deviceToggles->Default(Toggle::VulkanUseHostMemoryForMappableBuffers, false);",
        "deviceToggles->ForceSet(Toggle::VulkanUseHostMemoryForMappableBuffers, true);",
        "mDevice->IsToggleEnabled(Toggle::VulkanUseHostMemoryForMappableBuffers)",
        "mAvoidDeviceLocalForMappable && mappable",
    )
    for item in required:
        require(item in patch_text, f"patch is missing mappable-memory contract: {item}")


def compile_and_check(compiler, guard_lines, root):
    harness = root / "guard.cpp"
    harness.write_text("""#include <cstdlib>
namespace gpu_info { bool IsNvidia(unsigned v) { return v == 0x10de; } }
struct Info {};
Info mDeviceInfo;
bool SupportsBufferMapExtendedUsages(Info) { return true; }
unsigned vendor, device;
bool radv;
unsigned GetVendorId() { return vendor; }
unsigned GetDeviceId() { return device; }
bool IsAmdMesa() { return radv; }
unsigned parse(const char *s) { return static_cast<unsigned>(std::strtoul(s, nullptr, 10)); }
bool enabled() {
""" + "\n".join(guard_lines) + """
        return true;
    }
    return false;
}
int main(int argc, char **argv) {
    if (argc != 5) return 2;
    vendor = parse(argv[1]);
    device = parse(argv[2]);
    radv = parse(argv[3]) != 0;
    return enabled() == (parse(argv[4]) != 0) ? 0 : 1;
}
""")

    compiler_args = shlex.split(compiler)
    for netbsd in (False, True):
        binary = root / ("netbsd" if netbsd else "other")
        command = compiler_args + ["-std=c++17", str(harness), "-o", str(binary)]
        if netbsd:
            command.insert(len(compiler_args), "-D__NetBSD__")
        subprocess.run(command, check=True)
        cases = (
            # AMD Mesa Raven2 is disabled on NetBSD, but not on other hosts.
            ("4098", "5592", "1", "0" if netbsd else "1"),
            # Keep the guard limited to Mesa Raven2, not all AMD adapters.
            ("4098", "5592", "0", "1"),
            ("4098", "5593", "1", "1"),
            # Other vendors do not match the AMD device predicate.
            ("32902", "5592", "1", "1"),
            ("4099", "5592", "1", "1"),
            # Preserve the existing NVIDIA exclusion on both platforms.
            ("4318", "5592", "1", "0"),
        )
        for case in cases:
            subprocess.run([str(binary), *case], check=True)


def main():
    compiler = os.environ.get("CXX")
    if not compiler:
        raise SystemExit("Set CXX to the selected host C++ compiler")
    if len(sys.argv) > 1:
        patch_path = Path(sys.argv[1])
    else:
        patch_path = DEFAULT_PATCH if DEFAULT_PATCH.exists() else PROVIDER_PATCH
    patch_text = patch_path.read_text()
    guard = extract_guard(patch_text)
    check_toggle_contract(patch_text)
    with tempfile.TemporaryDirectory(prefix="dawn-map-feature-test-") as temporary:
        compile_and_check(compiler, guard, Path(temporary))
    print(f"Dawn mapped-feature guard: PASS ({patch_path})")


if __name__ == "__main__":
    main()
