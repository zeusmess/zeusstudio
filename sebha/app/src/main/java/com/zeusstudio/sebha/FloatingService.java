package com.zeusstudio.sebha;

import android.animation.ValueAnimator;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ServiceInfo;
import android.content.res.Configuration;
import android.graphics.Insets;
import android.graphics.PixelFormat;
import android.graphics.Point;
import android.graphics.drawable.Icon;
import android.hardware.display.DisplayManager;
import android.os.Build;
import android.os.IBinder;
import android.provider.Settings;
import android.view.Display;
import android.view.Gravity;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.WindowMetrics;
import android.view.animation.DecelerateInterpolator;
import java.lang.reflect.Field;

/** Keeps the sebha over the other apps: a small clear bubble. A tap on it counts, a long press starts again. */
public final class FloatingService extends Service
        implements SharedPreferences.OnSharedPreferenceChangeListener, DragLayout.Listener {
    static final String STOP = "stop", RESET = "reset";
    private static final String CHANNEL = "floating";
    private static final int SIZE = 60, MARGIN = 4;

    private final WindowManager.LayoutParams at = new WindowManager.LayoutParams();
    private Store store;
    private Context windowContext;
    private WindowManager windows;
    private DragLayout window;
    private BubbleView bubble;
    private ValueAnimator glide;
    private Point room;
    private int startX, startY;
    private boolean moveQueued;

    /** False if the person has not allowed drawing over other apps. */
    static boolean start(Context context) {
        if (!Settings.canDrawOverlays(context)) return false;
        context.startForegroundService(new Intent(context, FloatingService.class));
        return true;
    }

    @Override public IBinder onBind(Intent intent) { return null; }

    @Override public void onCreate() {
        super.onCreate();
        store = new Store(this);
        store.prefs.registerOnSharedPreferenceChangeListener(this);
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        goForeground();
        String action = intent == null ? null : intent.getAction();
        if (STOP.equals(action)) store.enable(false);
        if (RESET.equals(action)) store.reset();
        if (!store.enabled() || !Settings.canDrawOverlays(this)) {
            stopSelf();
            return START_NOT_STICKY;
        }
        if (window == null) show();
        return START_STICKY;
    }

    @Override public void onDestroy() {
        store.prefs.unregisterOnSharedPreferenceChangeListener(this);
        if (glide != null) glide.cancel();
        if (window != null) windows.removeViewImmediate(window);
        window = null;
        super.onDestroy();
    }

    @Override public void onConfigurationChanged(Configuration config) {
        super.onConfigurationChanged(config);
        if (window == null) return;
        if (glide != null) glide.cancel();
        room = room();
        restPlace();
        move();
    }

    @Override public void onSharedPreferenceChanged(SharedPreferences prefs, String key) {
        if ("enabled".equals(key) && !store.enabled()) stopSelf();
        else if (bubble != null && !"side".equals(key) && !"height".equals(key)) bubble.refresh();
    }

    private void show() {
        windowContext = this;
        if (Build.VERSION.SDK_INT >= 30) {
            Display display = getSystemService(DisplayManager.class).getDisplay(Display.DEFAULT_DISPLAY);
            windowContext = createDisplayContext(display)
                    .createWindowContext(WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY, null);
        }
        windows = windowContext.getSystemService(WindowManager.class);
        room = room();

        bubble = new BubbleView(windowContext, store);
        bubble.setOnClickListener(v -> {
            store.add();
            bubble.pulse();
            Buzz.tap(this, store);
        });
        bubble.setOnLongClickListener(v -> {
            store.reset();
            bubble.pulse();
            Buzz.reset(this, store);
            return true;
        });
        // The buzz of the settings above is the only one.
        bubble.setHapticFeedbackEnabled(false);
        window = new DragLayout(windowContext, this);
        window.addView(bubble);

        at.type = WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY;
        at.flags = WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL
                | WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED;
        at.format = PixelFormat.TRANSLUCENT;
        at.gravity = Gravity.TOP | Gravity.LEFT;
        at.width = at.height = Glass.dp(this, SIZE);
        at.setTitle("Sebha");
        noMoveAnimation();
        restPlace();
        windows.addView(window, at);
    }

    /** Android otherwise slides a window to each new place, so that it trails behind the finger. */
    private void noMoveAnimation() {
        if (Build.VERSION.SDK_INT >= 34) {
            at.setCanPlayMoveAnimation(false);
            return;
        }
        try {
            Field flags = WindowManager.LayoutParams.class.getField("privateFlags");
            flags.setInt(at, flags.getInt(at) | 0x40); // PRIVATE_FLAG_NO_MOVE_ANIMATION
        } catch (ReflectiveOperationException e) {
            // The drag still works, only less smoothly.
        }
    }

    private int edge(boolean right) {
        int margin = Glass.dp(this, MARGIN);
        return right ? room.x - at.width - margin : margin;
    }

    private void restPlace() {
        at.x = edge(store.prefs.getBoolean("side", true));
        at.y = clamp(Math.round(store.prefs.getFloat("height", 0.4f) * room.y - at.height / 2f), room.y - at.height);
    }

    private static int clamp(int value, int max) { return Math.max(0, Math.min(value, max)); }

    /** At most one move for each frame of the screen. */
    private void queueMove() {
        if (moveQueued) return;
        moveQueued = true;
        window.postOnAnimation(() -> {
            moveQueued = false;
            move();
        });
    }

    private void move() {
        if (window != null && window.isAttachedToWindow()) windows.updateViewLayout(window, at);
    }

    @Override public void dragStarted() {
        if (glide != null) glide.cancel();
        startX = at.x;
        startY = at.y;
    }

    @Override public void draggedBy(float dx, float dy) {
        at.x = clamp(Math.round(startX + dx), room.x - at.width);
        at.y = clamp(Math.round(startY + dy), room.y - at.height);
        queueMove();
    }

    /** Glides to the edge that the finger was heading for, and a little on in its direction. */
    @Override public void dropped(float speedX, float speedY) {
        int fromX = at.x, fromY = at.y;
        boolean right = fromX + at.width / 2f + speedX * 0.12f > room.x / 2f;
        int toX = edge(right), toY = clamp(Math.round(fromY + speedY * 0.08f), room.y - at.height);
        store.prefs.edit().putBoolean("side", right).putFloat("height", (toY + at.height / 2f) / room.y).apply();
        glide = ValueAnimator.ofFloat(0, 1).setDuration(320);
        glide.setInterpolator(new DecelerateInterpolator(2.2f));
        glide.addUpdateListener(a -> {
            float t = (float) a.getAnimatedValue();
            at.x = Math.round(fromX + (toX - fromX) * t);
            at.y = Math.round(fromY + (toY - fromY) * t);
            move();
        });
        glide.start();
    }

    /** The screen without the system bars. */
    private Point room() {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowMetrics m = windows.getMaximumWindowMetrics();
            Insets bars = m.getWindowInsets().getInsetsIgnoringVisibility(
                    WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            return new Point(m.getBounds().width() - bars.left - bars.right,
                    m.getBounds().height() - bars.top - bars.bottom);
        }
        Point size = new Point();
        windows.getDefaultDisplay().getSize(size);
        return size;
    }

    private void goForeground() {
        NotificationManager manager = getSystemService(NotificationManager.class);
        NotificationChannel channel = new NotificationChannel(CHANNEL, getString(R.string.channel), NotificationManager.IMPORTANCE_LOW);
        channel.setShowBadge(false);
        manager.createNotificationChannel(channel);
        PendingIntent app = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        PendingIntent stop = PendingIntent.getService(this, 1, new Intent(this, FloatingService.class).setAction(STOP), PendingIntent.FLAG_IMMUTABLE);
        PendingIntent reset = PendingIntent.getService(this, 2, new Intent(this, FloatingService.class).setAction(RESET), PendingIntent.FLAG_IMMUTABLE);
        Notification note = new Notification.Builder(this, CHANNEL)
                .setSmallIcon(R.drawable.ic_moon)
                .setContentTitle(getString(R.string.running))
                .setContentIntent(app)
                .setOngoing(true)
                .addAction(new Notification.Action.Builder(Icon.createWithResource(this, R.drawable.ic_reset), getString(R.string.reset), reset).build())
                .addAction(new Notification.Action.Builder(Icon.createWithResource(this, R.drawable.ic_moon), getString(R.string.stop), stop).build())
                .build();
        if (Build.VERSION.SDK_INT >= 34) startForeground(1, note, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE);
        else startForeground(1, note);
    }
}
