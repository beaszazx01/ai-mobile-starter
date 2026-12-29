package com.example.aimobilestarter;
import android.app.Service;
import android.content.Intent;
import android.os.*;
import android.system.*;
import java.io.FileDescriptor;
public final class Cp9IsolatedService extends Service {
    @Override public IBinder onBind(Intent intent) {
        return new Messenger(new Handler(Looper.getMainLooper(), msg -> {
            if (msg.what != 1 || msg.replyTo == null) return true;
            Bundle result = new Bundle();
            result.putInt("uid", android.os.Process.myUid());
            String path = msg.getData().getString("path", "");
            if (!path.startsWith("/") || !new java.io.File(path).getName().matches("cp11-probe-[0-9a-f-]{36}")) return true;
            try { FileDescriptor fd = Os.open("/dev/null", OsConstants.O_RDONLY, 0); Os.close(fd); result.putString("control", "READABLE"); } catch (ErrnoException e) { result.putString("control", "FAILED"); }
            try { FileDescriptor fd = Os.open(path, OsConstants.O_RDONLY, 0); Os.close(fd); result.putString("file", "READABLE"); }
            catch (ErrnoException e) { result.putString("file", e.errno == OsConstants.EACCES || e.errno == OsConstants.EPERM ? "DENIED" : "UNVERIFIED_" + e.errno); }
            try { FileDescriptor fd = Os.socket(OsConstants.AF_INET, OsConstants.SOCK_STREAM, 0); Os.close(fd); result.putString("socket", "CREATED"); }
            catch (ErrnoException e) { result.putString("socket", e.errno == OsConstants.EACCES || e.errno == OsConstants.EPERM ? "DENIED" : "UNVERIFIED_" + e.errno); }
            result.putInt("internet", checkSelfPermission(android.Manifest.permission.INTERNET));
            Message reply = Message.obtain(null, 2); reply.setData(result);
            try { msg.replyTo.send(reply); } catch (RemoteException ignored) {}
            return true;
        })).getBinder();
    }
}
