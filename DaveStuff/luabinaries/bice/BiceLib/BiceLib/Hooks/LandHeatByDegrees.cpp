#include <Hooks/LandHeatByDegrees.hpp>

#include <Hooks/Hooks.hpp>

#include <Windows.h>
#include <cstdint>

namespace {
    // mov edx, [0x1A86F94] - g_LANDHIGHTEMPERATUREIMPACT, absolute as the image is never moved
    const uintptr_t SITE = 0xB40E4;
    const unsigned char SITE_BYTES[6] = { 0x8B, 0x15, 0x94, 0x6F, 0xA8, 0x01 };

    // the globals the game copies the two weather defines into at startup, x1000
    const uintptr_t HIGH_THRESHOLD = 0x130CACC;     // g_LANDHIGHTEMPERATURETHRESHOLD
    const uintptr_t HIGH_IMPACT = 0x1686F94;        // g_LANDHIGHTEMPERATUREIMPACT

    bool installedFlag = false;
    const char* statusText = "not installed yet";

    const int32_t* threshold = nullptr;
    const int32_t* impact = nullptr;

    // Read by the naked stub, which is why it is a plain word.
    DWORD resume = 0;

    /**@brief the heat term for a temperature above the threshold, x1000*/
    int __stdcall heatTerm(int temperature) {
        const int64_t over = static_cast<int64_t>(temperature) - *threshold;
        return static_cast<int>(over * 1000 / 20000 * *impact / 1000);
    }

    __declspec(naked) void heatStub() {
        __asm {
            pushad
            pushfd                          // the humidity test's, for the jle after
            push edi                        // the temperature
            call heatTerm
            mov [esp + 0x18], eax           // over the edx pushad saved
            popfd
            popad
            jmp [resume]                    // mov eax, edx
        }
    }
}

bool Hooks::LandHeatByDegrees::install() {
    if (installedFlag) {
        return true;
    }
    const uintptr_t base = Hooks::MODULE_BASE;
    if (base == 0) {
        statusText = "hoi3_tfh.exe is not loaded";
        return false;
    }
    threshold = reinterpret_cast<const int32_t*>(base + HIGH_THRESHOLD);
    impact = reinterpret_cast<const int32_t*>(base + HIGH_IMPACT);
    resume = static_cast<DWORD>(base + SITE + sizeof(SITE_BYTES));
    if (!Hooks::hookAt(base + SITE, &heatStub, SITE_BYTES, sizeof(SITE_BYTES))) {
        statusText = Hooks::bytesAre(base + SITE, SITE_BYTES, sizeof(SITE_BYTES))
            ? "could not make the code writable"
            : "the heat term is not what this build expects";
        return false;
    }
    installedFlag = true;
    statusText = "installed";
    return true;
}

bool Hooks::LandHeatByDegrees::installed() {
    return installedFlag;
}

const char* Hooks::LandHeatByDegrees::status() {
    return statusText;
}
