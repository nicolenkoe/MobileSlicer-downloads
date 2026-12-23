package ru.mobile.slicer;
import android.app.Service;import android.content.Intent;import android.os.*;import io.github.whoxllm.orcamicro.engine.NativeEngine;import org.json.JSONObject;
public class SliceService extends Service {
 private volatile boolean running;
 final Messenger incoming=new Messenger(new Handler(Looper.getMainLooper()){public void handleMessage(Message m){if(m.what==2){android.os.Process.killProcess(android.os.Process.myPid());return;}if(m.what!=1||running)return;running=true;final Messenger reply=m.replyTo;String request=m.getData().getString("request");new Thread(()->{try{NativeEngine engine=new NativeEngine();send(reply,3,engine.nativeVersion());String result=engine.nativeSlice(request);send(reply,1,result);}catch(Throwable e){send(reply,0,e.getClass().getSimpleName()+": "+e.getMessage());}finally{running=false;}},"native-slicer").start();}});
 @Override public IBinder onBind(Intent i){return incoming.getBinder();}
 static void send(Messenger to,int what,String text){try{Message m=Message.obtain(null,what);Bundle b=new Bundle();b.putString("text",text);m.setData(b);to.send(m);}catch(RemoteException ignored){}}
}
