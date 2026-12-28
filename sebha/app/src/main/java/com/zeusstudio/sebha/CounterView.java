package com.zeusstudio.sebha;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.view.View;

/** 33 beads round a crescent that holds the number. The small one is the floating bubble. */
final class CounterView extends View {
    private final Store store;
    private final boolean small;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path moon = new Path();
    private final Path star = new Path();
    private final Path bite = new Path();
    private Shader gold;

    CounterView(Context context, Store store, boolean small) {
        super(context);
        this.store = store;
        this.small = small;
    }

    void refresh() {
        setContentDescription(getResources().getString(small ? R.string.open_sebha : R.string.count_one)
                + "، " + store.name() + "، " + Rounds.shown(store.count(), store.target()));
        invalidate();
    }

    @Override protected void onSizeChanged(int w, int h, int oldW, int oldH) {
        float r = Math.min(w, h) / 2f * (small ? 0.72f : 0.76f), cx = w / 2f, cy = h / 2f;
        moon.reset();
        moon.addCircle(cx, cy, r, Path.Direction.CW);
        bite.reset();
        bite.addCircle(cx + r * 0.17f, cy - r * 0.13f, r * 0.84f, Path.Direction.CW);
        moon.op(bite, Path.Op.DIFFERENCE);
        gold = new LinearGradient(cx - r, cy + r, cx + r, cy - r, 0xFFE3B95A, 0xFFFFF0C4, Shader.TileMode.CLAMP);
        // An eight-pointed star (two squares) in the mouth of the crescent.
        star.reset();
        double mouth = Math.toRadians(-43);
        float sx = cx + (float) Math.cos(mouth) * r * 0.9f, sy = cy + (float) Math.sin(mouth) * r * 0.9f, s = r * 0.115f;
        for (int i = 0; i < 16; i++) {
            double a = Math.PI * i / 8;
            float d = i % 2 == 0 ? s : s * 0.765f;
            float x = sx + (float) Math.cos(a) * d, y = sy + (float) Math.sin(a) * d;
            if (i == 0) star.moveTo(x, y); else star.lineTo(x, y);
        }
        star.close();
    }

    @Override protected void onDraw(Canvas canvas) {
        float cx = getWidth() / 2f, cy = getHeight() / 2f, half = Math.min(cx, cy);
        int count = store.count(), lit = Rounds.beads(count, store.target());

        float ring = half * (small ? 0.86f : 0.9f), bead = half * (small ? 0.045f : 0.058f);
        paint.setStyle(Paint.Style.FILL);
        paint.setShader(null);
        for (int i = 0; i < Rounds.BEADS; i++) {
            double a = 2 * Math.PI * i / Rounds.BEADS - Math.PI / 2;
            boolean on = i < lit, last = i == lit - 1;
            paint.setColor(on ? Glass.GOLD : 0x59FFFFFF);
            canvas.drawCircle(cx + (float) Math.cos(a) * ring, cy + (float) Math.sin(a) * ring,
                    last ? bead * 1.35f : on ? bead : bead * 0.8f, paint);
        }

        // A darker lens in the crescent, so that the number reads over a white page too.
        paint.setColor(0x6607211F);
        canvas.drawPath(bite, paint);
        paint.setColor(0xFFFFFFFF);
        paint.setShader(gold);
        canvas.drawPath(moon, paint);
        if (!small) canvas.drawPath(star, paint);
        paint.setShader(null);

        String text = store.digits(Rounds.shown(count, store.target()));
        float size = half * (text.length() < 3 ? 0.6f : text.length() == 3 ? 0.5f : 0.4f);
        float tx = cx + half * 0.1f, ty = cy - half * (small ? 0.08f : 0.05f);
        paint.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        paint.setFontFeatureSettings("tnum");
        paint.setTextAlign(Paint.Align.CENTER);
        paint.setTextSize(size);
        paint.setColor(0xFFFFFFFF);
        paint.setShadowLayer(half * 0.06f, 0, 0, 0xB3061C1B);
        canvas.drawText(text, tx, ty - (paint.ascent() + paint.descent()) / 2, paint);
        if (!small && store.target() > 0) {
            paint.setTypeface(Typeface.DEFAULT);
            paint.setTextSize(Glass.dp(getContext(), 12));
            canvas.drawText(getResources().getString(R.string.round) + " "
                    + store.digits(Rounds.round(count, store.target())), tx, cy + half * 0.42f, paint);
        }
        paint.clearShadowLayer();
    }
}
