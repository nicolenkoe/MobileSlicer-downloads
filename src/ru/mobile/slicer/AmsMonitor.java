package ru.mobile.slicer;
import android.app.*;
import android.content.*;
import android.os.*;
import java.util.*;
import java.util.concurrent.*;

public final class AmsMonitor extends Service {
 static volatile String target="",summary="";
 static volatile boolean armed;
 static volatile Set<String> armedIds=Collections.emptySet();
 static final String UPDATE="ru.mobile.slicer.AMS_UPDATE";
 static volatile PrinterStatus latest;
 static volatile String latestTarget="";
 void signal(){sendBroadcast(new Intent(UPDATE).setPackage(getPackageName()));}
 void snapshot(String t,PrinterStatus st,int g){if(valid(g)){latestTarget=t;latest=st;signal();}}
 static final String CHANNEL="ams_monitor", ALERT="ams_alert";
 static final int NOTIFY=3701, WARNING=3702;
 final ScheduledExecutorService worker=Executors.newSingleThreadScheduledExecutor();
 volatile int generation; volatile boolean alive;
 final DryRuleBook<MainActivity.DryArm> rules=new DryRuleBook<>();
 String lastWarning="";
 static void cancelUnit(Context c,String target,String id){c.startService(new Intent(c,AmsMonitor.class).setAction("cancel_unit").putExtra("target",target).putExtra("cancelId",id));}
 static void begin(Context c,String target,MainActivity.DryArm a){
  Intent i=new Intent(c,AmsMonitor.class).putExtra("target",target);
  if(a!=null)i.putExtra("id",a.id).putExtra("material",a.plan.material).putExtra("signature",a.plan.signature).putExtra("max",a.plan.max).putExtra("recommended",a.plan.hours).putExtra("temp",a.temp).putExtra("hours",a.hours).putExtra("threshold",a.threshold);
  c.startForegroundService(i);
 }
 @Override public IBinder onBind(Intent i){return null;}
 @Override public void onCreate(){super.onCreate();UiLanguage.configure(this,getSharedPreferences("settings",0).getString("uiLanguage","system"));NotificationManager n=getSystemService(NotificationManager.class);n.createNotificationChannel(new NotificationChannel(CHANNEL,UiLanguage.tr("Мониторинг AMS"),NotificationManager.IMPORTANCE_LOW));n.createNotificationChannel(new NotificationChannel(ALERT,UiLanguage.tr("Предупреждения AMS"),NotificationManager.IMPORTANCE_HIGH));}
 Notification notification(String message,boolean warning){
  PendingIntent open=PendingIntent.getActivity(this,0,new Intent(this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
  PendingIntent stop=PendingIntent.getService(this,1,new Intent(this,AmsMonitor.class).setAction("stop"),PendingIntent.FLAG_IMMUTABLE);
  return new Notification.Builder(this,warning?ALERT:CHANNEL).setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(UiLanguage.tr(warning?"Проверьте сушилку AMS":"Мониторинг AMS")).setContentText(UiLanguage.tr(message)).setStyle(new Notification.BigTextStyle().bigText(UiLanguage.tr(message))).setContentIntent(open).setOngoing(!warning).addAction(new Notification.Action.Builder(null,UiLanguage.tr("Отключить"),stop).build()).build();
 }
 @Override public int onStartCommand(Intent i,int flags,int id){
  if(i==null||"stop".equals(i.getAction())){alive=false;generation++;stopSelf();return START_NOT_STICKY;}
  final int g=++generation; target=i.getStringExtra("target");if(target==null||target.isEmpty()){stopSelf();return START_NOT_STICKY;}alive=true;String t=target;summary="Подключение…";latest=null;latestTarget=t;boolean adding=i.hasExtra("id");
  MainActivity.DryArm a=adding?new MainActivity.DryArm(t,i.getStringExtra("id"),new AmsDryer.Plan(i.getIntExtra("max",0),i.getStringExtra("material"),i.getStringExtra("signature"),i.getIntExtra("recommended",12)),i.getIntExtra("temp",0),i.getIntExtra("hours",0),i.getIntExtra("threshold",0)):null;
  final String cancel=i.getStringExtra("cancelId");startForeground(NOTIFY,notification(summary,false));signal();worker.execute(()->{rules.select(t);if(cancel!=null)rules.cancel(cancel);if(a!=null)rules.arm(a.id,a);updateArmed();poll(t,g);});return START_NOT_STICKY;
 }
 void updateArmed(){armedIds=rules.ids();armed=!armedIds.isEmpty();}
 boolean valid(int g){return alive&&generation==g;}
 void publish(int g,String message,String warning){if(!valid(g))return;summary=message;NotificationManager n=getSystemService(NotificationManager.class);n.notify(NOTIFY,notification(message,false));if(!warning.isEmpty()&&!warning.equals(lastWarning))n.notify(WARNING,notification(warning,true));if(warning.isEmpty())n.cancel(WARNING);lastWarning=warning;signal();}
 void poll(String t,int g){
  if(!valid(g))return;
  try{
   SharedPreferences p=getSharedPreferences("settings",0);String ip=p.getString("ip:"+t,""),sn=p.getString("serial:"+t,""),secret=SecretStore.load(this,t),pin=p.getString("mqttPin:"+t+":"+ip,"");
   if(ip.isEmpty()||sn.isEmpty()||secret.isEmpty()||pin.isEmpty())throw new Exception("Нет настроек связи");
   PrinterStatus st=PrinterStatus.readForAms(ip,sn,secret,pin);if(!valid(g))return;
   Set<String> ids=new LinkedHashSet<>();for(PrinterStatus.Tray tray:st.trays())ids.add(tray.ams);
   ArrayList<String> messages=new ArrayList<>(),warn=new ArrayList<>();
   for(MainActivity.DryArm a:rules.values()){
    if(!valid(g))return;AmsDryer.Unit u=AmsDryer.unit(st,a.id);boolean same=false;try{same=u!=null&&AmsDryer.plan(st,u).signature.equals(a.plan.signature);}catch(Exception ignored){}
    if(!same){rules.cancel(a.id);warn.add("AMS "+a.id+": автосушка отменена — состав катушек изменился.");}
    else if(u.state==0&&u.humidity>=a.threshold&&PrintStart.idle(st)){rules.cancel(a.id);updateArmed();try{st=AmsDryer.change(ip,sn,secret,pin,a.id,a.plan,a.temp,a.hours,false,a.threshold,()->valid(g));messages.add(u.name()+": сушка запущена");}catch(Exception e){warn.add(u.name()+": запуск не подтверждён. Проверьте принтер.");}}
    else messages.add(u.name()+": ожидание ≥ "+a.threshold+"%");
   }
   updateArmed();
   if(!valid(g))return;
   snapshot(t,st,g);
   for(String id:ids){AmsDryer.Unit u=AmsDryer.unit(st,id);if(u==null||!u.supported())continue;
    messages.add(u.name()+": "+(u.humidity>=0?u.humidity+"%":"—")+" · "+u.stateText());
    if(u.active()){int limit=-1;try{limit=AmsDryer.plan(st,u).max;}catch(Exception ignored){}
     if(!PrintStart.idle(st)){int printing=AmsDryer.printLimit(st,u);if(printing>0&&limit>0)limit=Math.min(limit,printing);}
     if(limit<0||u.temp<0)warn.add(u.name()+": температура или материал не подтверждены.");
     else if(u.temp>limit)warn.add(u.name()+": "+u.temp+" °C, допустимо до "+limit+" °C. Снизьте температуру на принтере.");
    }
   }
   publish(g,messages.isEmpty()?"AMS не обнаружена":String.join(" | ",messages),String.join("\n",warn));
  }catch(Exception e){if(valid(g)){rules.clear();updateArmed();latest=null;latestTarget=t;publish(g,"Связь потеряна · автосушка отменена","Нет свежих данных AMS. Проверьте принтер.");}}
  if(valid(g))worker.schedule(()->poll(t,g),60,TimeUnit.SECONDS);
 }
 @Override public void onDestroy(){alive=false;generation++;target="";summary="";armed=false;armedIds=Collections.emptySet();latest=null;latestTarget="";signal();worker.shutdownNow();stopForeground(STOP_FOREGROUND_REMOVE);super.onDestroy();}
}
