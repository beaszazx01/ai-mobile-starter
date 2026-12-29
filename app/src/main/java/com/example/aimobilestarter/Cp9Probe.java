package com.example.aimobilestarter;
import android.content.*;
import android.os.*;
import android.security.keystore.*;
import java.security.*;
import java.io.*;
import java.util.UUID;
final class Cp9Probe {
    interface Result { void accept(String result); }
    static void run(Context context, byte[] seed, Result result) {
        Context c = context.getApplicationContext();
        Handler h = new Handler(Looper.getMainLooper());
        new Thread(() -> { String r = key(false, java.util.Arrays.copyOfRange(seed,0,32)); if (Build.VERSION.SDK_INT >= 28 && c.getPackageManager().hasSystemFeature("android.hardware.strongbox_keystore")) r += "\n" + key(true, java.util.Arrays.copyOfRange(seed,32,64)); final String output = r; h.post(() -> result.accept(output)); }).start();
        File marker = new File(c.getFilesDir(), "cp11-probe-" + UUID.randomUUID());
        try { if (!marker.createNewFile()) { result.accept("ISOLATION=BLOCKED_MARKER_EXISTS"); return; } } catch (IOException e) { result.accept("ISOLATION=BLOCKED_MARKER"); return; }
        final boolean[] bound = {false}, done = {false};
        ServiceConnection connection = new ServiceConnection() {
            void finish(String report) { if (done[0]) return; done[0] = true; if (bound[0]) c.unbindService(this); marker.delete(); result.accept(report); }
            public void onServiceConnected(ComponentName n, IBinder b) {
                Messenger reply = new Messenger(new Handler(Looper.getMainLooper(), m -> { if (m.what != 2) return true; Bundle d = m.getData(); finish("CONTROL=" + d.getString("control") + "\nHOST_MARKER_PRESENT=" + marker.isFile() + "\nHOST_UID=" + android.os.Process.myUid() + "\nISOLATED_UID=" + d.getInt("uid", -1) + "\nPRIVATE_FILE=" + d.getString("file") + "\nINET_SOCKET=" + d.getString("socket") + "\nINTERNET_PERMISSION_RESULT=" + d.getInt("internet", -99)); return true; }));
                Message m = Message.obtain(null, 1); m.replyTo = reply; Bundle request = new Bundle(); request.putString("path", marker.getAbsolutePath()); m.setData(request);
                try { new Messenger(b).send(m); } catch (RemoteException e) { finish("ISOLATION=IPC_FAILED"); }
            }
            public void onServiceDisconnected(ComponentName n) { finish("ISOLATION=DISCONNECTED"); }
        };
        try { bound[0] = c.bindService(new Intent(c, Cp9IsolatedService.class), connection, Context.BIND_AUTO_CREATE); } catch (RuntimeException ignored) {}
        if (!bound[0]) { marker.delete(); result.accept("ISOLATION=BIND_FAILED"); return; }
        h.postDelayed(() -> { if (!done[0]) { done[0] = true; c.unbindService(connection); marker.delete(); result.accept("ISOLATION=TIMEOUT"); } }, 5000);
    }
    private static String key(boolean strong, byte[] attestationChallenge) {
        String alias = "cp9-diagnostic-" + UUID.randomUUID(); String label = strong ? "STRONGBOX" : "DEFAULT_KEY";
        KeyStore store = null; String result;
        try {
            store = KeyStore.getInstance("AndroidKeyStore"); store.load(null);
            KeyPairGenerator generator = KeyPairGenerator.getInstance("EC", "AndroidKeyStore");
            KeyGenParameterSpec.Builder spec = new KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_SIGN | KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setAlgorithmParameterSpec(new java.security.spec.ECGenParameterSpec("secp256r1"));
            if (strong && Build.VERSION.SDK_INT >= 28) spec.setIsStrongBoxBacked(true);
            
            spec.setAttestationChallenge(attestationChallenge);
            generator.initialize(spec.build()); KeyPair pair = generator.generateKeyPair();
            KeyInfo info = KeyFactory.getInstance("EC", "AndroidKeyStore").getKeySpec(pair.getPrivate(), KeyInfo.class);
            byte[] challenge = attestationChallenge.clone();
            byte[] prefix = "NEXOS-CP11-POP\0".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
            Signature sig = Signature.getInstance("SHA256withECDSA"); sig.initSign(pair.getPrivate()); sig.update(prefix); sig.update(challenge); byte[] signed = sig.sign(); sig.initVerify(pair.getPublic()); sig.update(prefix); sig.update(challenge);
            boolean valid = sig.verify(signed);
            challenge[0] ^= 1; sig.initVerify(pair.getPublic()); sig.update(prefix); sig.update(challenge); boolean tamperedRejected = !sig.verify(signed);
            java.security.cert.Certificate[] chain = store.getCertificateChain(alias);
            boolean leafMatches = chain != null && chain.length > 0 && java.util.Arrays.equals(chain[0].getPublicKey().getEncoded(), pair.getPublic().getEncoded());
            boolean extensionPresent = leafMatches && ((java.security.cert.X509Certificate)chain[0]).getExtensionValue("1.3.6.1.4.1.11129.2.1.17") != null;
            StringBuilder evidence = new StringBuilder();
            evidence.append(label).append("_POP_B64=").append(android.util.Base64.encodeToString(signed,2)).append("\n");
            evidence.append(label).append("_ATTESTATION_CHALLENGE_B64=").append(android.util.Base64.encodeToString(attestationChallenge, android.util.Base64.NO_WRAP)).append("\n");
            if (chain != null) for (int i = 0; i < chain.length; i++) {
                evidence.append(label).append("_CERT_").append(i).append("_DER_B64=").append(android.util.Base64.encodeToString(chain[i].getEncoded(), android.util.Base64.NO_WRAP)).append("\n");
            }
            result = evidence.toString() + label + "_TAMPER_REJECTED=" + tamperedRejected + "\n" + label + "_ATTESTATION_CHAIN_LENGTH=" + (chain == null ? 0 : chain.length) + "\n" + label + "_ATTESTATION_LEAF_MATCH=" + leafMatches + "\n" + label + "_ATTESTATION_EXTENSION_PRESENT=" + extensionPresent + "\nATTESTATION_TRUST=UNVERIFIED\n" + label + "_SIGN_VERIFY=" + valid + "\n" + label + "_SECURITY_LEVEL=" + (Build.VERSION.SDK_INT >= 31 ? Integer.toString(info.getSecurityLevel()) : "LEGACY_HARDWARE_" + info.isInsideSecureHardware());
        } catch (Exception e) { result = label + "=UNVERIFIED_" + e.getClass().getSimpleName(); }
        finally { if (store != null) { try { store.deleteEntry(alias); } catch (Exception e) { return label + "=CLEANUP_FAILED"; } } }
        return result + "\nROLLBACK_PROTECTION=UNVERIFIED";
    }
}
