// SPDX-License-Identifier: MIT
#include <dawn/dawn_proc.h>
#include <dawn/native/DawnNative.h>
#include <cstdio>
#include <cstdlib>

int main() {
    dawnProcSetProcs(&dawn::native::GetProcs());
    {
        dawn::native::Instance instance;
        if (instance.Get() == nullptr)
            return EXIT_FAILURE;
    }
    dawnProcSetProcs(nullptr);
    std::puts("Dawn native instance passed");
    return EXIT_SUCCESS;
}
