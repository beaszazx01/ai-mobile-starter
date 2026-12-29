package com.example.aimobilestarter;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.os.Bundle;
import android.os.Build;
import android.graphics.Insets;
import android.view.WindowInsets;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;

public class MainActivity extends Activity {
    final int BG = Color.rgb(33, 33, 33);
    final int PANEL = Color.rgb(42, 42, 42);
    final int TEXT = Color.rgb(240, 240, 240);
    final int MUTED = Color.rgb(165, 165, 165);
    final int ACCENT = Color.rgb(16, 163, 127);

    LinearLayout root, header, body, messages, composer;
    ScrollView chatScroll;
    EditText prompt;
    Spinner modelPicker;
    String currentPage = "แชตใหม่";
    String detailParentPage = "ตั้งค่า";
    String detailTitle = "";
    String detailDescription = "";
    String[] providers = {
        "Gemini",
        "Groq",
        "OpenRouter",
        "Cloudflare Workers AI"
    };

    private static final String GATEWAY =
        "http://127.0.0.1:8765";

    private final Handler mainHandler =
        new Handler(Looper.getMainLooper());

    private ExecutorService gatewayExecutor;
    private TextView gatewayStatus;
    private TextView taskStatus;
    private Button gatewayRefresh;
    private int gatewayRequestId = 0;
    private AlertDialog trustDiagnosticsDialog;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().setSoftInputMode(
            android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
        );
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
        }
        showPage("แชตใหม่");
    }

    GradientDrawable shape(int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(radius);
        return d;
    }

    TextView label(String value, int size, int color) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        return t;
    }

    Button button(String value) {
        Button b = new Button(this);
        b.setText(value);
        b.setTextColor(TEXT);
        b.setAllCaps(false);
        b.setBackgroundTintList(
            android.content.res.ColorStateList.valueOf(PANEL)
        );
        return b;
    }

    LinearLayout column() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        return l;
    }

    LinearLayout row() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.HORIZONTAL);
        l.setGravity(Gravity.CENTER_VERTICAL);
        return l;
    }

    void showPage(String page) {
        gatewayRequestId++;
        currentPage = page;
        root = column();
        root.setBackgroundColor(BG);

        header = row();
        header.setPadding(12, 8, 12, 8);

        Button menu = button("☰");
        header.addView(menu);
        menu.setOnClickListener(v -> showMenu());

        TextView title = label("NEXOS AI", 19, TEXT);
        title.setTypeface(null, Typeface.BOLD);
        LinearLayout.LayoutParams titleParams =
            new LinearLayout.LayoutParams(0, -2, 1);
        titleParams.leftMargin = 12;
        header.addView(title, titleParams);

        Button more = button("⋯");
        header.addView(more);
        more.setOnClickListener(v -> showPage("ตั้งค่า"));

        root.addView(header);
        body = column();
        root.addView(body, new LinearLayout.LayoutParams(-1, 0, 1));

        if (page.equals("แชตใหม่")) buildChat();
        else if (page.equals("ปลั๊กอิน")) buildPlugins();
        else if (page.equals("งาน NEXOS")) buildTasks();
        else if (page.equals("โมเดล AI")) buildModels();
        else if (page.equals("รายละเอียด")) buildDetailPage();
        else buildSettings();

        setContentView(root);
        applyWindowInsets(root);

        if (page.equals("งาน NEXOS")) {
            refreshGatewayStatus();
        }
    }

    void applyWindowInsets(View target) {
        if (Build.VERSION.SDK_INT >= 30) {
            target.setOnApplyWindowInsetsListener((view, insets) -> {
                Insets bars = insets.getInsets(
                    WindowInsets.Type.systemBars()
                );
                Insets ime = insets.getInsets(
                    WindowInsets.Type.ime()
                );
                view.setPadding(
                    bars.left,
                    bars.top,
                    bars.right,
                    Math.max(bars.bottom, ime.bottom)
                );
                return insets;
            });
            target.requestApplyInsets();
        } else {
            target.setFitsSystemWindows(true);
        }
    }

    void showDetailPage(String title, String description) {
        detailParentPage = currentPage;
        detailTitle = title;
        detailDescription = description;
        showPage("รายละเอียด");
    }

    void buildDetailPage() {
        pageHeading(detailTitle);
        pageText(detailDescription);
        pageText("สถานะ: UI Preview");
        pageText("หน้านี้ยังไม่เชื่อมต่อบริการจริง และไม่มีการเรียก API หรือเปิดใช้งานระบบเบื้องหลัง");

        Button back = button("ย้อนกลับ");
        LinearLayout.LayoutParams params =
            new LinearLayout.LayoutParams(-1, -2);
        params.setMargins(14, 12, 14, 12);
        body.addView(back, params);
        back.setOnClickListener(v -> showPage(detailParentPage));
    }

    @Override
    public void onBackPressed() {
        if ("รายละเอียด".equals(currentPage)) {
            showPage(detailParentPage);
        } else {
            super.onBackPressed();
        }
    }

    void showMenu() {
        final String[] pages = {
            "แชตใหม่", "โมเดล AI", "ปลั๊กอิน", "งาน NEXOS", "ตั้งค่า"
        };
        new android.app.AlertDialog.Builder(this)
            .setTitle("NEXOS AI")
            .setItems(pages, (dialog, which) -> showPage(pages[which]))
            .show();
    }

    void buildChat() {
        LinearLayout modelRow = row();
        modelRow.setPadding(16, 8, 16, 8);

        TextView modelLabel = label("โมเดล:", 14, MUTED);
        modelRow.addView(modelLabel);

        modelPicker = new Spinner(this);
        ArrayAdapter<String> adapter = new ArrayAdapter<>(
            this, android.R.layout.simple_spinner_dropdown_item, providers
        );
        modelPicker.setAdapter(adapter);
        modelRow.addView(modelPicker);
        body.addView(modelRow);

        chatScroll = new ScrollView(this);
        messages = column();
        messages.setPadding(16, 12, 16, 12);
        chatScroll.addView(messages);
        body.addView(chatScroll, new LinearLayout.LayoutParams(-1, 0, 1));

        TextView welcome = label(
            "NEXOS AI\n\nผู้ช่วย AI สำหรับวิเคราะห์ วางแผน และสั่งงาน NEXOS\n\nเลือกโมเดลแล้วพิมพ์คำสั่งเพื่อเริ่มต้น",
            17, TEXT
        );
        welcome.setGravity(Gravity.CENTER);
        welcome.setPadding(24, 40, 24, 40);
        messages.addView(welcome);

        composer = row();
        composer.setPadding(10, 8, 10, 12);

        prompt = new EditText(this);
        prompt.setTextColor(TEXT);
        prompt.setHintTextColor(MUTED);
        prompt.setHint("ส่งข้อความถึง NEXOS AI");
        prompt.setMinLines(1);
        prompt.setMaxLines(4);
        prompt.setPadding(16, 10, 16, 10);
        prompt.setBackground(shape(PANEL, 32));

        composer.addView(prompt, new LinearLayout.LayoutParams(0, -2, 1));

        Button send = button("↑");
        send.setTextSize(20);
        send.setBackgroundTintList(
            android.content.res.ColorStateList.valueOf(ACCENT)
        );
        composer.addView(send);
        body.addView(composer);

        send.setOnClickListener(v -> sendLocalMessage());
    }

    void addMessage(String text, boolean user) {
        TextView bubble = label(text, 15, TEXT);
        bubble.setPadding(16, 12, 16, 12);
        bubble.setBackground(shape(user ? ACCENT : PANEL, 18));

        LinearLayout.LayoutParams p =
            new LinearLayout.LayoutParams(
                user ? (int)(getResources().getDisplayMetrics().widthPixels * 0.82)
                     : -1, -2
            );
        p.gravity = user ? Gravity.RIGHT : Gravity.LEFT;
        p.setMargins(0, 8, 0, 8);
        messages.addView(bubble, p);
    }

    void sendLocalMessage() {
        String text = prompt.getText().toString().trim();
        if (text.isEmpty()) return;

        if (messages.getChildCount() == 1) messages.removeAllViews();

        addMessage(text, true);
        prompt.setText("");

        String provider = String.valueOf(modelPicker.getSelectedItem());
        addMessage(
            "เลือก " + provider + " แล้ว\n\n" +
            "หน้าจอแชตพร้อมใช้งานในโหมด UI Preview " +
            "ขั้นตอนถัดไปจะเชื่อม API และระบบจัดการบริบท",
            false
        );
        chatScroll.post(() -> chatScroll.fullScroll(View.FOCUS_DOWN));
    }

    void buildPlugins() {
        pageHeading("ปลั๊กอินและส่วนเสริม");
        pageText("ระบบติดตั้งส่วนเสริมจะรองรับในรุ่นถัดไป โดยต้องตรวจสอบสิทธิ์และแหล่งที่มาก่อนติดตั้ง");

        addCard("Plugin Manager", "จัดการปลั๊กอินที่ติดตั้ง",
            "ใช้ตรวจสอบรายการส่วนเสริมที่ติดตั้ง ปัจจุบันยังไม่มีระบบติดตั้งหรือจัดการปลั๊กอินจริง");
        addCard("Extension Store", "พื้นที่ค้นหาและติดตั้งส่วนเสริม",
            "หน้าร้านส่วนเสริมยังไม่เปิดใช้งาน ไม่มีการดาวน์โหลดหรือติดตั้งไฟล์");
        addCard("Developer Extensions", "ส่วนเสริมสำหรับเครื่องมือพัฒนา",
            "พื้นที่สำหรับส่วนเสริมของนักพัฒนา ยังไม่มีระบบโหลดหรือรันส่วนเสริม");
        addCard("Security", "ตรวจสอบสิทธิ์และความปลอดภัยของปลั๊กอิน",
            "แนวทางความปลอดภัยของส่วนเสริมยังอยู่ในสถานะ Preview ไม่มีการให้สิทธิ์หรือรันโค้ด");
    }

    void buildTasks() {
        pageHeading("NEXOS Task Control");
        pageText("Local Gateway · Read-only monitoring");

        addCard("Gateway", "127.0.0.1:8765");

        gatewayStatus = label("ยังไม่ได้ตรวจสอบ", 14, MUTED);
        gatewayStatus.setPadding(18, 8, 18, 8);
        body.addView(gatewayStatus);

        gatewayRefresh = button("ตรวจสอบ Gateway");
        body.addView(gatewayRefresh);
        gatewayRefresh.setOnClickListener(
            v -> refreshGatewayStatus()
        );

        taskStatus = label("ยังไม่มีข้อมูล", 14, TEXT);
        taskStatus.setPadding(18, 12, 18, 12);
        body.addView(taskStatus);

        addCard("Dispatcher", "ยังไม่เปิดใช้งาน");
        addCard("Termux Worker", "ยังไม่เปิดใช้งาน");
        addCard("Execution", "DISABLED");
        addCard("Approval", "ยังคงต้องผ่าน Safety Gate");
    }

    private JSONObject getGatewayJson(String path)
            throws Exception {
        HttpURLConnection connection = null;

        try {
            URL url = new URL(GATEWAY + path);
            connection = (HttpURLConnection) url.openConnection();
            connection.setRequestMethod("GET");
            connection.setConnectTimeout(3000);
            connection.setReadTimeout(3000);
            connection.setInstanceFollowRedirects(false);
            connection.setUseCaches(false);
            connection.setRequestProperty("Accept", "application/json");

            if (connection.getResponseCode() != 200) {
                throw new IOException("Unexpected HTTP status");
            }

            byte[] buffer = new byte[4096];
            int total = 0;

            try (InputStream stream = connection.getInputStream();
                 ByteArrayOutputStream output = new ByteArrayOutputStream()) {
                int count;
                while ((count = stream.read(buffer)) != -1) {
                    total += count;
                    if (total > 65536) {
                        throw new IOException("Response too large");
                    }
                    output.write(buffer, 0, count);
                }

                return new JSONObject(
                    new String(output.toByteArray(), StandardCharsets.UTF_8)
                );
            }
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    private boolean requireBoolean(JSONObject object, String key,
                                   boolean expected) throws Exception {
        Object value = object.get(key);
        if (!(value instanceof Boolean)
                || ((Boolean) value) != expected) {
            throw new IOException("Invalid Gateway safety field");
        }
        return true;
    }

    private int requireCount(JSONObject object, String key,
                              int maximum) throws Exception {
        Object value = object.get(key);
        if (!(value instanceof Number)) {
            throw new IOException("Invalid task count");
        }

        Number number = (Number) value;
        double decimal = number.doubleValue();
        long integer = number.longValue();

        if (!Double.isFinite(decimal)
                || decimal != (double) integer
                || integer < 0
                || integer > maximum) {
            throw new IOException("Task count out of range");
        }
        return (int) integer;
    }


    private String requireString(JSONObject object, String key,
                                  int maximum) throws Exception {
        Object value = object.get(key);
        if (!(value instanceof String)) {
            throw new IOException("Invalid task metadata");
        }
        String result = (String) value;
        if (result.isEmpty() || result.length() > maximum) {
            throw new IOException("Invalid task metadata");
        }
        return result;
    }

    private void requireExactKeys(JSONObject object,
                                  String... expected) throws Exception {
        if (object.length() != expected.length) {
            throw new IOException("Unexpected task metadata fields");
        }
        for (String key : expected) {
            if (!object.has(key)) {
                throw new IOException("Missing task metadata field");
            }
        }
    }

    private boolean isValidTimestamp(String value) {
        if (!value.matches(
                "\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}"
                + "(\\.\\d{1,9})?"
                + "(Z|[+-](?:(?:0\\d|1[0-7]):?[0-5]\\d|18:?00))")) {
            return false;
        }

        try {
            java.text.SimpleDateFormat format =
                    new java.text.SimpleDateFormat(
                            "yyyy-MM-dd'T'HH:mm:ss",
                            java.util.Locale.US);
            format.setLenient(false);

            java.text.ParsePosition position =
                    new java.text.ParsePosition(0);
            format.parse(value.substring(0, 19), position);
            return position.getIndex() == 19;
        } catch (Exception e) {
            return false;
        }
    }

    private void requireTaskItems(
            JSONObject tasks,
            int queued, int processed, int rejected,
            int reports, int total) throws Exception {

        JSONArray items = tasks.getJSONArray("items");
        if (items.length() > 400 || items.length() != total) {
            throw new IOException("Invalid task item total");
        }

        int actualQueued = 0;
        int actualProcessed = 0;
        int actualRejected = 0;
        int actualReports = 0;

        for (int i = 0; i < items.length(); i++) {
            Object raw = items.get(i);
            if (!(raw instanceof JSONObject)) {
                throw new IOException("Invalid task item");
            }

            JSONObject item = (JSONObject) raw;
            String category = requireString(item, "category", 20);
            String status = requireString(item, "status", 20);
            String id = requireString(item, "id", 128);
            String createdAt = requireString(item, "created_at", 64);

            if (!isValidTimestamp(createdAt)) {
                throw new IOException("Invalid task timestamp");
            }

            if ("queued".equals(category)
                    || "processed".equals(category)
                    || "rejected".equals(category)) {

                requireExactKeys(item,
                        "id", "category", "status", "created_at");

                if (!id.matches("[A-Za-z0-9_-]{8,64}")) {
                    throw new IOException("Invalid task ID");
                }

                if ("queued".equals(category)) {
                    if (!"queued".equals(status)) {
                        throw new IOException("Invalid queued status");
                    }
                    actualQueued++;
                } else if ("processed".equals(category)) {
                    if (!"processed".equals(status)) {
                        throw new IOException("Invalid processed status");
                    }
                    actualProcessed++;
                } else {
                    if (!"rejected".equals(status)) {
                        throw new IOException("Invalid rejected status");
                    }
                    actualRejected++;
                }

            } else if ("reports".equals(category)) {
                requireExactKeys(item,
                        "id", "category", "status",
                        "created_at", "exit_code");

                if (!id.matches(
                        "result-\\d{8}T\\d{6}-[a-f0-9]{8}")) {
                    throw new IOException("Invalid report ID");
                }

                Object rawExitCode = item.get("exit_code");
                if (!(rawExitCode instanceof Number)) {
                    throw new IOException("Invalid report exit code");
                }

                Number number = (Number) rawExitCode;
                double decimal = number.doubleValue();
                long integer = number.longValue();

                if (!Double.isFinite(decimal)
                        || decimal != (double) integer
                        || integer < Integer.MIN_VALUE
                        || integer > Integer.MAX_VALUE) {
                    throw new IOException("Invalid report exit code");
                }

                String expectedStatus =
                        integer == 0 ? "success" : "failed";

                if (!expectedStatus.equals(status)) {
                    throw new IOException("Invalid report status");
                }
                actualReports++;

            } else {
                throw new IOException("Unknown task category");
            }
        }

        if (actualQueued != queued
                || actualProcessed != processed
                || actualRejected != rejected
                || actualReports != reports) {
            throw new IOException("Task category counts mismatch");
        }
    }

    private void refreshGatewayStatus() {
        if (gatewayStatus == null || taskStatus == null
                || gatewayRefresh == null
                || !gatewayRefresh.isEnabled()) {
            return;
        }

        if (gatewayExecutor == null || gatewayExecutor.isShutdown()) {
            gatewayExecutor = Executors.newSingleThreadExecutor();
        }

        final int requestId = ++gatewayRequestId;

        gatewayRefresh.setEnabled(false);
        gatewayStatus.setText("กำลังตรวจสอบ...");
        taskStatus.setText("กำลังอ่านสถานะงาน...");

        try {
            gatewayExecutor.execute(() -> {
                String gatewayResult;
                String taskResult;

                try {
                    JSONObject health = getGatewayJson("/health");

                    if (!"ok".equals(health.get("status"))) {
                        throw new IOException("Invalid Gateway status");
                    }
                    requireBoolean(health, "read_only", true);
                    requireBoolean(health, "execution_enabled", false);

                    JSONObject tasks = getGatewayJson("/v1/tasks");

                    if (requireCount(tasks, "schema_version", 1) != 1) {
                        throw new IOException("Unsupported task schema");
                    }
                    requireBoolean(tasks, "read_only", true);

                    JSONObject counts = tasks.getJSONObject("counts");
                    int queued = requireCount(counts, "queued", 100);
                    int processed = requireCount(counts, "processed", 100);
                    int rejected = requireCount(counts, "rejected", 100);
                    int reports = requireCount(counts, "reports", 100);
                    int total = requireCount(tasks, "total", 400);

                    if (total != queued + processed + rejected + reports) {
                        throw new IOException("Inconsistent task totals");
                    }
                    requireTaskItems(
                            tasks,
                            queued, processed, rejected, reports, total);

                    gatewayResult = "เชื่อมต่อแล้ว · READ ONLY";
                    taskResult =
                        "Queued: " + queued +
                        "\nProcessed: " + processed +
                        "\nRejected: " + rejected +
                        "\nReports: " + reports +
                        "\nTotal: " + total +
                        "\nExecution: DISABLED";

                } catch (Exception e) {
                    gatewayResult = "เชื่อมต่อไม่ได้ · Gateway unavailable";
                    taskResult =
                        "เปิด Local Gateway ใน Termux และลองตรวจสอบอีกครั้ง";
                }

                final String finalGateway = gatewayResult;
                final String finalTasks = taskResult;

                mainHandler.post(() -> {
                    if (isFinishing() || isDestroyed()
                            || requestId != gatewayRequestId
                            || !"งาน NEXOS".equals(currentPage)
                            || gatewayStatus == null
                            || taskStatus == null
                            || gatewayRefresh == null) {
                        return;
                    }

                    gatewayStatus.setText(finalGateway);
                    taskStatus.setText(finalTasks);
                    gatewayRefresh.setEnabled(true);
                });
            });
        } catch (RejectedExecutionException e) {
            if (requestId == gatewayRequestId) {
                gatewayStatus.setText("เชื่อมต่อไม่ได้ · Gateway unavailable");
                taskStatus.setText("ลองตรวจสอบอีกครั้ง");
                gatewayRefresh.setEnabled(true);
            }
        }
    }

    @Override
    protected void onDestroy() {
        if (trustDiagnosticsDialog != null) {
            trustDiagnosticsDialog.dismiss();
        }
        gatewayRequestId++;
        if (gatewayExecutor != null) {
            gatewayExecutor.shutdownNow();
        }
        super.onDestroy();
    }

    void buildModels() {
        pageHeading("ผู้ให้บริการ AI");
        pageText("เลือกผู้ให้บริการและตั้งค่า API Key ในขั้นตอนเชื่อมต่อจริง");

        addCard("Gemini", "Google AI Studio · Free Tier",
            "ผู้ให้บริการ Google AI การใช้งานจริงต้องตรวจสอบสิทธิ์ โควตา และเงื่อนไขฟรีก่อนเชื่อมต่อ ขณะนี้ยังไม่มีการเรียก API");
        addCard("Groq", "Fast inference · Free Tier",
            "ผู้ให้บริการ Inference การใช้งานจริงต้องยืนยันโควตาและเงื่อนไขฟรีก่อน ขณะนี้ยังไม่เชื่อมต่อ");
        addCard("OpenRouter", "เลือกโมเดลที่มี Free endpoint",
            "ต้องเลือกเฉพาะ Endpoint ที่ยืนยันว่าไม่มีค่าใช้จ่ายหรือเครดิตผูกบัญชี ระบบยังไม่เลือกหรือเรียกโมเดลจริง");
        addCard("Cloudflare Workers AI", "Free allocation ตามเงื่อนไขบัญชี",
            "ต้องตรวจสอบ Free allocation และเงื่อนไขบัญชีก่อนใช้งาน ขณะนี้ยังไม่มีการเชื่อมต่อ");
        pageText("ระบบจะไม่เรียก API แบบเสียเงินโดยอัตโนมัติ");
    }

    private void showTrustDiagnostics() {
        TextView report = new TextView(this);
        report.setText("Select Refresh to sample this device.");
        report.setTextIsSelectable(true);
        int padding = Math.round(16 * getResources().getDisplayMetrics().density);
        report.setPadding(padding, padding, padding, padding);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(report);
        EditText challengeInput = new EditText(this);
        challengeInput.setHint("Verifier challenge (64 bytes Base64)");
        challengeInput.setSingleLine(true);
        LinearLayout diagnosticPanel = new LinearLayout(this);
        diagnosticPanel.setOrientation(LinearLayout.VERTICAL);
        diagnosticPanel.addView(challengeInput);
        diagnosticPanel.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));

        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle("Trust Diagnostics")
                .setView(diagnosticPanel)
                .setPositiveButton("Refresh", null)
                .setNeutralButton("Copy", null)
                .setNegativeButton("Close", null)
                .create();
        trustDiagnosticsDialog = dialog;
        Handler handler = new Handler(Looper.getMainLooper());
        dialog.setOnDismissListener(ignored -> {
            handler.removeCallbacksAndMessages(null);
            trustDiagnosticsDialog = null;
        });
        dialog.show();

        Button copy = dialog.getButton(AlertDialog.BUTTON_NEUTRAL);
        ClipboardManager clipboard = getSystemService(ClipboardManager.class);
        copy.setEnabled(false);
        copy.setOnClickListener(v -> {
            if (clipboard != null) {
                clipboard.setPrimaryClip(ClipData.newPlainText("Trust Diagnostics", report.getText()));
            }
        });

        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
            final byte[] seed;
            try {
                String input = challengeInput.getText().toString().trim();
                seed = android.util.Base64.decode(input, android.util.Base64.NO_WRAP);
                if (seed.length != 64 || !android.util.Base64.encodeToString(seed, 2).equals(input) || java.util.Arrays.equals(java.util.Arrays.copyOfRange(seed,0,32), java.util.Arrays.copyOfRange(seed,32,64))) throw new IllegalArgumentException();
            } catch (IllegalArgumentException e) { challengeInput.setError("Invalid verifier challenge"); return; }
            challengeInput.setText("");
            challengeInput.setEnabled(false);
            v.setEnabled(false);
            copy.setEnabled(false);
            report.setText("Sampling clocks…");
            TrustBoundaryDiagnostics.ClockSample start = TrustBoundaryDiagnostics.captureClock();
            handler.postDelayed(() -> {
                TrustBoundaryDiagnostics.ClockSample end = TrustBoundaryDiagnostics.captureClock();
                report.setText(TrustBoundaryDiagnostics.collect(this, start, end));
                final int[] completed = {0};
                Cp9Probe.run(this, seed, result -> {
                    if (!dialog.isShowing()) return;
                    report.append("\n" + result);
                    if (++completed[0] == 2) {
                        report.append("\nDIAGNOSTIC_COMPLETE=true");
                        copy.setEnabled(clipboard != null);
                    }
                });
            }, 200);
        });
    }


    void buildSettings() {
        pageHeading("การตั้งค่า");
        addCard("AI Router", "เลือกโมเดลหลักและโมเดลสำรอง",
            "ระบบเลือกเส้นทาง AI ยังไม่เชื่อมต่อผู้ให้บริการ การเลือกโมเดลในหน้านี้ยังไม่เปลี่ยนการทำงานจริง");
        addCard("API Credentials", "จัดการกุญแจ API อย่างปลอดภัย",
            "ระบบจัดเก็บกุญแจ API ยังไม่พร้อมใช้งาน ห้ามกรอกหรือบันทึกกุญแจในหน้านี้");
        Button trustDiagnostics = button("Trust Diagnostics");
        body.addView(trustDiagnostics);
        trustDiagnostics.setOnClickListener(v -> showTrustDiagnostics());
        addCard("Memory", "ประวัติสนทนาและบริบทโปรเจกต์",
            "ระบบ Memory และการจัดเก็บบริบทยังไม่เปิดใช้งานในหน้าจอนี้");
        addCard("Appearance", "ธีมและการแสดงผล",
            "ตัวเลือกธีมและการปรับแต่งยังเป็น Preview ยังไม่มีการบันทึกค่าการแสดงผล");
        addCard("About", "NEXOS AI · Android",
            "Nexos Aethel Android UI Preview\nแอปยังอยู่ระหว่างพัฒนาและยังไม่เชื่อมต่อระบบ AI จริง");
    }

    void pageHeading(String text) {
        TextView t = label(text, 22, TEXT);
        t.setTypeface(null, Typeface.BOLD);
        t.setPadding(18, 24, 18, 8);
        body.addView(t);
    }

    void pageText(String text) {
        TextView t = label(text, 14, MUTED);
        t.setPadding(18, 4, 18, 16);
        body.addView(t);
    }

    void addCard(String title, String description, String detail) {
        addCard(title, description);
        View card = body.getChildAt(body.getChildCount() - 1);
        card.setFocusable(true);
        card.setOnClickListener(v -> showDetailPage(title, detail));
    }

    void addCard(String title, String description) {
        LinearLayout card = column();
        card.setPadding(16, 14, 16, 14);
        card.setBackground(shape(PANEL, 16));

        TextView h = label(title, 16, TEXT);
        h.setTypeface(null, Typeface.BOLD);
        card.addView(h);

        TextView d = label(description, 13, MUTED);
        d.setPadding(0, 5, 0, 0);
        card.addView(d);

        LinearLayout.LayoutParams p =
            new LinearLayout.LayoutParams(-1, -2);
        p.setMargins(14, 7, 14, 7);
        body.addView(card, p);
    }
}
