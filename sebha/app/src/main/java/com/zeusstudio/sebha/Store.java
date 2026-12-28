package com.zeusstudio.sebha;

import android.content.Context;
import android.content.SharedPreferences;
import java.time.LocalDate;
import java.util.Locale;

/** Everything that is kept on the phone: a count for each dhikr, the totals and the settings. */
final class Store {
    static final int[] TARGETS = {33, 99, 100, 0};

    final SharedPreferences prefs;
    private final String[] names;

    Store(Context context) {
        prefs = context.getSharedPreferences("sebha", Context.MODE_PRIVATE);
        names = context.getResources().getStringArray(R.array.dhikr);
    }

    int dhikr() { return Math.floorMod(prefs.getInt("dhikr", 0), names.length); }
    String name() { return names[dhikr()]; }
    void step(int by) { prefs.edit().putInt("dhikr", Math.floorMod(dhikr() + by, names.length)).remove("beforeReset").apply(); }

    private String countKey() { return "count" + dhikr(); }
    int count() { return prefs.getInt(countKey(), 0); }
    int target() { return prefs.getInt("target", 33); }
    int total() { return prefs.getInt("total", 0); }
    int today() { return LocalDate.now().toString().equals(prefs.getString("day", "")) ? prefs.getInt("today", 0) : 0; }

    void add() { change(1); }

    boolean canUndo() { return count() > 0 || prefs.getInt("beforeReset", 0) > 0; }

    /** Takes back the last tap, or a reset if that came last. */
    void undo() {
        int before = prefs.getInt("beforeReset", 0);
        if (before > 0) prefs.edit().putInt(countKey(), before).remove("beforeReset").apply();
        else if (count() > 0) change(-1);
    }

    void reset() {
        if (count() > 0) prefs.edit().putInt("beforeReset", count()).putInt(countKey(), 0).apply();
    }

    private void change(int by) {
        prefs.edit()
                .putInt(countKey(), count() + by)
                .putInt("total", Math.max(0, total() + by))
                .putInt("today", Math.max(0, today() + by))
                .putString("day", LocalDate.now().toString())
                .remove("beforeReset")
                .apply();
    }

    boolean vibrate() { return prefs.getBoolean("vibrate", true); }
    boolean arabicDigits() { return prefs.getBoolean("arabicDigits", false); }
    /** How dark the glass is, 0 to 100. */
    int tint() { return prefs.getInt("tint", 45); }
    boolean enabled() { return prefs.getBoolean("enabled", false); }
    void enable(boolean on) { prefs.edit().putBoolean("enabled", on).apply(); }

    String digits(int n) {
        String s = String.format(Locale.ENGLISH, "%d", n);
        if (!arabicDigits()) return s;
        StringBuilder out = new StringBuilder();
        for (char c : s.toCharArray()) out.append((char) (c - '0' + '٠'));
        return out.toString();
    }
}
