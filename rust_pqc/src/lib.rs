use ml_dsa::signature::{Keypair, Signer, Verifier};
use ml_dsa::{EncodedSigningKey, EncodedVerifyingKey, MlDsa65, Signature, SigningKey, VerifyingKey};
use ml_kem::kem::{Decapsulate, Encapsulate};
use ml_kem::{Ciphertext, Encoded, EncodedSizeUser, KemCore, MlKem768};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use rand::rngs::OsRng;

#[pyfunction]
fn mldsa_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let kp = MlDsa65::key_gen(&mut rng);
    let pk = PyBytes::new(py, kp.verifying_key().encode().as_slice());
    let sk = PyBytes::new(py, kp.signing_key().encode().as_slice());
    Ok((pk, sk))
}

#[pyfunction]
fn mldsa_sign<'py>(py: Python<'py>, sk_bytes: &[u8], message: &[u8]) -> PyResult<Bound<'py, PyBytes>> {
    let enc_sk = EncodedSigningKey::<MlDsa65>::try_from(sk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 secret key length"))?;
    let sk = SigningKey::<MlDsa65>::decode(&enc_sk);
    let sig: Signature<MlDsa65> = sk.sign(message);
    Ok(PyBytes::new(py, sig.encode().as_slice()))
}

#[pyfunction]
fn mldsa_verify(pk_bytes: &[u8], message: &[u8], sig_bytes: &[u8]) -> PyResult<bool> {
    let enc_pk = EncodedVerifyingKey::<MlDsa65>::try_from(pk_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 public key length"))?;
    let vk = VerifyingKey::<MlDsa65>::decode(&enc_pk);
    let sig = Signature::<MlDsa65>::try_from(sig_bytes)
        .map_err(|_| PyValueError::new_err("Invalid ML-DSA-65 signature length"))?;
    Ok(vk.verify(message, &sig).is_ok())
}

#[pyfunction]
fn mlkem_keygen<'py>(py: Python<'py>) -> PyResult<(Bound<'py, PyBytes>, Bound<'py, PyBytes>)> {
    let mut rng = OsRng;
    let (dk, ek) = MlKem768::generate(&mut rng);
    let ek_py = PyBytes::new(py, ek.as_bytes().as_slice());
    let dk_py = PyBytes::new(py, dk.as_bytes().as_slice());
    Ok((ek_py, dk_py))
}

#[pyfunction]
fn mlkem_encaps<'py>(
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
fn mlkem_decaps<'py>(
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
