# cnf-touchpad

Makes a click on the DualSense touchpad count as **Create** (the Xbox View button) in cnf. Create itself keeps working.

It is a small `SDL3.dll` that answers one function, `SDL_GetGamepadButton`, and forwards everything else to the original SDL, kept beside it as `SDL3_real.dll`. It changes no memory of the game, writes no files and uses no network. cnf's own rumble, haptics and trigger settings stay as they are.

Made for the cnf build that ships SDL 3.4.22. Tested in the game with a DualSense over USB, on one PC; Bluetooth is untested.

There is nothing to set up: it works as soon as it is installed, and cnf's F11 menu has no option for it.

Finger gestures on the touchpad are not supported, only the click.

## Install

1. Close the game.
2. In cnf's `bin` folder, rename `SDL3.dll` to `SDL3_real.dll`. Do this only once.
3. Copy this mod's `SDL3.dll` into `bin`.

The DLL is not signed. To remove the mod, delete `SDL3.dll` and rename `SDL3_real.dll` back to `SDL3.dll`. It can't be combined with another mod that replaces `SDL3.dll`.

## Build

Needs Rust (MSVC), the Visual Studio C++ build tools and Python 3. In a "x64 Native Tools" PowerShell:

```powershell
python make_exports.py C:\path\to\original\SDL3.dll forward.def real.def
lib /MACHINE:X64 /DEF:real.def /OUT:SDL3_real.lib
$env:CNF_REAL_LIB = "$PWD\SDL3_real.lib"
cargo build --release
```

Test, with the built `SDL3.dll` and the original as `SDL3_real.dll` in one folder:

```powershell
python test_mod.py C:\path\to\folder forward.def
```

Unofficial. Contains no files of the game, of cnf or of SDL.
