package com.zeusstudio.sebha;

import android.content.Context;
import android.graphics.drawable.GradientDrawable;

final class Glass {
    static final int GOLD = 0xFFF2D48A;

    private Glass() {}

    static int dp(Context context, float value) {
        return Math.round(value * context.getResources().getDisplayMetrics().density);
    }

    /** See-through deep green, lighter at the top corner, with a bright rim. tint: 0 clear to 100 dark. */
    static GradientDrawable pane(Context context, float radiusDp, int tint) {
        int alpha = 50 + tint * 185 / 100;
        GradientDrawable d = new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{alpha << 24 | 0x1D5F5B, alpha << 24 | 0x0B3533, alpha << 24 | 0x07211F});
        d.setCornerRadius(dp(context, radiusDp));
        d.setStroke(Math.max(1, dp(context, 1)), 0x73FFFFFF);
        return d;
    }
}
