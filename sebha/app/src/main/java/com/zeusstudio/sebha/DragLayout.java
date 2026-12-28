package com.zeusstudio.sebha;

import android.content.Context;
import android.view.MotionEvent;
import android.view.ViewConfiguration;
import android.widget.FrameLayout;

/** Turns a finger that moves into a drag, wherever it went down. A finger that stays is a tap for the views inside. */
final class DragLayout extends FrameLayout {
    interface Listener {
        void dragStarted();
        void draggedBy(float dx, float dy);
        void dropped();
    }

    private final Listener listener;
    private final int slop;
    private float downX, downY;
    private boolean dragging;

    DragLayout(Context context, Listener listener) {
        super(context);
        this.listener = listener;
        slop = ViewConfiguration.get(context).getScaledTouchSlop();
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
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
                downX = e.getRawX();
                downY = e.getRawY();
                dragging = false;
                break;
            case MotionEvent.ACTION_MOVE:
                float dx = e.getRawX() - downX, dy = e.getRawY() - downY;
                if (!dragging && Math.hypot(dx, dy) > slop) {
                    dragging = true;
                    listener.dragStarted();
                }
                if (dragging) listener.draggedBy(dx, dy);
                break;
            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_CANCEL:
                if (dragging) listener.dropped();
                dragging = false;
                break;
        }
    }
}
