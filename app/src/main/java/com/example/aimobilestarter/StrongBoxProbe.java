package com.example.aimobilestarter;

import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.security.keystore.KeyInfo;
import android.os.Build;
import java.security.*;
import java.security.cert.Certificate;
import java.security.spec.ECGenParameterSpec;
import android.util.Base64;
import org.json.*;

/** Diagnostic only. Invoke explicitly from a background thread in an isolated test application UID. */
final class StrongBoxProbe {
    private static final String ALIAS = "nexos_g03_r10_r3_isolated_v1";
    private StrongBoxProbe() {}
    static synchronized JSONObject run(byte[] challenge, boolean approved) throws Exception {
        if (!approved || challenge == null || challenge.length != 32 || Build.VERSION.SDK_INT < 31)
            throw new SecurityException("approval/challenge/API gate");
        byte[] nonce = challenge.clone();
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        if (ks.containsAlias(ALIAS)) throw new SecurityException("alias exists; no replacement or retry");
        KeyPairGenerator gen = KeyPairGenerator.getInstance("EC", "AndroidKeyStore");
        gen.initialize(new KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_SIGN)
            .setAlgorithmParameterSpec(new ECGenParameterSpec("secp256r1"))
            .setDigests(KeyProperties.DIGEST_SHA256).setIsStrongBoxBacked(true)
            .setAttestationChallenge(nonce).build());
        KeyPair pair = gen.generateKeyPair();
        KeyInfo info = KeyFactory.getInstance("EC", "AndroidKeyStore").getKeySpec(pair.getPrivate(), KeyInfo.class);
        if (info.getSecurityLevel() != KeyProperties.SECURITY_LEVEL_STRONGBOX)
            throw new SecurityException("not StrongBox; retain alias for review");
        byte[] domain = "NEXOS-G03-R10-R3\000".getBytes(java.nio.charset.StandardCharsets.UTF_8);
        Signature s = Signature.getInstance("SHA256withECDSA");
        s.initSign(pair.getPrivate()); s.update(domain); s.update(nonce); byte[] sig = s.sign();
        s.initVerify(pair.getPublic()); s.update(domain); s.update(nonce);
        if (!s.verify(sig)) throw new SecurityException("signature mismatch");
        Certificate[] chain = ks.getCertificateChain(ALIAS);
        if (chain == null || chain.length < 2 || !java.util.Arrays.equals(chain[0].getPublicKey().getEncoded(), pair.getPublic().getEncoded()))
            throw new SecurityException("attestation chain missing/mismatch");
        JSONArray certs = new JSONArray();
        for (Certificate c : chain) certs.put(b64(c.getEncoded()));
        return new JSONObject().put("alias", ALIAS).put("challenge", b64(nonce))
            .put("signature", b64(sig)).put("chain", certs).put("local_signature_verified", true)
            .put("strongbox_reported", true).put("hardware_trust_verified", false)
            .put("production", "OFF");
    }
    private static String b64(byte[] b) { return Base64.encodeToString(b, Base64.NO_WRAP); }
}
