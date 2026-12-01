use ml_dsa::signature::{Keypair, RandomizedSigner, Signer, Verifier};
use ml_dsa::{
    EncodedSigningKey, EncodedVerifyingKey, KeyGen, MlDsa65, Signature, SigningKey, VerifyingKey,
};
use ml_kem::kem::{Decapsulate, Encapsulate};
use ml_kem::{Ciphertext, Encoded, EncodedSizeUser, KemCore, MlKem768};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use rand::rngs::OsRng;
use slh_dsa::{
    Sha2_128f, Signature as SlhSignature, SigningKey as SlhSigningKey,
    VerifyingKey as SlhVerifyingKey,
};
use zeroize::{Zeroize, ZeroizeOnDrop};

/// Wrapper that automatically wipes secret key material from Rust memory on drop.
#[derive(ZeroizeOnDrop)]
struct SensitiveBuffer(Vec<u8>);

#[pyfunction]
pub fn mldsa_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let kp = MlDsa65::key_gen(&mut rng);
    let sk_buf = SensitiveBuffer(kp.signing_key().encode().as_slice().to_vec());
    Ok((
        PyBytes::new(py, kp.verifying_key().encode().as_slice()),
        PyBytes::new(py, &sk_buf.0),
    ))
}

#[pyfunction]
pub fn mldsa_sign<'py>(py: Python<'py>, sk_bytes: &[u8], message: &[u8]) -> PyResult<Bound<'py, PyBytes>> {
    let mut enc_sk = EncodedSigningKey::<MlDsa65>::try_from(sk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 secret key length (expected 4032 B)"))?;
    let sk = SigningKey::<MlDsa65>::decode(&enc_sk);
    enc_sk.as_mut_slice().zeroize();
    let sig: Signature<MlDsa65> = sk.sign(message);
    Ok(PyBytes::new(py, sig.encode().as_slice()))
}

#[pyfunction]
pub fn mldsa_verify(pk_bytes: &[u8], message: &[u8], sig_bytes: &[u8]) -> PyResult<bool> {
    let enc_pk = EncodedVerifyingKey::<MlDsa65>::try_from(pk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 public key length (expected 1952 B)"))?;
    let vk = VerifyingKey::<MlDsa65>::decode(&enc_pk);
    let sig = Signature::<MlDsa65>::try_from(sig_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 signature length (expected 3309 B)"))?;
    Ok(vk.verify(message, &sig).is_ok())
}

#[pyfunction]
pub fn mlkem_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let (dk, ek) = MlKem768::generate(&mut rng);
    let dk_buf = SensitiveBuffer(dk.as_bytes().as_slice().to_vec());
    Ok((
        PyBytes::new(py, ek.as_bytes().as_slice()),
        PyBytes::new(py, &dk_buf.0),
    ))
}

/// Returns `(shared_secret, ciphertext)` where `shared_secret` is 32 B and `ciphertext` is 1,088 B.
#[pyfunction]
pub fn mlkem_encaps<'py>(
    py: Python<'py>,
    ek_bytes: &[u8],
) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let enc_ek = Encoded::<<MlKem768 as KemCore>::EncapsulationKey>::try_from(ek_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-KEM-768 encapsulation key length (expected 1184 B)"))?;
    let ek = <MlKem768 as KemCore>::EncapsulationKey::from_bytes(&enc_ek);
    let (ct, ss) = ek
        .encapsulate(&mut rng)
        .map_err(|_| PyValueError::new_err("ML-KEM encapsulation failed"))?;
    let ss_buf = SensitiveBuffer(ss.as_slice().to_vec());
    Ok((
        PyBytes::new(py, &ss_buf.0),
        PyBytes::new(py, ct.as_slice()),
    ))
}

#[pyfunction]
pub fn mlkem_decaps<'py>(
    py: Python<'py>,
    dk_bytes: &[u8],
    ct_bytes: &[u8],
) -> PyResult<Bound<'py, PyBytes>> {
    let mut enc_dk = Encoded::<<MlKem768 as KemCore>::DecapsulationKey>::try_from(dk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-KEM-768 decapsulation key length (expected 2400 B)"))?;
    let dk = <MlKem768 as KemCore>::DecapsulationKey::from_bytes(&enc_dk);
    enc_dk.as_mut_slice().zeroize();
    let ct = Ciphertext::<MlKem768>::try_from(ct_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-KEM-768 ciphertext length (expected 1088 B)"))?;
    let ss = dk
        .decapsulate(&ct)
        .map_err(|_| PyValueError::new_err("ML-KEM decapsulation failed"))?;
    let ss_buf = SensitiveBuffer(ss.as_slice().to_vec());
    Ok(PyBytes::new(py, &ss_buf.0))
}

#[pyfunction]
pub fn slhdsa_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let sk = SlhSigningKey::<Sha2_128f>::new(&mut rng);
    let vk: SlhVerifyingKey<Sha2_128f> = sk.verifying_key();
    let sk_buf = SensitiveBuffer(sk.to_bytes().as_slice().to_vec());
    Ok((
        PyBytes::new(py, vk.to_bytes().as_slice()),
        PyBytes::new(py, &sk_buf.0),
    ))
}

