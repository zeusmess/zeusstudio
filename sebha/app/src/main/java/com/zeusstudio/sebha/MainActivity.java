package com.zeusstudio.sebha;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;

/** The sebha itself, the switch that makes it float, and its settings. */
public final class MainActivity extends Activity implements SharedPreferences.OnSharedPreferenceChangeListener {
    private static final int INK = 0xFFFFFFFF, GRAY = 0xBFFFFFFF, DARK = 0xFF0A302F;

    private Store store;
    private SebhaPanel panel;
    private TextView stats, hint;
    private Button main;
    private final TextView[] targets = new TextView[Store.TARGETS.length];
    private boolean waitingForPermission;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        store = new Store(this);
        waitingForPermission = state != null && state.getBoolean("waiting");

        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setGravity(Gravity.CENTER_HORIZONTAL);
        page.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        int side = dp(20);
        page.setPadding(side, dp(20), side, dp(24));

        panel = new SebhaPanel(this, store, null);
        panel.setBackground(Glass.pane(this, SebhaPanel.RADIUS, 20));
        page.addView(panel, new LinearLayout.LayoutParams(dp(SebhaPanel.WIDTH), dp(SebhaPanel.HEIGHT)));

        stats = text(15, GRAY, false);
        page.addView(stats, wide(16));

        main = new Button(this);
        main.setTextSize(17);
        main.setAllCaps(false);
        main.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        main.setStateListAnimator(null);
        main.setMinHeight(dp(52));
        main.setOnClickListener(v -> toggle());
        page.addView(main, wide(16));
        hint = text(13, GRAY, false);
        page.addView(hint, wide(8));

        page.addView(heading(R.string.round_size), wide(28));
        LinearLayout choices = new LinearLayout(this);
        for (int i = 0; i < targets.length; i++) {
            int target = Store.TARGETS[i];
            TextView t = text(15, INK, true);
            t.setMinHeight(dp(44));
            t.setGravity(Gravity.CENTER);
            t.setOnClickListener(v -> store.prefs.edit().putInt("target", target).apply());
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1);
            if (i > 0) p.setMarginStart(dp(8));
            choices.addView(t, p);
            targets[i] = t;
        }
        page.addView(choices, wide(8));

        page.addView(heading(R.string.tint), wide(24));
        SeekBar tint = new SeekBar(this);
        tint.setMax(100);
        tint.setProgress(store.tint());
        tint.setContentDescription(getString(R.string.tint));
        tint.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar bar, int value, boolean user) {
                if (user) store.prefs.edit().putInt("tint", value).apply();
            }
            @Override public void onStartTrackingTouch(SeekBar bar) {}
            @Override public void onStopTrackingTouch(SeekBar bar) {}
        });
        LinearLayout slider = new LinearLayout(this);
        slider.setGravity(Gravity.CENTER_VERTICAL);
        TextView clear = text(13, GRAY, false), solid = text(13, GRAY, false);
        clear.setText(R.string.clear);
        solid.setText(R.string.solid);
        slider.addView(clear);
        slider.addView(tint, new LinearLayout.LayoutParams(0, dp(44), 1));
        slider.addView(solid);
        page.addView(slider, wide(0));

        page.addView(option(R.string.vibrate, "vibrate", store.vibrate()), wide(12));
        page.addView(option(R.string.arabic_digits, "arabicDigits", store.arabicDigits()), wide(0));

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.addView(page);
        FrameLayout root = new FrameLayout(this);
        root.addView(scroll);
        if (Build.VERSION.SDK_INT >= 30) {
            root.setOnApplyWindowInsetsListener((v, insets) -> {
                android.graphics.Insets bars = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom);
                return WindowInsets.CONSUMED;
            });
        }
        setContentView(root);
    }

    @Override protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        out.putBoolean("waiting", waitingForPermission);
    }

    @Override protected void onResume() {
        super.onResume();
        store.prefs.registerOnSharedPreferenceChangeListener(this);
        boolean allowed = Settings.canDrawOverlays(this);
        if (waitingForPermission && allowed) turnOn();
        else if (store.enabled() && allowed) FloatingService.start(this);
        waitingForPermission = false;
        refresh();
    }

    @Override protected void onPause() {
        store.prefs.unregisterOnSharedPreferenceChangeListener(this);
        super.onPause();
    }

    @Override public void onSharedPreferenceChanged(SharedPreferences prefs, String key) { refresh(); }

    private void toggle() {
        if (!Settings.canDrawOverlays(this)) {
            waitingForPermission = true;
            startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + getPackageName())));
        } else if (store.enabled()) {
            store.enable(false);
        } else {
            turnOn();
        }
    }

    private void turnOn() {
        store.enable(true);
        FloatingService.start(this);
        // Only for the notification with the stop button. The sebha floats without it too.
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
    }

    private void refresh() {
        panel.refresh();
        stats.setText(getString(R.string.today) + " " + store.digits(store.today()) + "   ·   "
                + getString(R.string.total) + " " + store.digits(store.total()));
        boolean allowed = Settings.canDrawOverlays(this), on = allowed && store.enabled();
        main.setText(!allowed ? R.string.allow : on ? R.string.stop : R.string.start);
        main.setTextColor(on ? INK : DARK);
        main.setBackground(plate(on ? 0x26FFFFFF : Glass.GOLD, 26));
        hint.setText(!allowed ? R.string.allow_hint : on ? R.string.running_hint : R.string.idle_hint);
        for (int i = 0; i < targets.length; i++) {
            int target = Store.TARGETS[i];
            boolean chosen = target == store.target();
            targets[i].setText(target == 0 ? getString(R.string.unlimited) : store.digits(target));
            targets[i].setTextColor(chosen ? DARK : INK);
            targets[i].setBackground(plate(chosen ? Glass.GOLD : 0x1FFFFFFF, 22));
            targets[i].setSelected(chosen);
        }
    }

    private RippleDrawable plate(int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radius));
        return new RippleDrawable(ColorStateList.valueOf(0x40FFFFFF), d, null);
    }

    private Switch option(int label, String key, boolean on) {
        Switch s = new Switch(this);
        s.setText(label);
        s.setTextSize(15);
        s.setTextColor(INK);
        s.setMinHeight(dp(52));
        s.setChecked(on);
        s.setOnCheckedChangeListener((v, value) -> store.prefs.edit().putBoolean(key, value).apply());
        return s;
    }

    private TextView heading(int label) {
        TextView t = text(15, INK, true);
        t.setGravity(Gravity.START);
        t.setText(label);
        return t;
    }

    private TextView text(int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private LinearLayout.LayoutParams wide(int top) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        p.topMargin = dp(top);
        return p;
    }

    private int dp(float v) { return Glass.dp(this, v); }
}
