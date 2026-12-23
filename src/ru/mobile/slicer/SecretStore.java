package ru.mobile.slicer;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import java.security.MessageDigest;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/**
 * LAN access codes survive normal app updates (same package + signature).
 * Primary: AndroidKeyStore. Durable fallback: AES key derived from the app
 * signing certificate so a Keystore glitch after update does not force re-entry.
 * Cleared only on uninstall / clear data.
 */
final class SecretStore {
    private static final String ALIAS = "printer-lan-access-v1";
    private static final String PREFS = "lan_secrets";
    private static final String FALLBACK = "lan_secrets_fallback_v1";

    private static synchronized SecretKey keystoreKey(boolean create) throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        if (ks.containsAlias(ALIAS)) return (SecretKey) ks.getKey(ALIAS, null);
        if (!create) return null;
        KeyGenerator generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        generator.init(new KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build());
        return generator.generateKey();
    }

    private static SecretKey fallbackKey(Context context) throws Exception {
        PackageInfo info = context.getPackageManager().getPackageInfo(context.getPackageName(), PackageManager.GET_SIGNATURES);
        Signature[] signatures = info.signatures;
        if (signatures == null || signatures.length == 0) throw new IllegalStateException("no signing cert");
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        md.update("mobileslicer-lan-secret-v1".getBytes(StandardCharsets.UTF_8));
        md.update(signatures[0].toByteArray());
        return new SecretKeySpec(md.digest(), "AES");
    }

    private static String encrypt(SecretKey key, String printer, String secret) throws Exception {
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, key);
        cipher.updateAAD(printer.getBytes(StandardCharsets.UTF_8));
        return Base64.encodeToString(cipher.getIV(), Base64.NO_WRAP) + ":" +
                Base64.encodeToString(cipher.doFinal(secret.getBytes(StandardCharsets.UTF_8)), Base64.NO_WRAP);
    }

    private static String decrypt(SecretKey key, String printer, String saved) throws Exception {
        String[] parts = saved.split(":", 2);
        if (parts.length != 2) return "";
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, key, new GCMParameterSpec(128, Base64.decode(parts[0], Base64.NO_WRAP)));
        cipher.updateAAD(printer.getBytes(StandardCharsets.UTF_8));
        return new String(cipher.doFinal(Base64.decode(parts[1], Base64.NO_WRAP)), StandardCharsets.UTF_8);
    }

    static String load(Context context, String printer) {
        if (printer == null || printer.isEmpty()) return "";
        SharedPreferences primary = context.getSharedPreferences(PREFS, 0);
        SharedPreferences fallback = context.getSharedPreferences(FALLBACK, 0);
        String fromKeystore = "";
        try {
            String saved = primary.getString(printer, "");
            if (!saved.isEmpty()) {
                SecretKey key = keystoreKey(false);
                if (key != null) fromKeystore = decrypt(key, printer, saved);
            }
        } catch (Exception ignored) {}
        if (!fromKeystore.isEmpty()) {
            // Keep durable copy fresh.
            try { writeFallback(context, printer, fromKeystore); } catch (Exception ignored) {}
            return fromKeystore;
        }
        try {
            String saved = fallback.getString(printer, "");
            if (saved.isEmpty()) return "";
            String recovered = decrypt(fallbackKey(context), printer, saved);
            if (!recovered.isEmpty()) {
                // Re-seed Keystore after update/glitch so next loads are primary again.
                try {
                    String sealed = encrypt(keystoreKey(true), printer, recovered);
                    primary.edit().putString(printer, sealed).commit();
                } catch (Exception ignored) {}
                return recovered;
            }
        } catch (Exception ignored) {}
        return "";
    }

    private static void writeFallback(Context context, String printer, String secret) throws Exception {
        String sealed = encrypt(fallbackKey(context), printer, secret);
        if (!context.getSharedPreferences(FALLBACK, 0).edit().putString(printer, sealed).commit())
            throw new IllegalStateException("fallback commit failed");
    }

    static boolean save(Context context, String printer, String secret) {
        if (printer == null || printer.isEmpty() || secret == null || secret.isEmpty()) return false;
        boolean ok = false;
        try {
            String sealed = encrypt(keystoreKey(true), printer, secret);
            ok = context.getSharedPreferences(PREFS, 0).edit().putString(printer, sealed).commit();
        } catch (Exception ignored) { ok = false; }
        try {
            writeFallback(context, printer, secret);
            ok = true;
        } catch (Exception ignored) {}
        return ok;
    }

    /** After update: rehydrate Keystore from durable fallback for known printers. */
    static void repair(Context context, Iterable<String> printers) {
        if (printers == null) return;
        for (String printer : printers) {
            if (printer == null || printer.isEmpty()) continue;
            String secret = load(context, printer);
            if (!secret.isEmpty()) {
                try { save(context, printer, secret); } catch (Exception ignored) {}
            }
        }
    }
}
