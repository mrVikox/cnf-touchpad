//! An SDL3.dll for cnf.exe that makes a click on a PlayStation pad's touchpad count as Create (SDL's "back", the Xbox View button).
//! Every other function is forwarded to the original file, renamed to SDL3_real.dll (build.rs, forward.def).
//! It touches no memory of the game, writes no file and uses no network.
#![allow(non_snake_case)]
use std::ffi::{c_char, c_void};
use std::sync::OnceLock;

#[link(name = "kernel32")]
extern "system" {
    fn GetModuleHandleExW(flags: u32, address: *const u16, module: *mut usize) -> i32;
    fn GetModuleFileNameW(module: usize, name: *mut u16, size: u32) -> u32;
    fn LoadLibraryW(name: *const u16) -> usize;
    fn GetProcAddress(module: usize, name: *const c_char) -> usize;
}

const BACK: i32 = 4; // SDL_GAMEPAD_BUTTON_BACK
const TOUCHPAD: i32 = 20; // SDL_GAMEPAD_BUTTON_TOUCHPAD
type GetButton = unsafe extern "C" fn(*mut c_void, i32) -> bool;

/// SDL_GetGamepadButton of SDL3_real.dll in this DLL's own folder.
fn original() -> Option<GetButton> {
    static F: OnceLock<usize> = OnceLock::new();
    let f = *F.get_or_init(|| unsafe {
        let (mut me, mut name) = (0usize, [0u16; 32768]);
        // 6: by an address inside the module, without counting a reference.
        if GetModuleHandleExW(6, original as *const () as *const u16, &mut me) == 0 { return 0; }
        let n = GetModuleFileNameW(me, name.as_mut_ptr(), name.len() as u32) as usize;
        let Some(end) = name[..n].iter().rposition(|&c| c == b'\\' as u16) else { return 0 };
        let path: Vec<u16> = name[..=end].iter().copied().chain("SDL3_real.dll\0".encode_utf16()).collect();
        match LoadLibraryW(path.as_ptr()) { 0 => 0, m => GetProcAddress(m, c"SDL_GetGamepadButton".as_ptr()) }
    });
    // SAFETY: SDL 3's function of this name has this signature.
    if f == 0 { None } else { Some(unsafe { std::mem::transmute::<usize, GetButton>(f) }) }
}

/// # Safety
/// As SDL's own: `pad` is a gamepad that SDL opened, or null.
#[no_mangle]
pub unsafe extern "C" fn SDL_GetGamepadButton(pad: *mut c_void, button: i32) -> bool {
    let Some(f) = original() else { return false };
    f(pad, button) || (button == BACK && f(pad, TOUCHPAD))
}
