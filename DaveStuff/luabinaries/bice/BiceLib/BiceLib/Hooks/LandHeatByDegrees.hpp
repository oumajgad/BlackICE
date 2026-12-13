#pragma once

/**
 * Makes the heat in a land battle grow with the temperature, as the cold does.
 *
 * `CWeather::LandCombatEffect` (`0xB4000`) is the weather's penalty on a land unit's attack,
 * in thousandths. Above `LANDHIGHTEMPERATURETHRESHOLD` vanilla adds `LANDHIGHTEMPERATUREIMPACT`
 * **whole**, at one degree over the threshold as at twenty, less the country's
 * `jungle_effects` on ground with a positive `humidity`. With this it adds
 *
 *     (temperature - LANDHIGHTEMPERATURETHRESHOLD) / 20 x LANDHIGHTEMPERATUREIMPACT
 *
 * so it is nought at the threshold and grows by a twentieth of the define for each degree -
 * the same rule as the cold with `BiceLib.BytePatches.fixLandColdFromThreshold()`
 * (Patches.hpp). The `jungle_effects` share comes off it after, as before.
 *
 * ## The hook
 *
 * | rva | replaced | what is in hand |
 * | --- | --- | --- |
 * | `0xB40E4` | `mov edx, [g_LANDHIGHTEMPERATUREIMPACT]` | the temperature (EDI), the flags of the humidity test that the `jle` after it reads |
 *
 * The stub keeps every register but EDX and the flags, puts the scaled figure in EDX where
 * vanilla loaded the define, and resumes at `0xB40EA`, the `mov eax, edx` that both the
 * humid and the dry path take it from. The two defines are the globals the game copies
 * them into at startup, `g_LANDHIGHTEMPERATURETHRESHOLD` (`0x130CACC`) and
 * `g_LANDHIGHTEMPERATUREIMPACT` (`0x1686F94`). Arithmetic as vanilla's cold term: the
 * difference by 1000, by 20000, then by the define and by 1000, truncated toward zero each
 * time. reversing/findings/FINDINGS-weather.md, *The land effect, term by term*, has the
 * function and the site.
 *
 * Every caller of the function follows it - the land battle's hour and the AI's estimate
 * alike - because the patch is inside the function.
 *
 * ## Multiplayer
 *
 * The same figure on every machine, from the province's weather and the defines.
 *
 * **Switched on from Lua**: `BiceLib.ComplexPatches.fixLandHeatByDegrees()`.
 */
namespace Hooks {
    namespace LandHeatByDegrees {
        /**@brief hooks the site, once; safe to call again*/
        bool install();

        bool installed();

        /**@brief why it is not installed, when it is not*/
        const char* status();
    }
}
