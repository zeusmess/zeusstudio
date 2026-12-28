package com.zeusstudio.sebha;

import android.content.Context;
import android.graphics.drawable.GradientDrawable;

final class Glass {
    static final int GOLD = 0xFFF2D48A;

    private Glass() {}

    static int dp(Context context, float value) {
        return Math.round(value * context.getResources().getDisplayMetrics().density);
    }

    /** The pane behind the counter in the app. */
    static GradientDrawable pane(Context context, float radiusDp) {
        GradientDrawable d = new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{0x751D5F5B, 0x750B3533, 0x7507211F});
        d.setCornerRadius(dp(context, radiusDp));
        d.setStroke(Math.max(1, dp(context, 1)), 0x73FFFFFF);
        return d;
    }
}
