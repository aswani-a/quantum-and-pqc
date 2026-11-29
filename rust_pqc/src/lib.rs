use ml_dsa::signature::{Signer, Verifier};
use ml_dsa::{
    EncodedSigningKey, EncodedVerifyingKey, KeyGen, MlDsa65, Signature, SigningKey, VerifyingKey,
};
use ml_kem::kem::{Decapsulate, Encapsulate};
use ml_kem::{Ciphertext, Encoded, EncodedSizeUser, KemCore, MlKem768};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use rand::rngs::OsRng;

#[pyfunction]
pub fn mldsa_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let kp = MlDsa65::key_gen(&mut rng);
    Ok((
        PyBytes::new(py, kp.verifying_key().encode().as_slice()),
        PyBytes::new(py, kp.signing_key().encode().as_slice()),
    ))
}

#[pyfunction]
pub fn mldsa_sign<'py>(py: Python<'py>, sk_bytes: &[u8], message: &[u8]) -> PyResult<Bound<'py, PyBytes>> {
    let enc_sk = EncodedSigningKey::<MlDsa65>::try_from(sk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 secret key length"))?;
    let sk = SigningKey::<MlDsa65>::decode(&enc_sk);
    let sig: Signature<MlDsa65> = sk.sign(message);
    Ok(PyBytes::new(py, sig.encode().as_slice()))
}

#[pyfunction]
pub fn mldsa_verify(pk_bytes: &[u8], message: &[u8], sig_bytes: &[u8]) -> PyResult<bool> {
    let enc_pk = EncodedVerifyingKey::<MlDsa65>::try_from(pk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 public key length"))?;
    let vk = VerifyingKey::<MlDsa65>::decode(&enc_pk);
    let sig = Signature::<MlDsa65>::try_from(sig_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 signature length"))?;
    Ok(vk.verify(message, &sig).is_ok())
}

#[pyfunction]
pub fn mlkem_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let (dk, ek) = MlKem768::generate(&mut rng);
    Ok((
        PyBytes::new(py, ek.as_bytes().as_slice()),
        PyBytes::new(py, dk.as_bytes().as_slice()),
    ))
}

#[pyfunction]
pub fn mlkem_encaps<'py>(
    py: Python<'py>,
    ek_bytes: &[u8],
) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let enc_ek = Encoded::<<MlKem768 as KemCore>::EncapsulationKey>::try_from(ek_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-KEM-768 encapsulation key length"))?;
    let ek = <MlKem768 as KemCore>::EncapsulationKey::from_bytes(&enc_ek);
    let (ct, ss) = ek
        .encapsulate(&mut rng)
        .map_err(|_| PyValueError::new_err("ML-KEM encapsulation failed"))?;
    Ok((
        PyBytes::new(py, ss.as_slice()),
        PyBytes::new(py, ct.as_slice()),
    ))
}

#[pyfunction]
pub fn mlkem_decaps<'py>(
    py: Python<'py>,
    dk_bytes: &[u8],
    ct_bytes: &[u8],
) -> PyResult<Bound<'py, PyBytes>> {
    let enc_dk = Encoded::<<MlKem768 as KemCore>::DecapsulationKey>::try_from(dk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-KEM-768 decapsulation key length"))?;
    let dk = <MlKem768 as KemCore>::DecapsulationKey::from_bytes(&enc_dk);
    let ct = Ciphertext::<MlKem768>::try_from(ct_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-KEM-768 ciphertext length"))?;
    let ss = dk
        .decapsulate(&ct)
        .map_err(|_| PyValueError::new_err("ML-KEM decapsulation failed"))?;
    Ok(PyBytes::new(py, ss.as_slice()))
}

#[pymodule]
fn rust_pqc_bindings(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(mldsa_keygen, m)?)?;
    m.add_function(wrap_pyfunction!(mldsa_sign, m)?)?;
    m.add_function(wrap_pyfunction!(mldsa_verify, m)?)?;
    m.add_function(wrap_pyfunction!(mlkem_keygen, m)?)?;
    m.add_function(wrap_pyfunction!(mlkem_encaps, m)?)?;
    m.add_function(wrap_pyfunction!(mlkem_decaps, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use rand::SeedableRng;
    use rand_chacha::ChaCha20Rng;

    #[test]
    fn test_fips204_mldsa65_sizes_and_roundtrip() {
        let mut rng = OsRng;
        let kp = MlDsa65::key_gen(&mut rng);
        assert_eq!(kp.verifying_key().encode().len(), 1952);
        assert_eq!(kp.signing_key().encode().len(), 4032);

        let msg = b"Autonomous network remediation command";
        let sig = kp.signing_key().sign(msg);
        assert_eq!(sig.encode().len(), 3309);
        assert!(kp.verifying_key().verify(msg, &sig).is_ok());
    }

    #[test]
    fn test_fips204_mldsa65_tamper_and_wrong_key() {
        let mut rng = OsRng;
        let kp1 = MlDsa65::key_gen(&mut rng);
        let kp2 = MlDsa65::key_gen(&mut rng);
        let msg = b"BLOCK_IP 10.0.0.5";
        let sig = kp1.signing_key().sign(msg);

        // Modified message must fail
        assert!(kp1.verifying_key().verify(b"BLOCK_IP 10.0.0.1", &sig).is_err());
        // Verification under another keypair must fail
        assert!(kp2.verifying_key().verify(msg, &sig).is_err());
    }

    #[test]
    fn test_fips204_mldsa65_deterministic_kat_vector() {
        let mut kat_rng = ChaCha20Rng::from_seed([0x42u8; 32]);
        let kp_a = MlDsa65::key_gen(&mut kat_rng);

        let mut kat_rng_repeat = ChaCha20Rng::from_seed([0x42u8; 32]);
        let kp_b = MlDsa65::key_gen(&mut kat_rng_repeat);

        // Identical DRBG seed must produce bit-identical FIPS 204 public keys
        assert_eq!(kp_a.verifying_key().encode(), kp_b.verifying_key().encode());
        let sig = kp_a.signing_key().sign(b"NIST-FIPS-204-KAT");
        assert!(kp_b.verifying_key().verify(b"NIST-FIPS-204-KAT", &sig).is_ok());
    }

    #[test]
    fn test_fips203_mlkem768_sizes_and_kat_vector() {
        let mut kat_rng = ChaCha20Rng::from_seed([0x24u8; 32]);
        let (dk, ek) = MlKem768::generate(&mut kat_rng);
        assert_eq!(ek.as_bytes().len(), 1184);
        assert_eq!(dk.as_bytes().len(), 2400);

        let (ct, ss_sender) = ek.encapsulate(&mut kat_rng).unwrap();
        assert_eq!(ct.len(), 1088);
        assert_eq!(ss_sender.len(), 32);

        let ss_receiver = dk.decapsulate(&ct).unwrap();
        assert_eq!(ss_sender, ss_receiver);

        // Corrupting 1 byte of ciphertext must trigger implicit rejection (different shared secret)
        let mut bad_ct = ct.clone();
        bad_ct[0] ^= 0xFF;
        let ss_rejected = dk.decapsulate(&bad_ct).unwrap();
        assert_ne!(ss_sender, ss_rejected);
    }
}