#[pyfunction]
pub fn slhdsa_sign<'py>(py: Python<'py>, sk_bytes: &[u8], message: &[u8]) -> PyResult<Bound<'py, PyBytes>> {
    let mut rng = OsRng;
    let sk = SlhSigningKey::<Sha2_128f>::try_from(sk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid SLH-DSA-SHA2-128f secret key length (expected 64 B)"))?;
    let sig = sk.sign_with_rng(&mut rng, message);
    Ok(PyBytes::new(py, sig.to_bytes().as_slice()))
}

#[pyfunction]
pub fn slhdsa_verify(pk_bytes: &[u8], message: &[u8], sig_bytes: &[u8]) -> PyResult<bool> {
    let vk = SlhVerifyingKey::<Sha2_128f>::try_from(pk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid SLH-DSA-SHA2-128f public key length (expected 32 B)"))?;
    let sig = SlhSignature::<Sha2_128f>::try_from(sig_bytes)
        .map_err(|_| PyValueError::new_err("Invalid SLH-DSA-SHA2-128f signature length (expected 17088 B)"))?;
    Ok(vk.verify(message, &sig).is_ok())
}

#[pymodule]
fn rust_pqc_bindings(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(mldsa_keygen, m)?)?;
    m.add_function(wrap_pyfunction!(mldsa_sign, m)?)?;
    m.add_function(wrap_pyfunction!(mldsa_verify, m)?)?;
    m.add_function(wrap_pyfunction!(mlkem_keygen, m)?)?;
    m.add_function(wrap_pyfunction!(mlkem_encaps, m)?)?;
    m.add_function(wrap_pyfunction!(mlkem_decaps, m)?)?;
    m.add_function(wrap_pyfunction!(slhdsa_keygen, m)?)?;
    m.add_function(wrap_pyfunction!(slhdsa_sign, m)?)?;
    m.add_function(wrap_pyfunction!(slhdsa_verify, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use rand::SeedableRng;
    use rand_chacha::ChaCha20Rng;

    #[test]
    fn test_fips203_mlkem768_artifact_sizes_and_reproducibility() {
        let mut rng_a = ChaCha20Rng::from_seed([0x24u8; 32]);
        let (dk_a, ek_a) = MlKem768::generate(&mut rng_a);
        let mut rng_b = ChaCha20Rng::from_seed([0x24u8; 32]);
        let (_, ek_b) = MlKem768::generate(&mut rng_b);

        assert_eq!(ek_a.as_bytes().len(), 1184);
        assert_eq!(dk_a.as_bytes().len(), 2400);
        assert_eq!(ek_a.as_bytes(), ek_b.as_bytes());

        let (ct, ss_sender) = ek_a.encapsulate(&mut rng_a).unwrap();
        assert_eq!(ct.len(), 1088);
        assert_eq!(ss_sender.len(), 32);

        let ss_receiver = dk_a.decapsulate(&ct).unwrap();
        assert_eq!(ss_sender, ss_receiver);

        // Implicit rejection check on modified ciphertext
        let mut bad_ct = ct.clone();
        bad_ct.as_mut_slice()[0] ^= 0xFF;
        assert_ne!(ss_sender, dk_a.decapsulate(&bad_ct).unwrap());
    }

    #[test]
    fn test_fips204_mldsa65_artifact_sizes_and_reproducibility() {
        let mut rng_a = ChaCha20Rng::from_seed([0x42u8; 32]);
        let kp_a = MlDsa65::key_gen(&mut rng_a);
        let mut rng_b = ChaCha20Rng::from_seed([0x42u8; 32]);
        let kp_b = MlDsa65::key_gen(&mut rng_b);

        assert_eq!(kp_a.verifying_key().encode().len(), 1952);
        assert_eq!(kp_a.signing_key().encode().len(), 4032);
        assert_eq!(kp_a.verifying_key().encode(), kp_b.verifying_key().encode());

        let sig = kp_a.signing_key().sign(b"NIST-FIPS-204-reproducibility");
        assert_eq!(sig.encode().len(), 3309);
        assert!(kp_b.verifying_key().verify(b"NIST-FIPS-204-reproducibility", &sig).is_ok());
        assert!(kp_b.verifying_key().verify(b"tampered", &sig).is_err());
    }

    #[test]
    fn test_fips205_slhdsa128f_artifact_sizes_and_reproducibility() {
        let mut rng_a = ChaCha20Rng::from_seed([0x99u8; 32]);
        let sk_a = SlhSigningKey::<Sha2_128f>::new(&mut rng_a);
        let mut rng_b = ChaCha20Rng::from_seed([0x99u8; 32]);
        let sk_b = SlhSigningKey::<Sha2_128f>::new(&mut rng_b);

        assert_eq!(sk_a.verifying_key().to_bytes().len(), 32);
        assert_eq!(sk_a.to_bytes().len(), 64);
        assert_eq!(sk_a.verifying_key().to_bytes(), sk_b.verifying_key().to_bytes());

        let sig = sk_a.sign_with_rng(&mut rng_a, b"NIST-FIPS-205-reproducibility");
        assert_eq!(sig.to_bytes().len(), 17088);
        assert!(sk_b.verifying_key().verify(b"NIST-FIPS-205-reproducibility", &sig).is_ok());
        assert!(sk_b.verifying_key().verify(b"tampered", &sig).is_err());
    }
}
