package com.zeusstudio.sebha;

import android.content.Context;
import android.graphics.Rect;
import android.os.Build;
import android.view.MotionEvent;
import android.view.VelocityTracker;
import android.view.ViewConfiguration;
import android.widget.FrameLayout;
import java.util.Collections;

/** Turns a finger that moves into a drag. A finger that stays is a tap or a long press for the view inside. */
final class DragLayout extends FrameLayout {
    interface Listener {
        void dragStarted();
        void draggedBy(float dx, float dy);
        /** The speed of the finger, in pixels a second. */
        void dropped(float speedX, float speedY);
    }

    private final Listener listener;
    private final int slop;
    private VelocityTracker speed;
    private float downX, downY;
    private boolean dragging;

    DragLayout(Context context, Listener listener) {
        super(context);
        this.listener = listener;
        slop = ViewConfiguration.get(context).getScaledTouchSlop();
    }

    // At the edge of the screen a drag is for the bubble, not for the back gesture.
    @Override protected void onLayout(boolean changed, int l, int t, int r, int b) {
        super.onLayout(changed, l, t, r, b);
        if (Build.VERSION.SDK_INT >= 29)
            setSystemGestureExclusionRects(Collections.singletonList(new Rect(0, 0, r - l, b - t)));
    }

    @Override public boolean onInterceptTouchEvent(MotionEvent e) {
        follow(e);
        return dragging;
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        follow(e);
        return true;
    }

    // Screen coordinates: the window itself moves under the finger.
    private void follow(MotionEvent e) {
        int action = e.getActionMasked();
        if (action == MotionEvent.ACTION_DOWN) {
            if (speed != null) speed.recycle();
            speed = VelocityTracker.obtain();
            downX = e.getRawX();
            downY = e.getRawY();
            dragging = false;
        }
        if (speed == null) return;
        MotionEvent onScreen = MotionEvent.obtain(e);
        onScreen.setLocation(e.getRawX(), e.getRawY());
        speed.addMovement(onScreen);
        onScreen.recycle();

        if (action != MotionEvent.ACTION_CANCEL) {
            float dx = e.getRawX() - downX, dy = e.getRawY() - downY, way = (float) Math.hypot(dx, dy);
            if (!dragging && way > slop) {
                // Take off the slop alone, so that the bubble does not jump, and a quick flick loses nothing.
                dragging = true;
                downX += dx * slop / way;
                downY += dy * slop / way;
                listener.dragStarted();
            }
            if (dragging) listener.draggedBy(e.getRawX() - downX, e.getRawY() - downY);
        }
        if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
            speed.computeCurrentVelocity(1000);
            if (dragging) listener.dropped(speed.getXVelocity(), speed.getYVelocity());
            speed.recycle();
            speed = null;
            dragging = false;
        }
    }
}
