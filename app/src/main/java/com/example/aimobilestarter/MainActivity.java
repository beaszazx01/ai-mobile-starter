package com.example.aimobilestarter;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;
import android.widget.LinearLayout;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(48, 64, 48, 48);

        TextView title = new TextView(this);
        title.setText("AI Mobile Starter");
        title.setTextSize(26);

        TextView subtitle = new TextView(this);
        subtitle.setText("Project is ready.");
        subtitle.setTextSize(16);

        layout.addView(title);
        layout.addView(subtitle);
        setContentView(layout);
    }
}
