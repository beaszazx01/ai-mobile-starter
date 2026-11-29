package com.example.aimobilestarter;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import android.text.InputType;
import org.json.JSONObject;
import org.json.JSONArray;
import java.net.HttpURLConnection;
import java.net.URL;
import java.io.*;

public class MainActivity extends Activity {
    EditText keyInput, promptInput;
    TextView output;
    Button sendButton;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(32, 35, 32, 30);
        root.setBackgroundColor(Color.rgb(18, 18, 24));

        TextView title = new TextView(this);
        title.setText("AI MOBILE BUILDER");
        title.setTextSize(25);
        title.setTextColor(Color.WHITE);
        title.setGravity(Gravity.CENTER);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("สร้างแอปด้วย AI");
        subtitle.setTextColor(Color.LTGRAY);
        subtitle.setGravity(Gravity.CENTER);
        root.addView(subtitle);

        keyInput = new EditText(this);
        keyInput.setSingleLine(true);
        keyInput.setHint("ใส่ Gemini API Key");
        keyInput.setTextColor(Color.WHITE);
        keyInput.setHintTextColor(Color.GRAY);
        keyInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        keyInput.setText(getSharedPreferences("settings",0).getString("key",""));
        root.addView(keyInput);

        promptInput = new EditText(this);
        promptInput.setHint("พิมพ์สิ่งที่อยากให้ AI สร้าง...");
        promptInput.setTextColor(Color.WHITE);
        promptInput.setHintTextColor(Color.GRAY);
        promptInput.setGravity(Gravity.TOP);
        promptInput.setMinLines(3);
        root.addView(promptInput);

        sendButton = new Button(this);
        sendButton.setText("เริ่มสร้าง");
        root.addView(sendButton);

        output = new TextView(this);
        output.setText("ผลลัพธ์จาก Gemini จะแสดงตรงนี้");
        output.setTextColor(Color.WHITE);
        output.setTextSize(16);
        output.setPadding(0, 24, 0, 0);
        root.addView(output);

        ScrollView scroll = new ScrollView(this);
        scroll.addView(root);
        setContentView(scroll);

        sendButton.setOnClickListener(v -> sendPrompt());
    }

    void sendPrompt() {
        String key = keyInput.getText().toString().trim();
        String prompt = promptInput.getText().toString().trim();

        if (key.isEmpty()) {
            output.setText("กรุณาใส่ Gemini API Key ก่อน");
            return;
        }
        if (prompt.isEmpty()) {
            output.setText("กรุณาพิมพ์คำสั่งที่ต้องการ");
            return;
        }

        getSharedPreferences("settings",0).edit().putString("key",key).apply();
        sendButton.setEnabled(false);
        output.setText("Gemini กำลังคิด...");

        new Thread(() -> {
            HttpURLConnection conn = null;
            try {
                URL url = new URL("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.7-flash:generateContent");
                conn = (HttpURLConnection) url.openConnection();
                conn.setRequestMethod("POST");
                conn.setConnectTimeout(20000);
                conn.setReadTimeout(60000);
                conn.setRequestProperty("Content-Type", "application/json");
                conn.setRequestProperty("x-goog-api-key", key);
                conn.setDoOutput(true);

                JSONObject body = new JSONObject();
                JSONArray contents = new JSONArray();
                JSONObject content = new JSONObject();
                JSONArray parts = new JSONArray();
                JSONObject part = new JSONObject();
                part.put("text", prompt);
                parts.put(part);
                content.put("parts", parts);
                contents.put(content);
                body.put("contents", contents);

                try (OutputStream os = conn.getOutputStream()) {
                    os.write(body.toString().getBytes("UTF-8"));
                }

                int status = conn.getResponseCode();
                InputStream stream = status >= 200 && status < 300
                        ? conn.getInputStream() : conn.getErrorStream();
                StringBuilder response = new StringBuilder();
                try (BufferedReader reader = new BufferedReader(new InputStreamReader(stream, "UTF-8"))) {
                    String line;
                    while ((line = reader.readLine()) != null) response.append(line);
                }

                JSONObject result = new JSONObject(response.toString());
                String answer;

                if (status >= 200 && status < 300) {
                    JSONArray candidates = result.optJSONArray("candidates");
                    if (candidates != null && candidates.length() > 0) {
                        JSONObject candidate = candidates.getJSONObject(0);
                        JSONObject responseContent = candidate.optJSONObject("content");
                        JSONArray responseParts = responseContent != null
                                ? responseContent.optJSONArray("parts") : null;
                        StringBuilder text = new StringBuilder();
                        if (responseParts != null) {
                            for (int i = 0; i < responseParts.length(); i++) {
                                text.append(responseParts.getJSONObject(i).optString("text", ""));
                            }
                        }
                        answer = text.length() > 0 ? text.toString() : "AI ไม่ได้ส่งข้อความกลับมา";
                    } else {
                        answer = "AI ไม่พบคำตอบ ลองส่งคำถามใหม่";
                    }
                } else {
                    answer = "เกิดข้อผิดพลาด HTTP " + status + "\n" +
                            result.optJSONObject("error") != null
                            ? result.optJSONObject("error").optString("message", response.toString())
                            : response.toString();
                }

                final String finalAnswer = answer;
                runOnUiThread(() -> output.setText(finalAnswer));

            } catch (Exception e) {
                runOnUiThread(() -> output.setText("เชื่อมต่อไม่สำเร็จ: " + e.getMessage()));
            } finally {
                if (conn != null) conn.disconnect();
                runOnUiThread(() -> sendButton.setEnabled(true));
            }
        }).start();
    }
}
