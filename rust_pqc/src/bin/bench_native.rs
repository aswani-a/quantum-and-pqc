use ml_dsa::signature::{Signer, Verifier};
use ml_dsa::{KeyGen, MlDsa65};
use ml_kem::kem::{Decapsulate, Encapsulate};
use ml_kem::{KemCore, MlKem768};
use rand::rngs::OsRng;
use std::time::Instant;

fn stats(samples: &mut Vec<f64>) -> (f64, f64, f64) {
    samples.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let mean = samples.iter().sum::<f64>() / (samples.len() as f64);
    let mid = samples.len() / 2;
    let median = if samples.len() % 2 == 0 {
        (samples[mid - 1] + samples[mid]) / 2.0
    } else {
        samples[mid]
    };
    let p95_idx = ((samples.len() as f64) * 0.95).floor() as usize;
    let p95 = samples[p95_idx.min(samples.len() - 1)];
    (mean, median, p95)
}

fn main() {
    let warmup = 10;
    let iterations = 100;
    let mut rng = OsRng;
    let msg = b"{\"action\":\"BLOCK_IP\",\"target\":\"10.0.0.99\"}";

    let kp = MlDsa65::key_gen(&mut rng);
    let sig = kp.signing_key().sign(msg);
    let (dk, ek) = MlKem768::generate(&mut rng);

    for _ in 0..warmup {
        let _ = kp.signing_key().sign(msg);
        assert!(kp.verifying_key().verify(msg, &sig).is_ok());
        let (ct, _) = ek.encapsulate(&mut rng).unwrap();
        let _ = dk.decapsulate(&ct).unwrap();
    }

    let mut sign_s = Vec::with_capacity(iterations);
    let mut verify_s = Vec::with_capacity(iterations);
    let mut kem_s = Vec::with_capacity(iterations);

    for _ in 0..iterations {
        let t0 = Instant::now();
        let _ = kp.signing_key().sign(msg);
        sign_s.push(t0.elapsed().as_secs_f64() * 1000.0);

        let t0 = Instant::now();
        assert!(kp.verifying_key().verify(msg, &sig).is_ok());
        verify_s.push(t0.elapsed().as_secs_f64() * 1000.0);

        let t0 = Instant::now();
        let (ct, _) = ek.encapsulate(&mut rng).unwrap();
        let _ = dk.decapsulate(&ct).unwrap();
        kem_s.push(t0.elapsed().as_secs_f64() * 1000.0);
    }

    let (s_mean, s_med, s_p95) = stats(&mut sign_s);
    let (v_mean, v_med, v_p95) = stats(&mut verify_s);
    let (k_mean, k_med, k_p95) = stats(&mut kem_s);

    println!(
        "{{\"mldsa_sign\":{{\"mean_ms\":{:.4},\"median_ms\":{:.4},\"p95_ms\":{:.4}}},\"mldsa_verify\":{{\"mean_ms\":{:.4},\"median_ms\":{:.4},\"p95_ms\":{:.4}}},\"mlkem_handshake\":{{\"mean_ms\":{:.4},\"median_ms\":{:.4},\"p95_ms\":{:.4}}}}}",
        s_mean, s_med, s_p95, v_mean, v_med, v_p95, k_mean, k_med, k_p95
    );
}
