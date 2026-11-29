use ml_dsa::signature::{Signer, Verifier};
use ml_dsa::{KeyGen, MlDsa65};
use ml_kem::kem::{Decapsulate, Encapsulate};
use ml_kem::{KemCore, MlKem768};
use rand::rngs::OsRng;
use std::time::Instant;

fn main() {
    let iterations = 100;
    let mut rng = OsRng;
    let msg = b"{\"action\":\"BLOCK_IP\",\"target\":\"10.0.0.99\"}";

    let kp = MlDsa65::key_gen(&mut rng);
    let sig = kp.signing_key().sign(msg);
    let (dk, ek) = MlKem768::generate(&mut rng);

    let t_sign = Instant::now();
    for _ in 0..iterations {
        let _ = kp.signing_key().sign(msg);
    }
    let sign_ms = t_sign.elapsed().as_secs_f64() * 1000.0 / (iterations as f64);

    let t_verify = Instant::now();
    for _ in 0..iterations {
        assert!(kp.verifying_key().verify(msg, &sig).is_ok());
    }
    let verify_ms = t_verify.elapsed().as_secs_f64() * 1000.0 / (iterations as f64);

    let t_kem = Instant::now();
    for _ in 0..iterations {
        let (ct, _) = ek.encapsulate(&mut rng).unwrap();
        let _ = dk.decapsulate(&ct).unwrap();
    }
    let kem_ms = t_kem.elapsed().as_secs_f64() * 1000.0 / (iterations as f64);

    // Output machine-readable JSON so Python benchmark runner can parse it directly
    println!(
        "{{\"mldsa_sign_ms\": {:.6}, \"mldsa_verify_ms\": {:.6}, \"mlkem_handshake_ms\": {:.6}}}",
        sign_ms, verify_ms, kem_ms
    );
}
