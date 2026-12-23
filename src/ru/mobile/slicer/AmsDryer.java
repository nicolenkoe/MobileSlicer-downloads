package ru.mobile.slicer;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;
import java.security.cert.*;
import javax.net.ssl.*;
import org.eclipse.paho.client.mqttv3.*;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;
import org.json.*;

/** Manufacturer's timed dryer control; no unsupported humidity mode or power-conflict override. */
final class AmsDryer {
 static final class Unit {
  final String id; final int type,state,remaining,humidity,temp,hours; final String material; final JSONArray reasons;
  Unit(JSONObject j){id=j.optString("id","");java.math.BigInteger info=PrinterStatus.bits(j.optString("info",""));type=info==null?-1:info.intValue()&15;state=info==null?-1:info.shiftRight(4).intValue()&15;remaining=j.optInt("dry_time",-1);humidity=j.optInt("humidity_raw",-1);JSONObject d=j.optJSONObject("dry_setting");temp=d==null?-1:d.optInt("dry_temperature",-1);hours=d==null?-1:d.optInt("dry_duration",-1);material=d==null?"":d.optString("dry_filament","");reasons=j.optJSONArray("dry_sf_reason");}
  boolean supported(){return (type==3||type==4)&&id.matches("[0-9]{1,3}")&&(type==3?Integer.parseInt(id)<4:Integer.parseInt(id)>=128&&Integer.parseInt(id)<144);}
  boolean active(){return state==1||state==2||state==3||state==4;}
  String name(){return type==4?"AMS HT "+(char)('A'+Integer.parseInt(id)-128):"AMS 2 Pro "+(char)('A'+Integer.parseInt(id));}
  String stateText(){String[] a={"Выключена","Проверка","Сушка","Охлаждение","Остановка","Ошибка","Ошибка нагрева","Сервис"};return state>=0&&state<a.length?a[state]:"Нет данных";}
 }
 static Unit unit(PrinterStatus st,String id){JSONObject a=st.report.optJSONObject("ams");JSONArray units=a==null?null:a.optJSONArray("ams");if(units!=null)for(int i=0;i<units.length();i++){JSONObject j=units.optJSONObject(i);if(j!=null&&id.equals(j.optString("id")))return new Unit(j);}return null;}
 static boolean remoteSupported(PrinterStatus st){java.math.BigInteger bits=PrinterStatus.bits(st.report.optString("fun2",""));return bits!=null&&bits.testBit(5);}
 // Conservative idle-temperature limits, from Generic vendor drying presets. All loaded materials must be known.
 static int maxTemp(int type,String material){switch(material){case "PLA":return 45;case "PETG":return 65;case "ABS":case "ASA":return type==3?65:80;default:return -1;}}
 // Printing limits from H2C generic material profiles (N3F/N3S).
 static int printMaxTemp(int type,String material){if(type!=3&&type!=4)return -1;switch(material){case "PLA":return 45;case "PETG":return 55;case "ABS":return type==3?65:75;case "ASA":return type==3?65:80;default:return -1;}}
 static int printLimit(PrinterStatus st,Unit u){int limit=Integer.MAX_VALUE,seen=0,loaded=0;for(PrinterStatus.Tray t:st.trays())if(t.ams.equals(u.id)){seen++;if(t.present==null)return -1;if(!t.present)continue;loaded++;int n=printMaxTemp(u.type,t.type.toUpperCase(Locale.ROOT));if(n<0)return -1;limit=Math.min(limit,n);}return seen==(u.type==3?4:1)&&loaded>0?limit:-1;}
 // Suggestion for storage humidity (RH), not measured moisture in filament.
 static int recommendedHumidity(String type){switch(type.toUpperCase(Locale.ROOT)){case "PLA":return 25;case "TPU":return 15;case "PA":case "PVA":return 10;default:return 20;}}
 static int recommendedHumidity(PrinterStatus st,Unit u){int limit=100;for(PrinterStatus.Tray t:st.trays())if(t.ams.equals(u.id)&&Boolean.TRUE.equals(t.present))limit=Math.min(limit,recommendedHumidity(t.type));return limit==100?20:limit;}
 static int recommendedHours(int type,String material){return (type==4&&(material.equals("ABS")||material.equals("ASA")))?8:12;}
 static int cooling(String material){switch(material){case "PLA":return 50;case "PETG":return 60;case "ABS":return 80;case "ASA":return 85;default:return 50;}}
 static final class Plan {final int max;final String material,signature;final int hours;Plan(int m,String f,String s,int h){max=m;material=f;signature=s;hours=h;}}
 static Plan plan(PrinterStatus st,Unit u)throws IOException{
  if(u==null||!u.supported()||!remoteSupported(st))throw new IOException("Принтер не подтвердил поддержку дистанционной сушки");
  int max=u.type==3?65:85,seen=0,loaded=0,hours=12;String mat="";ArrayList<String> signature=new ArrayList<>();
  for(PrinterStatus.Tray t:st.trays())if(t.ams.equals(u.id)){seen++;if(t.present==null)throw new IOException("Не подтверждено наличие катушек");if(!t.present)continue;loaded++;String material=t.type.toUpperCase(Locale.ROOT);int limit=maxTemp(u.type,material);if(limit<0)throw new IOException("Неизвестный или неподдерживаемый материал: "+t.type);if(limit<=max){max=limit;mat=material;hours=recommendedHours(u.type,material);}signature.add(t.slot+":"+material+":"+t.color+":"+t.profile+":"+t.rfid);}
  if(seen!=(u.type==3?4:1)||loaded==0||mat.isEmpty())throw new IOException("Данные всех слотов не подтверждены или AMS пуста");
  Collections.sort(signature);return new Plan(max,mat,String.join("|",signature),hours);
 }
 static JSONObject payload(Unit u,Plan p,int temp,int hours,boolean stop,String seq)throws JSONException{
  if(!u.supported())throw new IllegalArgumentException("Неподдерживаемая AMS");
  if(!stop&&(p==null||temp<45||temp>p.max||hours<1||hours>24))throw new IllegalArgumentException("Недопустимые параметры сушки");
  return new JSONObject().put("print",new JSONObject().put("command","ams_filament_drying").put("sequence_id",seq).put("ams_id",Integer.parseInt(u.id)).put("mode",stop?0:1).put("filament",stop?"":p.material).put("temp",stop?0:temp).put("duration",stop?0:hours).put("humidity",0).put("rotate_tray",false).put("cooling_temp",stop?0:Math.min(temp,cooling(p.material))).put("close_power_conflict",false));
 }
 static PrinterStatus change(String ip,String serial,String secret,String pin,String id,Plan expected,int temperature,int hours,boolean stop,int threshold,java.util.function.BooleanSupplier stillArmed)throws Exception{
  PrinterStatus st=PrinterStatus.readForPrint(ip,serial,secret,pin);Unit u=unit(st,id);if(u==null||!u.supported()||!remoteSupported(st))throw new IOException("Сушка не поддерживается или AMS отключена");
  Plan p=null;if(!stop){if(!PrintStart.idle(st)||u.state!=0||u.reasons!=null&&u.reasons.length()>0)throw new IOException("Принтер или AMS не готовы к сушке");p=plan(st,u);if(expected==null||!p.signature.equals(expected.signature)||p.max<temperature)throw new IOException("Катушки изменились. Заново проверьте параметры сушки.");if(threshold>0&&(u.humidity<0||u.humidity<threshold))throw new IOException("Влажность ниже порога или не подтверждена");}
  if(!stillArmed.getAsBoolean())throw new IOException("Автоматическая сушка отменена");
  LanTransfer.checkIp(ip);if(!serial.matches("[A-Za-z0-9]{6,40}"))throw new IOException("Некорректный серийный номер");
  SSLContext ssl=SSLContext.getInstance("TLS");ssl.init(null,new TrustManager[]{new X509TrustManager(){public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{try{if(c.length==0||!LanTransfer.fingerprint(c[0]).equals(pin))throw new CertificateException("Сертификат изменился");}catch(Exception e){throw new CertificateException(e);}}}},null);
  String base="device/"+serial,topic=base+"/report",seq=Long.toString(System.currentTimeMillis());
  MqttClient client=new MqttClient("ssl://"+ip+":8883","mobile-dry-"+UUID.randomUUID().toString().substring(0,12),new MemoryPersistence());
  MqttConnectOptions o=new MqttConnectOptions();o.setUserName("bblp");o.setPassword(secret.toCharArray());o.setSocketFactory(ssl.getSocketFactory());o.setHttpsHostnameVerificationEnabled(false);o.setCleanSession(true);o.setConnectionTimeout(8);o.setAutomaticReconnect(false);
  CountDownLatch ack=new CountDownLatch(1);final JSONObject[] reply={null};
  client.setCallback(new MqttCallback(){public void connectionLost(Throwable t){ack.countDown();}public void deliveryComplete(IMqttDeliveryToken t){}public void messageArrived(String t,MqttMessage m){if(!topic.equals(t)||m.isRetained()||m.getPayload().length>1024*1024)return;try{JSONObject r=new JSONObject(new String(m.getPayload(),java.nio.charset.StandardCharsets.UTF_8)).optJSONObject("print");if(r!=null&&seq.equals(r.optString("sequence_id"))&&"ams_filament_drying".equals(r.optString("command"))){reply[0]=r;ack.countDown();}}catch(Exception ignored){}}});
  try{client.connect(o);client.subscribe(topic,1);if(!stillArmed.getAsBoolean())throw new IOException("Автоматическая сушка отменена");client.publish(base+"/request",payload(u,p,temperature,hours,stop,seq).toString().getBytes(java.nio.charset.StandardCharsets.UTF_8),0,false);ack.await(7,TimeUnit.SECONDS);JSONObject r=reply[0];if(r!=null&&("fail".equalsIgnoreCase(r.optString("result"))||"error".equalsIgnoreCase(r.optString("result"))))throw new IOException("Принтер отклонил команду сушки");}
  finally{try{if(client.isConnected())client.disconnect(500);}catch(Exception ignored){}try{client.close();}catch(Exception ignored){}}
  PrinterStatus after=PrinterStatus.readForAms(ip,serial,secret,pin);Unit a=unit(after,id);if(a==null||(stop?a.state!=0&&a.state!=3&&a.state!=4:!a.active()))throw new IOException("Принтер пока не подтвердил изменение. Проверьте экран AMS; команда не повторяется автоматически.");return after;
 }
}
