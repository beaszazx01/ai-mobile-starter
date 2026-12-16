package com.example.aimobilestarter;

import android.Manifest;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Process;
import android.os.SystemClock;
import android.os.UserManager;

import java.security.GeneralSecurityException;
import java.security.KeyFactory;
import java.security.Provider;
import java.security.PublicKey;
import java.security.Security;
import java.security.Signature;
import java.security.spec.X509EncodedKeySpec;

final class TrustBoundaryDiagnostics {
    private static final int TERMUX_REFERENCE_UID = 10467;
    private static final long MAX_SAMPLE_NS = 2_000_000_000L;
    private static final int MAX_REPORT_CHARS = 2048;
    private static final String UNAVAILABLE = "UNAVAILABLE";
    private static final String KEYSTORE = "AndroidKeyStore";
    private static final String ED25519 = "Ed25519";

    // RFC 8032 test 1, empty message. The X.509 prefix wraps the raw public key.
    private static final String VECTOR_KEY =
            "302a300506032b6570032100"
            + "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a";
    private static final String VECTOR_SIGNATURE =
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
            + "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b";

    private TrustBoundaryDiagnostics() {}

    static final class ClockSample {
        final long wallMillis;
        final long elapsedNanos;

        ClockSample(long wallMillis, long elapsedNanos) {
            this.wallMillis = wallMillis;
            this.elapsedNanos = elapsedNanos;
        }
    }

    static ClockSample captureClock() {
        return new ClockSample(System.currentTimeMillis(), SystemClock.elapsedRealtimeNanos());
    }

