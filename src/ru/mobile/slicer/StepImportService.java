package ru.mobile.slicer;
import android.app.Service;import android.content.Intent;import android.os.*;import io.github.whoxllm.orcamicro.engine.NativeEngine;
public final class StepImportService extends Service {
 private volatile boolean running;
 final Messenger incoming=new Messenger(new Handler(Looper.getMainLooper()){public void handleMessage(Message m){if(m.what==2){android.os.Process.killProcess(android.os.Process.myPid());return;}if(m.what!=1||running)return;running=true;Messenger reply=m.replyTo;String request=m.getData().getString("request");new Thread(()->{try{NativeEngine engine=new NativeEngine();SliceService.send(reply,1,engine.nativeCadCommand(request));}catch(Throwable e){SliceService.send(reply,0,e.getClass().getSimpleName()+": "+e.getMessage());}finally{running=false;}},"STEP-import").start();}});
 @Override public IBinder onBind(Intent i){return incoming.getBinder();}
}
