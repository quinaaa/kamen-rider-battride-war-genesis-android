// SPDX-License-Identifier: GPL-2.0-or-later
// Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android).
// kr-english (2026-12-25): the fan English patch of Kamen Rider Battride War Genesis applied in the launcher, from the kit
// the player downloads (vrieza, https://github.com/vrieza/kamen-rider-battride-war-genesis-english-patch: the kit's
// apply_kit.py is MIT; the translated text in its patches is CC BY-NC-SA 4.0). Written by kr_launcher.py from
// kr_english_patch.java as data/session/KrEnglishPatch.java. Plain Java, no Android.
//   - the kit: its .zip as downloaded, or its extracted folder (manifest.csv and patches/);
//   - every file of manifest.csv is read from the player's own game (a folder, or the .pkg files), checked against the
//     manifest's SHA-256, patched (plain VCDIFF, RFC 3284, xdelta3 flavour: the kit's own decoder, ported from
//     apply_kit.py), checked again and written into the mods folder the game reads over its own files (files/kr_mods).
// Nothing of the game or of the kit is in the APK; the optional extras (60 fps, DLC) are not applied.
package com.gow3.android.data.session;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.zip.Adler32;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public final class KrEnglishPatch {
    private KrEnglishPatch() {}

    /** The game's own files, by the manifest's path (e.g. "nativeORBIS/_fpk/string.fpk"); null when it has none. */
    public interface Game { byte[] read(String path) throws IOException; }

    public interface Progress { void at(int done, int total, String what); }

    public static final class PatchError extends IOException {
        PatchError(String why) { super(why); }
    }

    /** The kit: manifest.csv and the patch files, by their path inside the kit. */
    public static final class Kit {
        final Map<String, byte[]> files = new HashMap<>();
        String version = "";
    }

    private static final int MAX_ENTRY = 64 << 20;
    private static final String[] HEADER = {"path", "original_sha256", "patched_sha256", "patch_file", "patch_sha256"};

    // ---- the kit ----

    /** The kit's .zip as downloaded: its manifest.csv may sit in a folder of the zip (the kit's own name). */
    public static Kit readZip(InputStream in) throws IOException {
        Map<String, byte[]> all = new HashMap<>();
        try (ZipInputStream zip = new ZipInputStream(in)) {
            ZipEntry e;
            while ((e = zip.getNextEntry()) != null) {
                if (e.isDirectory()) continue;
                String name = e.getName().replace('\\', '/');
                if (name.contains("/extras/") || name.startsWith("extras/") || name.contains("..")) continue;
                if (!(name.endsWith("manifest.csv") || name.endsWith(".xdelta"))) continue;
                all.put(name, readAll(zip, MAX_ENTRY));
            }
        }
        String prefix = null;
        for (String name : all.keySet()) {
            if (!name.equals("manifest.csv") && !name.endsWith("/manifest.csv")) continue;
            String p = name.substring(0, name.length() - "manifest.csv".length());
            if (prefix == null || p.length() < prefix.length()) prefix = p;
        }
        if (prefix == null) throw new PatchError("This zip has no manifest.csv: it is not the English patch kit.");
        Kit kit = new Kit();
        for (Map.Entry<String, byte[]> e : all.entrySet())
            if (e.getKey().startsWith(prefix)) kit.files.put(e.getKey().substring(prefix.length()), e.getValue());
        kit.version = prefix.replace("/", "");
        return kit;
    }

    /** The extracted kit: the folder with manifest.csv and patches/. */
    public static Kit readFolder(File dir) throws IOException {
        File manifest = new File(dir, "manifest.csv");
        if (!manifest.isFile()) throw new PatchError("No manifest.csv in " + dir.getPath() + ": it is not the English patch kit.");
        Kit kit = new Kit();
        kit.files.put("manifest.csv", readFile(manifest));
        for (String[] row : rows(kit)) {
            File patch = new File(dir, row[3]);
            if (patch.isFile()) kit.files.put(row[3], readFile(patch));
        }
        kit.version = dir.getName();
        return kit;
    }

    private static List<String[]> rows(Kit kit) throws PatchError {
        byte[] m = kit.files.get("manifest.csv");
        if (m == null) throw new PatchError("The kit has no manifest.csv.");
        String[] lines = new String(m, StandardCharsets.UTF_8).replace("\r", "").split("\n");
        if (lines.length < 2 || !String.join(",", HEADER).equals(lines[0].replace("\uFEFF", "").trim()))
            throw new PatchError("manifest.csv has the wrong columns: this is not the kit this launcher knows.");
        List<String[]> rows = new ArrayList<>();
        for (int i = 1; i < lines.length; i++) {
            String line = lines[i].trim();
            if (line.isEmpty()) continue;
            String[] f = line.split(",", -1);
            if (f.length != HEADER.length || f[0].contains("..") || f[0].startsWith("/") || f[3].contains(".."))
                throw new PatchError("manifest.csv line " + (i + 1) + " is not understood.");
            rows.add(f);
        }
        if (rows.isEmpty()) throw new PatchError("manifest.csv lists no files.");
        return rows;
    }

    // ---- applying ----

    /**
     * Checks every file first (the game's original, the kit's patch); writes nothing unless all are right. Then patches
     * them into {@code out} (replaced as a whole only at the end). Returns a line for the player.
     */
    public static String apply(Kit kit, Game game, File out, Progress progress) throws IOException {
        List<String[]> rows = rows(kit);
        List<String> problems = new ArrayList<>();
        int n = 0;
        for (String[] r : rows) {
            progress.at(n++, rows.size() * 2, "Checking " + r[0]);
            byte[] orig = game.read(r[0]);
            if (orig == null) problems.add("missing in your game: " + r[0]);
            else if (!sha(orig).equals(r[1])) problems.add("not the Japanese 1.02 file: " + r[0]);
            byte[] patch = kit.files.get(r[3]);
            if (patch == null) problems.add("missing in the kit: " + r[3]);
            else if (!sha(patch).equals(r[4])) problems.add("damaged in the kit: " + r[3]);
        }
        if (!problems.isEmpty()) {
            StringBuilder s = new StringBuilder("Nothing was written. The patch needs the unmodified Japanese 1.02 game and the whole kit:\n");
            for (int i = 0; i < problems.size() && i < 8; i++) s.append("• ").append(problems.get(i)).append('\n');
            if (problems.size() > 8) s.append("… and ").append(problems.size() - 8).append(" more\n");
            throw new PatchError(s.toString().trim());
        }
        File tmp = new File(out.getPath() + ".new");
        deleteTree(tmp);
        for (String[] r : rows) {
            progress.at(n++, rows.size() * 2, "Patching " + r[0]);
            byte[] data = decode(game.read(r[0]), kit.files.get(r[3]));
            if (!sha(data).equals(r[2])) {
                deleteTree(tmp);
                throw new PatchError("The patched " + r[0] + " is not what the kit expects: nothing was changed.");
            }
            File target = new File(tmp, r[0]);
            File parent = target.getParentFile();
            if (parent != null && !parent.isDirectory() && !parent.mkdirs()) throw new IOException("cannot create " + parent);
            try (FileOutputStream o = new FileOutputStream(target)) { o.write(data); }
        }
        try (FileOutputStream o = new FileOutputStream(new File(tmp, ".kr-english"))) {
            o.write(("English patch " + kit.version + " (vrieza, translation CC BY-NC-SA 4.0), " + rows.size() + " files\n")
                .getBytes(StandardCharsets.UTF_8));
        }
        deleteTree(out);
        if (!tmp.renameTo(out)) throw new IOException("cannot move the patched files into " + out);
        progress.at(n, rows.size() * 2, "Done");
        return String.format(Locale.ROOT, "English patch installed: %d files patched and checked. The game starts in English.", rows.size());
    }

    public static boolean installed(File out) { return new File(out, ".kr-english").isFile(); }

    public static void remove(File out) { deleteTree(out); deleteTree(new File(out.getPath() + ".new")); }

    // ---- VCDIFF (RFC 3284), ported from the kit's apply_kit.py (MIT) ----

    private static final class Op {
        final char kind; final int size, mode;
        Op(char kind, int size, int mode) { this.kind = kind; this.size = size; this.mode = mode; }
    }

    private static final Op[][] TABLE = table();

    private static Op[][] table() {
        List<Op[]> t = new ArrayList<>();
        t.add(new Op[]{new Op('R', 0, 0)});
        for (int s = 0; s < 18; s++) t.add(new Op[]{new Op('A', s, 0)});
        for (int m = 0; m < 9; m++) {
            t.add(new Op[]{new Op('C', 0, m)});
            for (int s = 4; s < 19; s++) t.add(new Op[]{new Op('C', s, m)});
        }
        for (int m = 0; m < 6; m++)
            for (int a = 1; a < 5; a++)
                for (int c = 4; c < 7; c++) t.add(new Op[]{new Op('A', a, 0), new Op('C', c, m)});
        for (int m = 6; m < 9; m++)
            for (int a = 1; a < 5; a++) t.add(new Op[]{new Op('A', a, 0), new Op('C', 4, m)});
        for (int m = 0; m < 9; m++) t.add(new Op[]{new Op('C', 4, m), new Op('A', 1, 0)});
        if (t.size() != 256) throw new IllegalStateException("VCDIFF code table has " + t.size() + " entries");
        return t.toArray(new Op[0][]);
    }

    /** A reader over a byte array with VCDIFF's 7-bit numbers. */
    private static final class Buf {
        final byte[] b; int pos; final int end;
        Buf(byte[] b, int pos, int end) { this.b = b; this.pos = pos; this.end = end; }
        int u8() throws PatchError {
            if (pos >= end) throw new PatchError("patch is cut short");
            return b[pos++] & 0xff;
        }
        long num() throws PatchError {
            long n = 0;
            for (int i = 0; i < 10; i++) {
                int c = u8();
                n = (n << 7) | (c & 127);
                if (c < 128) return n;
            }
            throw new PatchError("a number in the patch is too long");
        }
        int inum() throws PatchError {
            long n = num();
            if (n < 0 || n > Integer.MAX_VALUE) throw new PatchError("a number in the patch is too large");
            return (int) n;
        }
    }

    public static byte[] decode(byte[] orig, byte[] patch) throws PatchError {
        if (patch.length < 5 || (patch[0] & 0xff) != 0xd6 || (patch[1] & 0xff) != 0xc3 || (patch[2] & 0xff) != 0xc4 || patch[3] != 0)
            throw new PatchError("not a VCDIFF patch");
        Buf p = new Buf(patch, 4, patch.length);
        int flags = p.u8();
        if ((flags & 1) != 0) throw new PatchError("patch uses a secondary compressor");
        if ((flags & 2) != 0) throw new PatchError("patch uses a custom code table");
        if ((flags & 4) != 0) { int n = p.inum(); p.pos += n; }
        ByteArrayOutputStream out = new ByteArrayOutputStream(orig.length + (orig.length >> 3));
        while (p.pos < patch.length) {
            int win = p.u8();
            if ((win & 2) != 0 || (win & ~7) != 0) throw new PatchError("patch uses a window type this launcher does not read");
            int srcStart = 0, srcLen = 0;
            if ((win & 1) != 0) {
                srcLen = p.inum();
                srcStart = p.inum();
                if ((long) srcStart + srcLen > orig.length) throw new PatchError("a window reads past the end of the original");
            }
            int total = p.inum();
            int end = p.pos + total;
            int tlen = p.inum();
            if (p.u8() != 0) throw new PatchError("patch uses a secondary compressor");
            int dataLen = p.inum(), instLen = p.inum(), addrLen = p.inum();
            long want = -1;
            if ((win & 4) != 0) {
                if (p.pos + 4 > patch.length) throw new PatchError("patch is cut short");
                want = ((patch[p.pos] & 0xffL) << 24) | ((patch[p.pos + 1] & 0xffL) << 16) | ((patch[p.pos + 2] & 0xffL) << 8) | (patch[p.pos + 3] & 0xffL);
                p.pos += 4;
            }
            int data = p.pos, inst = data + dataLen, addr = inst + instLen;
            if (addr + addrLen != end || end > patch.length) throw new PatchError("a window does not add up (wrong length)");
            byte[] piece = window(orig, srcStart, srcLen, new Buf(patch, data, inst), new Buf(patch, inst, addr),
                                  new Buf(patch, addr, end), tlen);
            if (want >= 0) {
                Adler32 a = new Adler32();
                a.update(piece, 0, piece.length);
                if (a.getValue() != want) throw new PatchError("a window checksum does not match: the patch is damaged");
            }
            out.write(piece, 0, piece.length);
            p.pos = end;
        }
        return out.toByteArray();
    }

    private static byte[] window(byte[] orig, int srcStart, int srcLen, Buf data, Buf inst, Buf addr, int tlen) throws PatchError {
        byte[] out = new byte[tlen];
        int o = 0, next = 0;
        long[] near = new long[4];
        long[] same = new long[768];
        while (inst.pos < inst.end) {
            for (Op op : TABLE[inst.u8()]) {
                int size = op.size == 0 ? inst.inum() : op.size;
                if (o + (long) size > tlen) throw new PatchError("a window writes past its length");
                if (op.kind == 'A') {
                    if (data.pos + size > data.end) throw new PatchError("patch is cut short");
                    System.arraycopy(data.b, data.pos, out, o, size);
                    data.pos += size;
                    o += size;
                } else if (op.kind == 'R') {
                    int v = data.u8();
                    for (int i = 0; i < size; i++) out[o++] = (byte) v;
                } else {
                    long a;
                    if (op.mode < 2) {
                        long v = addr.num();
                        a = op.mode == 0 ? v : srcLen + o - v;
                    } else if (op.mode < 6) {
                        a = near[op.mode - 2] + addr.num();
                    } else {
                        a = same[(op.mode - 6) * 256 + addr.u8()];
                    }
                    near[next] = a;
                    next = (next + 1) % 4;
                    same[(int) (a % 768)] = a;
                    while (size > 0) {
                        int n;
                        if (a < srcLen) {
                            n = (int) Math.min(size, srcLen - a);
                            System.arraycopy(orig, srcStart + (int) a, out, o, n);
                        } else {
                            long t = a - srcLen;
                            n = (int) Math.min(size, o - t);
                            if (n <= 0 || t < 0) throw new PatchError("a copy points past the data written so far");
                            for (int i = 0; i < n; i++) out[o + i] = out[(int) t + i]; // may overlap: byte by byte
                        }
                        o += n;
                        a += n;
                        size -= n;
                    }
                }
            }
        }
        if (o != tlen || data.pos != data.end || addr.pos != addr.end) throw new PatchError("a window does not add up (wrong length)");
        return out;
    }

    // ---- helpers ----

    static String sha(byte[] b) {
        try {
            MessageDigest d = MessageDigest.getInstance("SHA-256");
            StringBuilder s = new StringBuilder(64);
            for (byte x : d.digest(b)) s.append(String.format(Locale.ROOT, "%02x", x));
            return s.toString();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    public static byte[] readAll(InputStream in, int max) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] buf = new byte[1 << 16];
        int n;
        while ((n = in.read(buf)) > 0) {
            o.write(buf, 0, n);
            if (o.size() > max) throw new PatchError("a file of the kit is larger than expected");
        }
        return o.toByteArray();
    }

    static byte[] readFile(File f) throws IOException {
        try (FileInputStream in = new FileInputStream(f)) { return readAll(in, MAX_ENTRY); }
    }

    static void deleteTree(File f) {
        // never follow a link into another folder (kr-viewsafe)
        File[] kids = java.nio.file.Files.isSymbolicLink(f.toPath()) ? null : f.listFiles();
        if (kids != null) for (File k : kids) deleteTree(k);
        //noinspection ResultOfMethodCallIgnored
        f.delete();
    }
}