    static String collect(Context context, ClockSample start, ClockSample end) {
        StringBuilder report = new StringBuilder();
        int uid = Process.myUid();
        ApplicationInfo info = context.getApplicationInfo();
        append(report, "APP_UID", uid);
        append(report, "ANDROID_USER_PROFILE_SERIAL", profileSerial(context));
        append(report, "PACKAGE", boundedLabel(context.getPackageName()));
        append(report, "ANDROID_SDK", Build.VERSION.SDK_INT);
        append(report, "TARGET_SDK", info.targetSdkVersion);
        append(report, "DEBUGGABLE", (info.flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        append(report, "ALLOW_BACKUP", (info.flags & ApplicationInfo.FLAG_ALLOW_BACKUP) != 0);
        append(report, "INTERNET_PERMISSION", internetPermission(context));
        append(report, "STRONGBOX_FEATURE", strongBoxFeature(context));
        append(report, "TERMUX_UID_REFERENCE", TERMUX_REFERENCE_UID);
        append(report, "TERMUX_UID_COMPARISON", uid == TERMUX_REFERENCE_UID ? "SAME" : "DIFFERENT");
        append(report, "PRIVATE_STORAGE_ISOLATION", "UNVERIFIED");

        appendClock(report, start, end);
        appendEd25519(report);
        appendKeystore(report);

        append(report, "HARDWARE_BACKED_KEY_CUSTODY", "UNVERIFIED");
        append(report, "STRONGBOX_KEY_CUSTODY", "UNVERIFIED");
        append(report, "OPERATIONAL_AUTHORITY", "UNVERIFIED");
        append(report, "APPROVAL_REQUIRED", true);
        append(report, "EXECUTION_ENABLED", false);
        append(report, "PUBLISHING_ENABLED", false);
        append(report, "AI_DIRECT_GITHUB_WRITE", false);
        append(report, "AUTOMATIC_REQUEUE", false);
        append(report, "MUTATION_AUTHORIZED", false);
        append(report, "AUTHORIZATION_GRANTED", false);
        append(report, "PERMITTED_COST", 0);
        return report.length() <= MAX_REPORT_CHARS ? report.toString()
                : "DIAGNOSTICS=UNAVAILABLE\nREASON=REPORT_LIMIT\nOPERATIONAL_AUTHORITY=UNVERIFIED\n";
    }

    private static String profileSerial(Context context) {
        try {
            UserManager users = context.getSystemService(UserManager.class);
            if (users != null) {
                long serial = users.getSerialNumberForUser(Process.myUserHandle());
                if (serial >= 0) {
                    return Long.toString(serial);
                }
            }
        } catch (RuntimeException ignored) {
            // An inaccessible profile service is not evidence that no profile exists.
        }
        return UNAVAILABLE;
    }

    private static String internetPermission(Context context) {
        try {
            return context.checkSelfPermission(Manifest.permission.INTERNET)
                    == PackageManager.PERMISSION_GRANTED ? "GRANTED" : "DENIED";
        } catch (RuntimeException ignored) {
            return UNAVAILABLE;
        }
    }

    private static String strongBoxFeature(Context context) {
        try {
            return context.getPackageManager().hasSystemFeature("android.hardware.strongbox_keystore")
                    ? "PRESENT" : "ABSENT";
        } catch (RuntimeException ignored) {
            return UNAVAILABLE;
        }
    }

    private static void appendClock(StringBuilder report, ClockSample start, ClockSample end) {
        long elapsed = -1;
        if (start != null && end != null && start.elapsedNanos >= 0
                && end.elapsedNanos >= start.elapsedNanos) {
            elapsed = end.elapsedNanos - start.elapsedNanos;
        }
        if (elapsed < 0 || elapsed > MAX_SAMPLE_NS) {
            append(report, "WALL_DELTA_MS", UNAVAILABLE);
            append(report, "ELAPSED_DELTA_NS", UNAVAILABLE);
        } else {
            // Retain a negative wall delta as diagnostic evidence of a backward adjustment.
            append(report, "WALL_DELTA_MS", end.wallMillis - start.wallMillis);
            append(report, "ELAPSED_DELTA_NS", elapsed);
        }
        append(report, "TRUSTED_TIME", "UNVERIFIED");
        append(report, "OPERATIONAL_LEASE_AUTHORITY", "UNVERIFIED");
    }

    private static void appendEd25519(StringBuilder report) {
        String selected = UNAVAILABLE;
        String finding = UNAVAILABLE;
        try {
            PublicKey key = KeyFactory.getInstance(ED25519)
                    .generatePublic(new X509EncodedKeySpec(decodeHex(VECTOR_KEY)));
            byte[] signature = decodeHex(VECTOR_SIGNATURE);
            for (Provider provider : Security.getProviders()) {
                if (KEYSTORE.equals(provider.getName())
                        || provider.getService("Signature", ED25519) == null) {
                    continue;
                }
                try {
                    Signature verifier = Signature.getInstance(ED25519, provider);
                    verifier.initVerify(key);
                    // The RFC vector signs an empty message.
                    boolean verified = verifier.verify(signature);
                    selected = boundedLabel(provider.getName());
                    finding = verified ? "PASS" : "FAIL";
                    break;
                } catch (GeneralSecurityException | RuntimeException ignored) {
                    // Try another registered software provider if this one cannot use the public key.
                }
            }
        } catch (GeneralSecurityException | RuntimeException ignored) {
            // The device may have no provider for importing this public vector.
        }
        append(report, "ED25519_SOFTWARE_PROVIDER", selected);
        append(report, "ED25519_PUBLIC_VECTOR", finding);
    }

    private static void appendKeystore(StringBuilder report) {
        String providerStatus = UNAVAILABLE;
        String signatureService = UNAVAILABLE;
        String keyPairService = UNAVAILABLE;
        try {
            Provider provider = Security.getProvider(KEYSTORE);
            if (provider != null) {
                providerStatus = "PRESENT";
                signatureService = serviceStatus(provider, "Signature");
                keyPairService = serviceStatus(provider, "KeyPairGenerator");
            } else {
                providerStatus = "ABSENT";
            }
        } catch (RuntimeException ignored) {
            // Report registry availability only. No key is queried or generated.
        }
        append(report, "ANDROID_KEYSTORE_PROVIDER", providerStatus);
        append(report, "ANDROID_KEYSTORE_ED25519_SIGNATURE_SERVICE", signatureService);
        append(report, "ANDROID_KEYSTORE_ED25519_KEYPAIR_SERVICE", keyPairService);
        append(report, "ANDROID_KEYSTORE_ED25519_USABILITY", "UNVERIFIED");
    }

    private static String serviceStatus(Provider provider, String service) {
        return provider.getService(service, ED25519) == null ? "NOT_ADVERTISED" : "ADVERTISED";
    }

    private static String boundedLabel(String value) {
        if (value == null || value.isEmpty() || value.length() > 128
                || !value.matches("[A-Za-z0-9_.-]+")) {
            return UNAVAILABLE;
        }
        return value;
    }

    private static byte[] decodeHex(String value) {
        byte[] bytes = new byte[value.length() / 2];
        for (int i = 0; i < bytes.length; i++) {
            bytes[i] = (byte) Integer.parseInt(value.substring(i * 2, i * 2 + 2), 16);
        }
        return bytes;
    }

    private static void append(StringBuilder report, String name, Object value) {
        report.append(name).append('=').append(value).append('\n');
    }
}
