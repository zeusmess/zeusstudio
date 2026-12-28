package com.zeusstudio.sebha;

import android.content.Context;
import android.graphics.Typeface;
import android.graphics.drawable.RippleDrawable;
import android.content.res.ColorStateList;
import android.graphics.drawable.GradientDrawable;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.view.Gravity;
import android.view.View;
import android.widget.ImageButton;
import android.widget.LinearLayout;
import android.widget.TextView;

/** The open sebha: the dhikr, the counter to tap, and undo, minimize and reset. */
final class SebhaPanel extends LinearLayout {
    static final int WIDTH = 224, HEIGHT = 312, RADIUS = 32;

    private final Store store;
    private final CounterView counter;
    private final TextView name;
    private final ImageButton undo, reset;

    /** minimize: null leaves its button out. */
    SebhaPanel(Context context, Store store, Runnable minimize) {
        super(context);
        this.store = store;
        setOrientation(VERTICAL);
        setLayoutDirection(LAYOUT_DIRECTION_RTL);
        int pad = dp(10);
        setPadding(pad, pad, pad, pad);

        name = new TextView(context);
        name.setTextColor(0xFFFFFFFF);
        name.setTextSize(17);
        name.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        name.setGravity(Gravity.CENTER);
        name.setMaxLines(1);
        name.setShadowLayer(dp(3), 0, 0, 0xB3061C1B);
        name.setAutoSizeTextTypeUniformWithConfiguration(12, 17, 1, android.util.TypedValue.COMPLEX_UNIT_SP);
        LinearLayout top = row();
        top.addView(button(R.drawable.ic_right, R.string.previous, () -> store.step(-1)));
        top.addView(name, new LayoutParams(0, dp(44), 1));
        top.addView(button(R.drawable.ic_left, R.string.next, () -> store.step(1)));
        addView(top);

        counter = new CounterView(context, store, false);
        counter.setOnClickListener(v -> { store.add(); buzz(); });
        addView(counter, new LayoutParams(LayoutParams.MATCH_PARENT, 0, 1));

        LinearLayout bottom = row();
        undo = button(R.drawable.ic_undo, R.string.undo, store::undo);
        reset = button(R.drawable.ic_reset, R.string.reset, store::reset);
        bottom.addView(undo);
        bottom.addView(new View(context), new LayoutParams(0, 1, 1));
        if (minimize != null) {
            bottom.addView(button(R.drawable.ic_minimize, R.string.minimize, minimize));
            bottom.addView(new View(context), new LayoutParams(0, 1, 1));
        }
        bottom.addView(reset);
        addView(bottom);
        refresh();
    }

    void refresh() {
        name.setText(store.name());
        counter.refresh();
        able(undo, store.canUndo());
        able(reset, store.count() > 0);
    }

    private void buzz() {
        if (!store.vibrate()) return;
        Vibrator v = getContext().getSystemService(Vibrator.class);
        if (v == null || !v.hasVibrator()) return;
        v.cancel();
        v.vibrate(Rounds.completes(store.count(), store.target())
                ? VibrationEffect.createWaveform(new long[]{0, 90, 80, 160}, -1)
                : VibrationEffect.createOneShot(18, VibrationEffect.DEFAULT_AMPLITUDE));
    }

    private static void able(View view, boolean on) {
        view.setEnabled(on);
        view.setAlpha(on ? 1f : 0.35f);
    }

    private LinearLayout row() {
        LinearLayout row = new LinearLayout(getContext());
        row.setGravity(Gravity.CENTER_VERTICAL);
        return row;
    }

    private ImageButton button(int icon, int label, Runnable action) {
        ImageButton b = new ImageButton(getContext());
        b.setImageResource(icon);
        b.setContentDescription(getResources().getString(label));
        GradientDrawable disc = new GradientDrawable();
        disc.setShape(GradientDrawable.OVAL);
        disc.setColor(0x26FFFFFF);
        b.setBackground(new RippleDrawable(ColorStateList.valueOf(0x66FFFFFF), disc, null));
        b.setPadding(dp(12), dp(12), dp(12), dp(12));
        b.setScaleType(ImageButton.ScaleType.FIT_CENTER);
        b.setLayoutParams(new LayoutParams(dp(44), dp(44)));
        b.setOnClickListener(v -> action.run());
        return b;
    }

    private int dp(float v) { return Glass.dp(getContext(), v); }
}
