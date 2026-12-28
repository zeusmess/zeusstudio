package com.zeusstudio.sebha;

import android.app.Dialog;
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
import android.graphics.Point;
import android.graphics.drawable.Icon;
import android.hardware.display.DisplayManager;
import android.os.Build;
import android.os.IBinder;
import android.provider.Settings;
import android.view.Display;
import android.view.Gravity;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.WindowMetrics;

/** Keeps the sebha over the other apps: a bubble at the edge that opens into the panel. */
public final class FloatingService extends Service
        implements SharedPreferences.OnSharedPreferenceChangeListener, DragLayout.Listener {
    static final String STOP = "stop";
    private static final String CHANNEL = "floating";
    private static final int BUBBLE = 68;

    private Store store;
    private Context windowContext;
    // A Dialog, as only a Window can blur just what lies behind it.
    private Dialog dialog;
    private SebhaPanel panel;
    private CounterView bubble;
    private boolean open;
    private int startX, startY;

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
        if (intent != null && STOP.equals(intent.getAction())) store.enable(false);
        if (!store.enabled() || !Settings.canDrawOverlays(this)) {
            stopSelf();
            return START_NOT_STICKY;
        }
        if (dialog == null) {
            createWindow();
            show(false);
        }
        return START_STICKY;
    }

    @Override public void onDestroy() {
        store.prefs.unregisterOnSharedPreferenceChangeListener(this);
        if (dialog != null) dialog.dismiss();
        super.onDestroy();
    }

    @Override public void onConfigurationChanged(Configuration config) {
        super.onConfigurationChanged(config);
        if (dialog != null) show(open);
    }

    @Override public void onSharedPreferenceChanged(SharedPreferences prefs, String key) {
        if ("enabled".equals(key) && !store.enabled()) { stopSelf(); return; }
        if (dialog == null || "side".equals(key) || "height".equals(key)) return;
        if ("tint".equals(key)) paintGlass();
        if (panel != null) panel.refresh();
        if (bubble != null) bubble.refresh();
    }

    private void createWindow() {
        windowContext = this;
        if (Build.VERSION.SDK_INT >= 30) {
            Display display = getSystemService(DisplayManager.class).getDisplay(Display.DEFAULT_DISPLAY);
            windowContext = createDisplayContext(display)
                    .createWindowContext(WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY, null);
        }
        dialog = new Dialog(windowContext, R.style.Floating);
        dialog.setCancelable(false);
        Window w = dialog.getWindow();
        w.setType(WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY);
        w.addFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL);
        w.clearFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND);
        w.setGravity(Gravity.TOP | Gravity.LEFT);
        w.getAttributes().setTitle("Sebha");
    }

    private void show(boolean panelOpen) {
        open = panelOpen;
        DragLayout root = new DragLayout(windowContext, this);
        panel = null;
        bubble = null;
        if (open) {
            panel = new SebhaPanel(windowContext, store, () -> show(false));
            root.addView(panel);
        } else {
            bubble = new CounterView(windowContext, store, true);
            bubble.setOnClickListener(v -> show(true));
            bubble.refresh();
            root.addView(bubble);
        }
        dialog.setContentView(root, new ViewGroup.LayoutParams(width(), height()));
        Window w = dialog.getWindow();
        w.setLayout(width(), height());
        paintGlass();
        // Both states hang on the same point of the edge, so the panel opens where the bubble was.
        Point room = room();
        int margin = Glass.dp(this, open ? 10 : 4);
        float middle = store.prefs.getFloat("height", 0.4f) * room.y;
        place(store.prefs.getBoolean("side", true) ? room.x - width() - margin : margin,
                Math.round(middle - height() / 2f));
        if (!dialog.isShowing()) dialog.show();
    }

    private int width() { return Glass.dp(this, open ? SebhaPanel.WIDTH : BUBBLE); }
    private int height() { return Glass.dp(this, open ? SebhaPanel.HEIGHT : BUBBLE); }

    private void paintGlass() {
        Window w = dialog.getWindow();
        w.setBackgroundDrawable(Glass.pane(this, open ? SebhaPanel.RADIUS : BUBBLE / 2f, store.tint()));
        if (Build.VERSION.SDK_INT >= 31) w.setBackgroundBlurRadius(Glass.dp(this, 14));
    }

    private void place(int x, int y) {
        Point room = room();
        WindowManager.LayoutParams at = dialog.getWindow().getAttributes();
        at.x = Math.max(0, Math.min(x, room.x - width()));
        at.y = Math.max(0, Math.min(y, room.y - height()));
        dialog.getWindow().setAttributes(at);
    }

    /** The screen without the system bars. */
    private Point room() {
        WindowManager wm = windowContext.getSystemService(WindowManager.class);
        if (Build.VERSION.SDK_INT >= 30) {
            WindowMetrics m = wm.getMaximumWindowMetrics();
            Insets bars = m.getWindowInsets().getInsetsIgnoringVisibility(
                    WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            return new Point(m.getBounds().width() - bars.left - bars.right,
                    m.getBounds().height() - bars.top - bars.bottom);
        }
        Point size = new Point();
        wm.getDefaultDisplay().getSize(size);
        return size;
    }

    @Override public void dragStarted() {
        startX = dialog.getWindow().getAttributes().x;
        startY = dialog.getWindow().getAttributes().y;
    }

    @Override public void draggedBy(float dx, float dy) { place(Math.round(startX + dx), Math.round(startY + dy)); }

    /** The bubble goes to the nearer edge. The panel stays where it was put. */
    @Override public void dropped() {
        Point room = room();
        WindowManager.LayoutParams at = dialog.getWindow().getAttributes();
        boolean right = at.x + width() / 2 > room.x / 2;
        store.prefs.edit().putBoolean("side", right)
                .putFloat("height", (at.y + height() / 2f) / room.y).apply();
        int margin = Glass.dp(this, 4);
        if (!open) place(right ? room.x - width() - margin : margin, at.y);
    }

    private void goForeground() {
        NotificationManager manager = getSystemService(NotificationManager.class);
        NotificationChannel channel = new NotificationChannel(CHANNEL, getString(R.string.channel), NotificationManager.IMPORTANCE_LOW);
        channel.setShowBadge(false);
        manager.createNotificationChannel(channel);
        PendingIntent app = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        PendingIntent stop = PendingIntent.getService(this, 1, new Intent(this, FloatingService.class).setAction(STOP), PendingIntent.FLAG_IMMUTABLE);
        Notification note = new Notification.Builder(this, CHANNEL)
                .setSmallIcon(R.drawable.ic_moon)
                .setContentTitle(getString(R.string.running))
                .setContentIntent(app)
                .setOngoing(true)
                .addAction(new Notification.Action.Builder(Icon.createWithResource(this, R.drawable.ic_minimize), getString(R.string.stop), stop).build())
                .build();
        if (Build.VERSION.SDK_INT >= 34) startForeground(1, note, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE);
        else startForeground(1, note);
    }
}
