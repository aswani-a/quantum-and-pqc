use ml_dsa::signature::{Keypair, Signer, Verifier};
use ml_dsa::{MlDsa65, Signature};
use ml_kem::kem::{Decapsulate, Encapsulate};
use ml_kem::{EncodedSizeUser, KemCore, MlKem768};
use rand::rngs::OsRng;
use slh_dsa::{Sha2_128f, SigningKey, VerifyingKey};
use std::time::Instant;

fn main() {
    println!("=== NIST Post-Quantum Cryptography Suite in Rust ===\n");
    let mut rng = OsRng;
    let message = b"Quantum-safe authentication message";

    // 1. FIPS 203: ML-KEM-768 (Module-Lattice Key Encapsulation)
    let t0 = Instant::now();
    let (dk, ek) = MlKem768::generate(&mut rng);
    let (ct, ss_sender) = ek.encapsulate(&mut rng).expect("ML-KEM encaps failed");
    let ss_receiver = dk.decapsulate(&ct).expect("ML-KEM decaps failed");
    assert_eq!(ss_sender, ss_receiver);
    println!(
        "[FIPS 203 | ML-KEM-768]   KeyGen+Encaps+Decaps: {:.3} ms | EK: {} B, CT: {} B",
        t0.elapsed().as_secs_f64() * 1000.0,
        ek.as_bytes().len(),
        ct.len()
    );

    // 2. FIPS 204: ML-DSA-65 (Module-Lattice Digital Signature)
    let t1 = Instant::now();
    let kp_dsa = MlDsa65::key_gen(&mut rng);
    let sig_dsa: Signature<MlDsa65> = kp_dsa.signing_key().sign(message);
    assert!(kp_dsa.verifying_key().verify(message, &sig_dsa).is_ok());
    println!(
        "[FIPS 204 | ML-DSA-65]    KeyGen+Sign+Verify:   {:.3} ms | PK: {} B, Sig: {} B",
        t1.elapsed().as_secs_f64() * 1000.0,
        kp_dsa.verifying_key().encode().len(),
        sig_dsa.encode().len()
    );

    // 3. FIPS 205: SLH-DSA-SHA2-128f (Stateless Hash-Based Signature)
    let t2 = Instant::now();
    let sk_slh = SigningKey::<Sha2_128f>::new(&mut rng);
    let vk_slh: VerifyingKey<Sha2_128f> = sk_slh.verifying_key();
    let sig_slh = sk_slh.sign_with_rng(&mut rng, message);
    assert!(vk_slh.verify(message, &sig_slh).is_ok());
    println!(
        "[FIPS 205 | SLH-DSA-128f] KeyGen+Sign+Verify:   {:.3} ms | Sig: {} B",
        t2.elapsed().as_secs_f64() * 1000.0,
        sig_slh.to_bytes().len()
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ml_kem_768() {
        let mut rng = OsRng;
        let (dk, ek) = MlKem768::generate(&mut rng);
        let (ct, ss1) = ek.encapsulate(&mut rng).unwrap();
        let ss2 = dk.decapsulate(&ct).unwrap();
        assert_eq!(ss1, ss2);
    }

    #[test]
    fn test_ml_dsa_65() {
        let mut rng = OsRng;
        let kp = MlDsa65::key_gen(&mut rng);
        let sig = kp.signing_key().sign(b"test");
        assert!(kp.verifying_key().verify(b"test", &sig).is_ok());
        assert!(kp.verifying_key().verify(b"tampered", &sig).is_err());
    }

    #[test]
    fn test_slh_dsa_128f() {
        let mut rng = OsRng;
        let sk = SigningKey::<Sha2_128f>::new(&mut rng);
        let vk = sk.verifying_key();
        let sig = sk.sign_with_rng(&mut rng, b"test");
        assert!(vk.verify(b"test", &sig).is_ok());
        assert!(vk.verify(b"tampered", &sig).is_err());
    }
}
