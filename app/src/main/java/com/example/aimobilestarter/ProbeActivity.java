package com.example.aimobilestarter;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import android.content.ClipboardManager;
import android.content.ClipData;
public final class ProbeActivity extends Activity {
 @Override public void onCreate(Bundle b) {
  super.onCreate(b);
  LinearLayout layout=new LinearLayout(this); layout.setOrientation(1);
  EditText nonce=new EditText(this); nonce.setHint("External challenge: 64 hex characters"); layout.addView(nonce);
  CheckBox consent=new CheckBox(this); consent.setText("Approve one isolated StrongBox key; no deletion"); layout.addView(consent);
  Button run=new Button(this); run.setText("Create and test once"); layout.addView(run);
  TextView result=new TextView(this); result.setTextIsSelectable(true); layout.addView(result);
  Button copy=new Button(this); copy.setText("Copy public evidence"); layout.addView(copy);
  copy.setOnClickListener(v->((ClipboardManager)getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("QA",result.getText())));
  run.setOnClickListener(v->{String h=nonce.getText().toString(); if(!consent.isChecked()||!h.matches("[0-9a-fA-F]{64}")){result.setText("Approval or challenge missing");return;}
   byte[] n=new byte[32]; for(int i=0;i<32;i++)n[i]=(byte)Integer.parseInt(h.substring(i*2,i*2+2),16);
   run.setEnabled(false); new Thread(()->{try{String r=StrongBoxProbe.run(n,true).toString();runOnUiThread(()->result.setText(r));}catch(Exception e){runOnUiThread(()->result.setText("HOLD: "+e.getClass().getSimpleName()));}}).start();
  }); ScrollView scroll=new ScrollView(this);scroll.addView(layout);setContentView(scroll);
 }
}
