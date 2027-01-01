fn main() {
    // CNF_REAL_LIB: an import library of SDL3_real.dll, made with lib.exe (README.md).
    let dir = std::env::var("CARGO_MANIFEST_DIR").unwrap();
    println!("cargo:rerun-if-changed=forward.def");
    println!("cargo:rerun-if-env-changed=CNF_REAL_LIB");
    println!("cargo:rustc-cdylib-link-arg=/DEF:{dir}\\forward.def");
    println!("cargo:rustc-cdylib-link-arg={}", std::env::var("CNF_REAL_LIB").expect("CNF_REAL_LIB"));
}
