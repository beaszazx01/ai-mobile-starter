package com.example.aimobilestarter;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.Gravity;
import android.widget.*;

public class MainActivity extends Activity {

    LinearLayout layout;
    EditText prompt;
    TextView result;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(40, 40, 40, 40);
        layout.setBackgroundColor(Color.rgb(18, 18, 24));

        TextView title = new TextView(this);
        title.setText("AI MOBILE BUILDER");
        title.setTextSize(26);
        title.setTextColor(Color.WHITE);

        TextView subtitle = new TextView(this);
        subtitle.setText("สร้างแอปด้วย AI");
        subtitle.setTextColor(Color.LTGRAY);
        subtitle.setTextSize(16);

        prompt = new EditText(this);
        prompt.setHint("พิมพ์สิ่งที่อยากให้ AI สร้าง...");
        prompt.setTextColor(Color.WHITE);
        prompt.setHintTextColor(Color.GRAY);
        prompt.setMinLines(4);
        prompt.setGravity(Gravity.TOP);
        prompt.setPadding(20, 20, 20, 20);

        Button build = new Button(this);
        build.setText("เริ่มสร้าง");

        result = new TextView(this);
        result.setTextColor(Color.rgb(100, 220, 180));
        result.setTextSize(16);
        result.setPadding(0, 30, 0, 0);
        result.setText("ผลลัพธ์จะแสดงตรงนี้");

        build.setOnClickListener(v -> {
            String text = prompt.getText().toString().trim();
            if (text.isEmpty()) {
                Toast.makeText(this, "กรุณาพิมพ์คำสั่ง", Toast.LENGTH_SHORT).show();
            } else {
                result.setText("คำสั่ง:\n" + text + "\n\nระบบพร้อมสำหรับขั้นตอนเชื่อม AI");
            }
        });

        layout.addView(title);
        layout.addView(subtitle);
        layout.addView(prompt);
        layout.addView(build);
        layout.addView(result);

        setContentView(layout);
    }
}
