package com.example.aimobilestarter;
import android.content.*;
import android.os.*;
import android.security.keystore.*;
import java.security.*;
import java.io.*;
import java.util.UUID;
final class Cp9Probe {
    interface Result { void accept(String result); }
    static void run(Context context, Result result) {
        Context c = context.getApplicationContext();
        Handler h = new Handler(Looper.getMainLooper());
        new Thread(() -> { String r = key(false); if (Build.VERSION.SDK_INT >= 28 && c.getPackageManager().hasSystemFeature("android.hardware.strongbox_keystore")) r += "\n" + key(true); final String output = r; h.post(() -> result.accept(output)); }).start();
        File marker = new File(c.getFilesDir(), "cp9-probe-marker");
        try { if (!marker.createNewFile()) { result.accept("ISOLATION=BLOCKED_MARKER_EXISTS"); return; } } catch (IOException e) { result.accept("ISOLATION=BLOCKED_MARKER"); return; }
        final boolean[] bound = {false}, done = {false};
        ServiceConnection connection = new ServiceConnection() {
            void finish(String report) { if (done[0]) return; done[0] = true; if (bound[0]) c.unbindService(this); marker.delete(); result.accept(report); }
            public void onServiceConnected(ComponentName n, IBinder b) {
                Messenger reply = new Messenger(new Handler(Looper.getMainLooper(), m -> { if (m.what != 2) return true; Bundle d = m.getData(); finish("HOST_UID=" + android.os.Process.myUid() + "\nISOLATED_UID=" + d.getInt("uid", -1) + "\nPRIVATE_FILE=" + d.getString("file") + "\nINET_SOCKET=" + d.getString("socket") + "\nINTERNET_PERMISSION_RESULT=" + d.getInt("internet", -99)); return true; }));
                Message m = Message.obtain(null, 1); m.replyTo = reply;
                try { new Messenger(b).send(m); } catch (RemoteException e) { finish("ISOLATION=IPC_FAILED"); }
            }
            public void onServiceDisconnected(ComponentName n) { finish("ISOLATION=DISCONNECTED"); }
        };
        try { bound[0] = c.bindService(new Intent(c, Cp9IsolatedService.class), connection, Context.BIND_AUTO_CREATE); } catch (RuntimeException ignored) {}
        if (!bound[0]) { marker.delete(); result.accept("ISOLATION=BIND_FAILED"); return; }
        h.postDelayed(() -> { if (!done[0]) { done[0] = true; c.unbindService(connection); marker.delete(); result.accept("ISOLATION=TIMEOUT"); } }, 5000);
    }
    private static String key(boolean strong) {
        String alias = "cp9-diagnostic-" + UUID.randomUUID(); String label = strong ? "STRONGBOX" : "DEFAULT_KEY";
        KeyStore store = null; String result;
        try {
            store = KeyStore.getInstance("AndroidKeyStore"); store.load(null);
            KeyPairGenerator generator = KeyPairGenerator.getInstance("EC", "AndroidKeyStore");
            KeyGenParameterSpec.Builder spec = new KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_SIGN | KeyProperties.PURPOSE_VERIFY).setDigests(KeyProperties.DIGEST_SHA256).setAlgorithmParameterSpec(new java.security.spec.ECGenParameterSpec("secp256r1"));
            if (strong && Build.VERSION.SDK_INT >= 28) spec.setIsStrongBoxBacked(true);
            generator.initialize(spec.build()); KeyPair pair = generator.generateKeyPair();
            KeyInfo info = KeyFactory.getInstance("EC", "AndroidKeyStore").getKeySpec(pair.getPrivate(), KeyInfo.class);
            byte[] challenge = new byte[32]; new SecureRandom().nextBytes(challenge);
            Signature sig = Signature.getInstance("SHA256withECDSA"); sig.initSign(pair.getPrivate()); sig.update(challenge); byte[] signed = sig.sign(); sig.initVerify(pair.getPublic()); sig.update(challenge);
            result = label + "_SIGN_VERIFY=" + sig.verify(signed) + "\n" + label + "_SECURITY_LEVEL=" + (Build.VERSION.SDK_INT >= 31 ? Integer.toString(info.getSecurityLevel()) : "LEGACY_HARDWARE_" + info.isInsideSecureHardware());
        } catch (Exception e) { result = label + "=UNVERIFIED_" + e.getClass().getSimpleName(); }
        finally { if (store != null) { try { store.deleteEntry(alias); } catch (Exception e) { return label + "=CLEANUP_FAILED"; } } }
        return result + "\nROLLBACK_PROTECTION=UNVERIFIED";
    }
}
