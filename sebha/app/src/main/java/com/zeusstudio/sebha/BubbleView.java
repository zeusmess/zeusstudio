package com.zeusstudio.sebha;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.view.View;

/**
 * The floating bubble: clear glass with no colour of its own. All that it draws is white light with a
 * thin soft shade round it, so that it reads over a white page as well as over a dark one.
 */
final class BubbleView extends View {
    private static final int SHADE = 0xD9000000;

    private final Store store;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path moon = new Path();
    private Shader glass, rim, moonLight;

    BubbleView(Context context, Store store) {
        super(context);
        this.store = store;
        refresh();
    }

    void refresh() {
        setContentDescription(getResources().getString(R.string.count_one) + "، " + store.name() + "، "
                + Rounds.shown(store.count(), store.target()));
        invalidate();
    }

    /** A short press inwards, as an answer to each tap. */
    void pulse() {
        animate().cancel();
        setScaleX(0.9f);
        setScaleY(0.9f);
        animate().scaleX(1f).scaleY(1f).setDuration(160).start();
    }

    @Override protected void onSizeChanged(int w, int h, int oldW, int oldH) {
        float c = w / 2f, r = c * 0.74f;
        moon.reset();
        moon.addCircle(c, c, r, Path.Direction.CW);
        Path bite = new Path();
        bite.addCircle(c + r * 0.19f, c - r * 0.15f, r * 0.82f, Path.Direction.CW);
        moon.op(bite, Path.Op.DIFFERENCE);
        glass = new LinearGradient(0, 0, w, h, new int[]{0x40FFFFFF, 0x0DFFFFFF, 0x1FFFFFFF}, null, Shader.TileMode.CLAMP);
        rim = new LinearGradient(0, 0, w, h, new int[]{0xF2FFFFFF, 0x4DFFFFFF, 0xB3FFFFFF}, null, Shader.TileMode.CLAMP);
        moonLight = new LinearGradient(0, h, w, 0, 0xA6FFFFFF, 0xF2FFFFFF, Shader.TileMode.CLAMP);
    }

    @Override protected void onDraw(Canvas canvas) {
        float c = getWidth() / 2f, dp = getResources().getDisplayMetrics().density, edge = c - 2 * dp;

        paint.setStyle(Paint.Style.FILL);
        paint.setColor(0x24000000);
        canvas.drawCircle(c, c, edge, paint);
        paint.setColor(0xFFFFFFFF);
        paint.setShader(glass);
        canvas.drawCircle(c, c, edge, paint);
        paint.setShader(null);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(dp * 2.2f);
        paint.setColor(0x33000000);
        canvas.drawCircle(c, c, edge, paint);
        paint.setStrokeWidth(dp * 1.2f);
        paint.setColor(0xFFFFFFFF);
        paint.setShader(rim);
        canvas.drawCircle(c, c, edge, paint);
        paint.setShader(null);

        int count = store.count(), lit = Rounds.beads(count, store.target());
        float ring = edge * 0.87f;
        paint.setStyle(Paint.Style.FILL);
        for (int i = 0; i < Rounds.BEADS; i++) {
            double a = 2 * Math.PI * i / Rounds.BEADS - Math.PI / 2;
            float x = c + (float) Math.cos(a) * ring, y = c + (float) Math.sin(a) * ring;
            if (i < lit) {
                paint.setColor(0x80000000);
                canvas.drawCircle(x, y, dp * 1.9f, paint);
            }
            paint.setColor(i < lit ? 0xFFFFFFFF : 0x66FFFFFF);
            canvas.drawCircle(x, y, dp * (i < lit ? 1.35f : 0.9f), paint);
        }

        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(dp);
        paint.setColor(0x4D000000);
        canvas.drawPath(moon, paint);
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(0xFFFFFFFF);
        paint.setShader(moonLight);
        canvas.drawPath(moon, paint);
        paint.setShader(null);

        String text = store.digits(Rounds.shown(count, store.target()));
        paint.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        paint.setTextAlign(Paint.Align.CENTER);
        paint.setTextSize(c * (text.length() < 3 ? 0.68f : text.length() == 3 ? 0.56f : 0.4f));
        float x = c + c * 0.1f, y = c - c * 0.07f - (paint.ascent() + paint.descent()) / 2;
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStrokeWidth(dp * 2.4f);
        paint.setColor(SHADE);
        canvas.drawText(text, x, y, paint);
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(0xFFFFFFFF);
        canvas.drawText(text, x, y, paint);
    }
}
