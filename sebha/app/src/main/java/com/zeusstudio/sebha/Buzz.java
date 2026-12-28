package com.zeusstudio.sebha;

import android.content.Context;
import android.os.VibrationEffect;
import android.os.Vibrator;

final class Buzz {
    private Buzz() {}

    /** Light for a bead, long at the end of a round. */
    static void tap(Context context, Store store) {
        play(context, store, Rounds.completes(store.count(), store.target())
                ? VibrationEffect.createWaveform(new long[]{0, 90, 80, 160}, -1)
                : VibrationEffect.createOneShot(18, VibrationEffect.DEFAULT_AMPLITUDE));
    }

    static void reset(Context context, Store store) {
        play(context, store, VibrationEffect.createOneShot(60, VibrationEffect.DEFAULT_AMPLITUDE));
    }

    private static void play(Context context, Store store, VibrationEffect effect) {
        Vibrator v = context.getSystemService(Vibrator.class);
        if (!store.vibrate() || v == null || !v.hasVibrator()) return;
        v.cancel();
        v.vibrate(effect);
    }
}
